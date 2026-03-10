# Backend Tests

后端测试套件，使用 pytest + httpx。

## 运行测试

```bash
cd tests/backend

# 安装依赖
pip install -r requirements.txt

# 运行所有测试
pytest

# 运行特定测试文件
pytest test_models_api.py

# 运行特定测试类
pytest test_models_api.py::TestModelsListEndpoint

# 运行特定测试
pytest test_models_api.py::TestModelsListEndpoint::test_get_models_empty_list

# 显示详细输出
pytest -v

# 生成覆盖率报告
pytest --cov=backend --cov-report=html

# 排除慢速测试
pytest -m "not slow"

# 仅运行集成测试
pytest -m integration
```

## 测试文件

### 1. test_config_manager.py

YAML 配置管理测试，包含：

- **基础 YAML 读写操作**
  - 加载空配置
  - 保存模型到 YAML
  - 验证 `openai/` 前缀

- **模型持久化**
  - 保存并重新加载模型
  - 更新现有模型
  - 删除模型

- **配置验证**
  - 无效 YAML 结构处理
  - 缺失必填字段验证
  - 空模型列表处理

- **边界情况**
  - 特殊字符处理
  - 超长模型名
  - 并发写入

- **预设模型**
  - 导入 8 个预设模型
  - 验证所有别名

### 2. test_models_api.py

模型 CRUD API 测试，包含：

- **GET /api/models**
  - 空列表返回
  - 模型列表返回
  - 字段完整性验证

- **POST /api/models**
  - 成功创建模型
  - 必填字段验证
  - 重复别名检测
  - 默认值应用
  - 触发 LiteLLM 重载

- **PUT /api/models/{alias}**
  - 成功更新模型
  - 不存在的模型（404）
  - 部分字段更新

- **DELETE /api/models/{alias}**
  - 成功删除模型
  - 不存在的模型（404）
  - 触发 LiteLLM 重载

- **POST /api/models/{alias}/test**
  - 成功连通性测试
  - 不存在的模型
  - 返回错误详情

- **集成测试**
  - 完整生命周期（CRUD）
  - 批量操作

- **边界情况**
  - 特殊字符别名
  - 超长描述
  - 空字段

### 3. test_logs_api.py

日志查询 API 测试，包含：

- **GET /api/logs**
  - 默认分页
  - 自定义分页
  - 日志结构验证

- **日志过滤**
  - 按模型过滤
  - 按协议过滤
  - 按时间范围过滤
  - 多参数组合过滤

- **分页功能**
  - 页面大小限制
  - 无效页码处理
  - 超出范围页码

- **GET /api/logs/stats**
  - 统计信息结构
  - 数值验证
  - 时间范围过滤
  - 按模型分组
  - 统计计算正确性

- **性能测试**
  - 大分页性能
  - 复杂过滤性能

- **边界情况**
  - 无效日期格式
  - 结束时间早于开始时间
  - 未知模型过滤
  - 无效协议过滤
  - 零页面大小
  - 负页码

### 4. test_system_api.py

系统控制 API 测试，包含：

- **GET /api/system/status**
  - 系统状态信息
  - LiteLLM 信息
  - 响应结构

- **POST /api/system/reload**
  - 成功重载配置
  - 触发 LiteLLM 更新
  - 响应格式
  - 并发重载请求

- **POST /api/system/restart**
  - 确认要求
  - 带确认重启
  - 响应格式

- **GET /api/endpoints**
  - 端点信息
  - 协议包含
  - 端点结构
  - Base URL 包含
  - 可用模型列表

- **集成测试**
  - 模型变更后重载
  - 重载后状态

- **边界情况**
  - 多次快速重载
  - 重载期间状态
  - 无效重启载荷

- **健康监控**
  - 健康检查响应时间
  - 持续健康监控

## 测试覆盖率

目标覆盖率:
- Statements: >80%
- Branches: >75%
- Functions: >80%
- Lines: >80%

查看覆盖率报告:

```bash
pytest --cov=backend --cov-report=html
open htmlcov/index.html
```

## 测试标记

使用测试标记来组织测试:

```python
@pytest.mark.slow  # 慢速测试
@pytest.mark.integration  # 集成测试
```

运行特定标记的测试:

```bash
pytest -m slow  # 仅慢速测试
pytest -m "not slow"  # 排除慢速测试
pytest -m integration  # 仅集成测试
```

## 编写测试

### 异步测试示例

```python
import pytest
import httpx

@pytest.mark.asyncio
async def test_get_models(async_client):
    response = await async_client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
```

### 使用 Fixtures

```python
@pytest.fixture
async def async_client():
    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        yield client

@pytest.fixture
def sample_model_data():
    return {
        "alias": "test-model",
        "backend_model": "test::model",
        "api_base": "http://test:3000/v1"
    }
```

## 最佳实践

1. **测试命名**: 使用描述性名称，说明测试内容和预期结果
   ```python
   def test_create_model_validates_required_fields()
   def test_get_logs_filters_by_model()
   ```

2. **测试结构**: 遵循 Arrange-Act-Assert 模式
   ```python
   # Arrange
   model_data = {...}

   # Act
   response = await client.post("/api/models", json=model_data)

   # Assert
   assert response.status_code == 201
   ```

3. **使用 Fixtures**: 减少代码重复，提高可维护性

4. **Mock 外部依赖**: 保持测试隔离和可重复性

5. **测试边界情况**: 不仅测试正常路径，还要测试错误情况

6. **保持测试快速**: 单元测试应在 100ms 内完成

## 故障排查

### 测试失败

```bash
# 显示详细输出
pytest -v

# 显示完整回溯
pytest --tb=long

# 在第一个失败时停止
pytest -x

# 显示本地变量
pytest -l
```

### 调试测试

```bash
# 使用 pdb 调试
pytest --pdb

# 在失败时进入 pdb
pytest --pdb -x
```

## 持续集成

测试应在每次代码提交时运行:

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      - name: Install dependencies
        run: |
          cd tests/backend
          pip install -r requirements.txt
      - name: Run tests
        run: |
          cd tests/backend
          pytest --cov=backend --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```
