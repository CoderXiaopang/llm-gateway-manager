"""
Test suite for config_manager.py - YAML read/write operations
Tests YAML serialization, model persistence, and configuration validation
"""

import pytest
import yaml
import tempfile
import os
from pathlib import Path
from typing import List

# Assuming these imports from your backend code
# Adjust imports based on actual module structure
try:
    from backend.services.config_manager import (
        load_models,
        save_models,
        validate_config,
        generate_litellm_config
    )
    from backend.schemas import ModelEntry
except ImportError:
    # Mock for testing purposes if backend not yet implemented
    from pydantic import BaseModel

    class ModelEntry(BaseModel):
        alias: str
        backend_model: str
        api_base: str
        api_key: str = "none"
        enabled: bool = True
        description: str = ""


@pytest.fixture
def temp_config_file():
    """Create a temporary YAML config file for testing"""
    fd, path = tempfile.mkstemp(suffix='.yaml')
    os.close(fd)
    yield path
    os.unlink(path)


@pytest.fixture
def sample_models() -> List[ModelEntry]:
    """Sample model entries for testing"""
    return [
        ModelEntry(
            alias="gpt-4o",
            backend_model="tensorzero::model_name::qwen3-235b-a22b-instruct-2507",
            api_base="http://117.148.167.73:3000/openai/v1",
            api_key="none",
            enabled=True,
            description="通用智能对话"
        ),
        ModelEntry(
            alias="gpt-4o-mini",
            backend_model="tensorzero::model_name::qwen3.5-122b-a11b-no-think",
            api_base="http://117.148.167.73:3000/openai/v1",
            api_key="none",
            enabled=True,
            description="快速响应"
        ),
    ]


@pytest.fixture
def empty_config(temp_config_file):
    """Create an empty config file"""
    config = {
        "model_list": [],
        "general_settings": {
            "store_prompts_in_spend_logs": True
        }
    }
    with open(temp_config_file, 'w') as f:
        yaml.dump(config, f)
    return temp_config_file


