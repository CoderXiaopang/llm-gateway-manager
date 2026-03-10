"""
Configuration Manager for litellm_config.yaml
Handles reading and writing LiteLLM configuration with auto-reload
"""
import os
import yaml
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages LiteLLM configuration file"""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize ConfigManager

        Args:
            config_path: Path to litellm_config.yaml. If None, uses environment variable or default.
        """
        if config_path is None:
            config_path = os.getenv("LITELLM_CONFIG_PATH", "./litellm_config.yaml")

        self.config_path = Path(config_path)
        self.last_modified: Optional[datetime] = None

        # Ensure config file exists
        if not self.config_path.exists():
            self._create_default_config()

    def _create_default_config(self) -> None:
        """Create a default configuration file"""
        default_config = {
            "model_list": [],
            "litellm_settings": {
                "drop_params": True,
                "set_verbose": False,
                "json_logs": True,
                "success_callback": ["langfuse"],
                "failure_callback": ["langfuse"]
            },
            "general_settings": {
                "master_key": os.getenv("LITELLM_MASTER_KEY", "sk-1234"),
                "database_url": os.getenv("DATABASE_URL", "sqlite:///./litellm.db"),
                "alerting": ["slack"],
                "alerting_threshold": 60
            }
        }

        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.dump(default_config, f, default_flow_style=False, sort_keys=False)

        logger.info(f"Created default config at {self.config_path}")

    def _read_config(self) -> Dict[str, Any]:
        """Read and parse the YAML configuration file"""
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f) or {}

            # Update last modified time
            self.last_modified = datetime.fromtimestamp(self.config_path.stat().st_mtime)

            return config
        except Exception as e:
            logger.error(f"Error reading config: {e}")
            raise

    def _write_config(self, config: Dict[str, Any]) -> None:
        """Write configuration to YAML file"""
        try:
            # Backup existing config
            if self.config_path.exists():
                backup_path = self.config_path.with_suffix('.yaml.bak')
                with open(self.config_path, 'r') as src:
                    with open(backup_path, 'w') as dst:
                        dst.write(src.read())

            # Write new config
            with open(self.config_path, 'w') as f:
                yaml.dump(config, f, default_flow_style=False, sort_keys=False)

            self.last_modified = datetime.now()
            logger.info(f"Config written to {self.config_path}")
        except Exception as e:
            logger.error(f"Error writing config: {e}")
            raise

    def get_models(self) -> List[Dict[str, Any]]:
        """Get all models from configuration"""
        config = self._read_config()
        return config.get("model_list", [])

    def get_model(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific model by name

        Args:
            model_name: The model_name field value

        Returns:
            Model configuration dict or None if not found
        """
        models = self.get_models()
        for model in models:
            if model.get("model_name") == model_name:
                return model
        return None

    def add_model(self, model_name: str, provider: str, model_id: str,
                  api_base: Optional[str] = None, api_key: Optional[str] = None,
                  custom_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Add a new model to configuration

        Args:
            model_name: Display name for the model
            provider: Provider name (e.g., openai, anthropic)
            model_id: Provider's model identifier
            api_base: Custom API base URL
            api_key: API key (will be stored as environment variable reference)
            custom_params: Additional parameters for litellm_params

        Returns:
            The created model configuration
        """
        config = self._read_config()
        models = config.get("model_list", [])

        # Check if model already exists
        if any(m.get("model_name") == model_name for m in models):
            raise ValueError(f"Model with name '{model_name}' already exists")

        # Build litellm_params with openai/ prefix for model field
        litellm_params = {
            "model": f"openai/{model_id}"
        }

        # Add optional parameters
        if api_base:
            litellm_params["api_base"] = api_base

        if api_key:
            # Store API key as environment variable reference
            env_var = f"{provider.upper()}_{model_name.upper().replace('-', '_')}_API_KEY"
            litellm_params["api_key"] = f"os.environ/{env_var}"
            # Note: Actual environment variable should be set externally
            logger.info(f"API key should be set in environment as {env_var}")

        # Merge custom parameters
        if custom_params:
            litellm_params.update(custom_params)

        # Create model entry
        model_entry = {
            "model_name": model_name,
            "litellm_params": litellm_params,
            "model_info": {
                "id": model_id,
                "provider": provider,
                "created_at": datetime.now().isoformat()
            }
        }

        models.append(model_entry)
        config["model_list"] = models
        self._write_config(config)

        logger.info(f"Added model: {model_name}")
        return model_entry

    def update_model(self, model_name: str, **updates) -> Dict[str, Any]:
        """
        Update an existing model

        Args:
            model_name: Model to update
            **updates: Fields to update (provider, model_id, api_base, api_key, custom_params)

        Returns:
            Updated model configuration
        """
        config = self._read_config()
        models = config.get("model_list", [])

        model_index = None
        for i, model in enumerate(models):
            if model.get("model_name") == model_name:
                model_index = i
                break

        if model_index is None:
            raise ValueError(f"Model '{model_name}' not found")

        model = models[model_index]
        litellm_params = model.get("litellm_params", {})
        model_info = model.get("model_info", {})

        # Update fields
        if "model_id" in updates:
            litellm_params["model"] = f"openai/{updates['model_id']}"
            model_info["id"] = updates["model_id"]

        if "provider" in updates:
            model_info["provider"] = updates["provider"]

        if "api_base" in updates:
            if updates["api_base"]:
                litellm_params["api_base"] = updates["api_base"]
            elif "api_base" in litellm_params:
                del litellm_params["api_base"]

        if "api_key" in updates and updates["api_key"]:
            provider = model_info.get("provider", "custom")
            env_var = f"{provider.upper()}_{model_name.upper().replace('-', '_')}_API_KEY"
            litellm_params["api_key"] = f"os.environ/{env_var}"

        if "custom_params" in updates and updates["custom_params"]:
            litellm_params.update(updates["custom_params"])

        # Update model entry
        model["litellm_params"] = litellm_params
        model["model_info"] = model_info
        model["model_info"]["updated_at"] = datetime.now().isoformat()

        models[model_index] = model
        config["model_list"] = models
        self._write_config(config)

        logger.info(f"Updated model: {model_name}")
        return model

    def delete_model(self, model_name: str) -> bool:
        """
        Delete a model from configuration

        Args:
            model_name: Model to delete

        Returns:
            True if deleted, False if not found
        """
        config = self._read_config()
        models = config.get("model_list", [])

        original_count = len(models)
        models = [m for m in models if m.get("model_name") != model_name]

        if len(models) == original_count:
            return False

        config["model_list"] = models
        self._write_config(config)

        logger.info(f"Deleted model: {model_name}")
        return True

    def get_settings(self) -> Dict[str, Any]:
        """Get LiteLLM settings"""
        config = self._read_config()
        return {
            "litellm_settings": config.get("litellm_settings", {}),
            "general_settings": config.get("general_settings", {})
        }

    def update_settings(self, litellm_settings: Optional[Dict[str, Any]] = None,
                       general_settings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Update LiteLLM settings

        Args:
            litellm_settings: LiteLLM specific settings
            general_settings: General configuration settings

        Returns:
            Updated settings
        """
        config = self._read_config()

        if litellm_settings:
            config["litellm_settings"] = {**config.get("litellm_settings", {}), **litellm_settings}

        if general_settings:
            config["general_settings"] = {**config.get("general_settings", {}), **general_settings}

        self._write_config(config)

        logger.info("Updated settings")
        return self.get_settings()

    def get_config_path(self) -> str:
        """Get absolute path to config file"""
        return str(self.config_path.absolute())

    def get_last_modified(self) -> Optional[datetime]:
        """Get last modification time of config file"""
        return self.last_modified