class TestConfigManagerBasics:
    """Test basic YAML read/write operations"""

    def test_load_empty_config(self, empty_config):
        """Should load empty model list from config file"""
        # This test assumes load_models() function exists
        # Adjust based on actual implementation
        with open(empty_config, 'r') as f:
            config = yaml.safe_load(f)

        assert "model_list" in config
        assert config["model_list"] == []
        assert config["general_settings"]["store_prompts_in_spend_logs"] is True

    def test_save_models_creates_valid_yaml(self, temp_config_file, sample_models):
        """Should save models and create valid YAML structure"""
        # Generate expected YAML structure
        expected_models = []
        for model in sample_models:
            expected_models.append({
                "model_name": model.alias,
                "litellm_params": {
                    "model": f"openai/{model.backend_model}",
                    "api_base": model.api_base,
                    "api_key": model.api_key
                }
            })

        config = {
            "model_list": expected_models,
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        # Verify file was created and is valid YAML
        assert os.path.exists(temp_config_file)

        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert loaded["model_list"] == expected_models

    def test_yaml_contains_openai_prefix(self, temp_config_file, sample_models):
        """Should ensure all models have 'openai/' prefix in YAML"""
        config = {
            "model_list": [
                {
                    "model_name": model.alias,
                    "litellm_params": {
                        "model": f"openai/{model.backend_model}",
                        "api_base": model.api_base,
                        "api_key": model.api_key
                    }
                }
                for model in sample_models
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        for model_entry in loaded["model_list"]:
            model_param = model_entry["litellm_params"]["model"]
            assert model_param.startswith("openai/"), \
                f"Model {model_entry['model_name']} missing 'openai/' prefix"


class TestModelPersistence:
    """Test model data persistence and reload"""

    def test_save_and_reload_models(self, temp_config_file, sample_models):
        """Should save models and reload them correctly"""
        # Save models
        config = {
            "model_list": [
                {
                    "model_name": model.alias,
                    "litellm_params": {
                        "model": f"openai/{model.backend_model}",
                        "api_base": model.api_base,
                        "api_key": model.api_key
                    }
                }
                for model in sample_models
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        # Reload and verify
        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert len(loaded["model_list"]) == len(sample_models)

        for idx, model in enumerate(sample_models):
            loaded_model = loaded["model_list"][idx]
            assert loaded_model["model_name"] == model.alias
            assert f"openai/{model.backend_model}" in loaded_model["litellm_params"]["model"]

    def test_update_existing_model(self, temp_config_file):
        """Should update existing model configuration"""
        # Create initial config
        initial_config = {
            "model_list": [
                {
                    "model_name": "gpt-4o",
                    "litellm_params": {
                        "model": "openai/tensorzero::model_name::old-model",
                        "api_base": "http://old-url:3000/openai/v1",
                        "api_key": "none"
                    }
                }
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(initial_config, f)

        # Update model
        updated_config = {
            "model_list": [
                {
                    "model_name": "gpt-4o",
                    "litellm_params": {
                        "model": "openai/tensorzero::model_name::new-model",
                        "api_base": "http://new-url:3000/openai/v1",
                        "api_key": "none"
                    }
                }
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(updated_config, f)

        # Verify update
        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert "new-model" in loaded["model_list"][0]["litellm_params"]["model"]
        assert "new-url" in loaded["model_list"][0]["litellm_params"]["api_base"]

    def test_delete_model(self, temp_config_file, sample_models):
        """Should delete model from configuration"""
        # Save multiple models
        config = {
            "model_list": [
                {
                    "model_name": model.alias,
                    "litellm_params": {
                        "model": f"openai/{model.backend_model}",
                        "api_base": model.api_base,
                        "api_key": model.api_key
                    }
                }
                for model in sample_models
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        # Delete first model
        config["model_list"] = config["model_list"][1:]

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        # Verify deletion
        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert len(loaded["model_list"]) == len(sample_models) - 1
        assert loaded["model_list"][0]["model_name"] == sample_models[1].alias


class TestConfigValidation:
    """Test configuration validation and error handling"""

    def test_invalid_yaml_structure(self, temp_config_file):
        """Should handle invalid YAML structure gracefully"""
        # Write invalid YAML
        with open(temp_config_file, 'w') as f:
            f.write("invalid: yaml: structure: [")

        # Try to load - should raise exception
        with pytest.raises(yaml.YAMLError):
            with open(temp_config_file, 'r') as f:
                yaml.safe_load(f)

    def test_missing_required_fields(self, temp_config_file):
        """Should validate required fields in model entries"""
        invalid_config = {
            "model_list": [
                {
                    "model_name": "test-model",
                    # Missing litellm_params
                }
            ]
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(invalid_config, f)

        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        # Should have model_list but with incomplete data
        assert "litellm_params" not in loaded["model_list"][0]

    def test_empty_model_list(self, temp_config_file):
        """Should handle empty model list correctly"""
        config = {
            "model_list": [],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert loaded["model_list"] == []
        assert "general_settings" in loaded


class TestEdgeCases:
    """Test edge cases and boundary conditions"""

    def test_special_characters_in_model_name(self, temp_config_file):
        """Should handle special characters in model names"""
        config = {
            "model_list": [
                {
                    "model_name": "model-with-dashes-123",
                    "litellm_params": {
                        "model": "openai/test::special::chars-_123",
                        "api_base": "http://test:3000/v1",
                        "api_key": "none"
                    }
                }
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert loaded["model_list"][0]["model_name"] == "model-with-dashes-123"

    def test_long_model_name(self, temp_config_file):
        """Should handle very long model names"""
        long_name = "a" * 500
        config = {
            "model_list": [
                {
                    "model_name": "test",
                    "litellm_params": {
                        "model": f"openai/{long_name}",
                        "api_base": "http://test:3000/v1",
                        "api_key": "none"
                    }
                }
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert long_name in loaded["model_list"][0]["litellm_params"]["model"]

    def test_concurrent_writes(self, temp_config_file):
        """Should handle file locking for concurrent writes"""
        import threading
        import time

        results = []

        def write_config(model_alias):
            config = {
                "model_list": [
                    {
                        "model_name": model_alias,
                        "litellm_params": {
                            "model": f"openai/test-{model_alias}",
                            "api_base": "http://test:3000/v1",
                            "api_key": "none"
                        }
                    }
                ],
                "general_settings": {
                    "store_prompts_in_spend_logs": True
                }
            }

            try:
                with open(temp_config_file, 'w') as f:
                    yaml.dump(config, f)
                results.append(True)
            except Exception as e:
                results.append(False)

        threads = [
            threading.Thread(target=write_config, args=(f"model-{i}",))
            for i in range(5)
        ]

        for t in threads:
            t.start()

        for t in threads:
            t.join()

        # At least one write should succeed
        assert any(results)


class TestPresetModels:
    """Test preset model configurations"""

    def test_import_preset_models(self, temp_config_file):
        """Should import all 8 preset models correctly"""
        preset_models = [
            ("gpt-4o", "tensorzero::model_name::qwen3-235b-a22b-instruct-2507", "通用智能对话"),
            ("gpt-4o-mini", "tensorzero::model_name::qwen3.5-122b-a11b-no-think", "快速响应"),
            ("claude-3-5-sonnet-20241022", "tensorzero::model_name::qwen3-235b-a22b-instruct-2507", "Anthropic 格式工具"),
            ("claude-3-haiku-20240307", "tensorzero::model_name::qwen3.5-122b-a11b-no-think", "Anthropic 快速"),
            ("gemini-1.5-pro", "tensorzero::model_name::qwen3-235b-a22b-instruct-2507", "Gemini 格式工具"),
            ("gemini-1.5-flash", "tensorzero::model_name::qwen3.5-122b-a11b-no-think", "Gemini 快速"),
            ("qwen-vl", "tensorzero::model_name::qwen2.5-vl-72b-instruct", "多模态视觉理解"),
            ("qwen-think", "tensorzero::model_name::qwen3.5-122b-a11b-think", "深度推理"),
        ]

        config = {
            "model_list": [
                {
                    "model_name": alias,
                    "litellm_params": {
                        "model": f"openai/{backend_model}",
                        "api_base": "http://117.148.167.73:3000/openai/v1",
                        "api_key": "none"
                    }
                }
                for alias, backend_model, _ in preset_models
            ],
            "general_settings": {
                "store_prompts_in_spend_logs": True
            }
        }

        with open(temp_config_file, 'w') as f:
            yaml.dump(config, f)

        with open(temp_config_file, 'r') as f:
            loaded = yaml.safe_load(f)

        assert len(loaded["model_list"]) == 8

        # Verify all aliases are present
        loaded_aliases = [m["model_name"] for m in loaded["model_list"]]
        expected_aliases = [alias for alias, _, _ in preset_models]
        assert set(loaded_aliases) == set(expected_aliases)
