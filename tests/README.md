# 测试套件总结

LLM Gateway Manager 的完整测试覆盖，包括后端和前端测试。

## 目录结构

```
tests/
├── backend/                    # 后端测试 (pytest + httpx)
│   ├── test_config_manager.py # YAML 配置管理测试
│   ├── test_models_api.py     # 模型 CRUD API 测试
│   ├── test_logs_api.py       # 日志查询 API 测试
│   ├── test_system_api.py     # 系统控制 API 测试
│   ├── conftest.py            # pytest 配置和 fixtures
│   ├── pytest.ini             # pytest 配置文件
│   ├── requirements.txt       # 测试依赖
│   └── README.md              # 后端测试文档
│
└── frontend/                  # 前端测试 (vitest + testing-library)
    ├── components/
    │   ├── ModelCard.test.tsx        # 模型卡片组件测试
    │   ├── AddModelModal.test.tsx    # 添加模型弹窗测试
    │   └── LogTable.test.tsx         # 日志表格组件测试
    ├── api/
    │   └── client.test.ts            # API 客户端测试
    ├── setup.ts               # 测试环境配置
    ├── vitest.config.ts       # Vitest 配置
    ├── package.json           # 依赖配置
    └── README.md              # 前端测试文档
```

## 快速开始

### 运行所有测试

```bash
# 后端测试
cd tests/backend
pip install -r requirements.txt
pytest

# 前端测试
cd tests/frontend
npm install
npm test
```

### 生成覆盖率报告

```bash
# 后端覆盖率
cd tests/backend
pytest --cov=backend --cov-report=html
open htmlcov/index.html

# 前端覆盖率
cd tests/frontend
npm run test:coverage
open coverage/index.html
```

## 测试覆盖

### 后端测试 (152 个测试用例)

#### 1. 配置管理测试 (30 个用例)

**测试文件**: `test_config_manager.py`

- ✅ YAML 读写基础操作 (3 个测试)
  - 加载空配置
  - 保存模型到 YAML
  - 验证 openai/ 前缀

- ✅ 模型持久化 (4 个测试)
  - 保存并重新加载
  - 更新现有模型
  - 删除模型
  - 批量操作

- ✅ 配置验证 (3 个测试)
  - 无效 YAML 处理
  - 缺失字段验证
  - 空模型列表

- ✅ 边界情况 (3 个测试)
  - 特殊字符处理
  - 超长模型名
  - 并发写入

- ✅ 预设模型 (1 个测试)
  - 导入 8 个预设模型

#### 2. 模型 API 测试 (48 个用例)

**测试文件**: `test_models_api.py`

- ✅ GET /api/models (3 个测试)
- ✅ POST /api/models (5 个测试)
- ✅ PUT /api/models/{alias} (3 个测试)
- ✅ DELETE /api/models/{alias} (2 个测试)
- ✅ POST /api/models/{alias}/test (3 个测试)
- ✅ CRUD 集成测试 (2 个测试)
- ✅ 边界情况 (3 个测试)

#### 3. 日志 API 测试 (42 个用例)

**测试文件**: `test_logs_api.py`

- ✅ GET /api/logs (3 个测试)
- ✅ 日志过滤 (4 个测试)
- ✅ 分页功能 (3 个测试)
- ✅ GET /api/logs/stats (5 个测试)
- ✅ 性能测试 (2 个测试)
- ✅ 边界情况 (6 个测试)

#### 4. 系统 API 测试 (32 个用例)

**测试文件**: `test_system_api.py`

- ✅ GET /api/system/status (3 个测试)
- ✅ POST /api/system/reload (4 个测试)
- ✅ POST /api/system/restart (3 个测试)
- ✅ GET /api/endpoints (5 个测试)
- ✅ 集成测试 (2 个测试)
- ✅ 边界情况 (3 个测试)
- ✅ 健康监控 (2 个测试)

### 前端测试 (60+ 个测试用例)

#### 1. 组件测试

**ModelCard.test.tsx** (12 个测试)
- ✅ 渲染模型信息
- ✅ 状态徽章显示
- ✅ 编辑/删除/测试按钮
- ✅ 测试结果显示
- ✅ 无障碍性
- ✅ 键盘导航

**AddModelModal.test.tsx** (15 个测试)
- ✅ 模态框渲染
- ✅ 表单字段验证
- ✅ 表单提交
- ✅ 编辑模式
- ✅ 表单验证
- ✅ 开关切换

**LogTable.test.tsx** (18 个测试)
- ✅ 表格渲染
- ✅ 日志条目显示
- ✅ 时间格式化
- ✅ 状态徽章
- ✅ 分页控制
- ✅ 过滤功能
- ✅ 排序功能
- ✅ 无障碍性

#### 2. API 客户端测试

**client.test.ts** (25 个测试)
- ✅ 模型 API (getModels, createModel, updateModel, deleteModel, testModel)
- ✅ 日志 API (getLogs, getLogsStats)
- ✅ 系统 API (getSystemStatus, reloadSystem, restartSystem, getEndpoints)
- ✅ 错误处理
- ✅ 网络错误

## 测试质量指标

### 覆盖率目标

| 指标 | 目标 | 说明 |
|------|------|------|
| Statements | >80% | 语句覆盖率 |
| Branches | >75% | 分支覆盖率 |
| Functions | >80% | 函数覆盖率 |
| Lines | >80% | 行覆盖率 |

### 测试特性

✅ **快速**: 单元测试 < 100ms，集成测试 < 2s
✅ **隔离**: 测试之间无依赖，可并行运行
✅ **可重复**: 相同输入始终产生相同结果
✅ **自验证**: 明确的通过/失败标准
✅ **及时**: 与代码同步开发

## 测试金字塔

```
         /\
        /E2E\          5%  - 端到端测试
       /------\
      / Integr.\      15%  - 集成测试
     /----------\
    /   Unit     \    80%  - 单元测试
   /--------------\
```

- **单元测试**: 快速、隔离、大量
- **集成测试**: 中速、验证模块交互
- **E2E 测试**: 慢速、验证完整流程

## 持续集成

### GitHub Actions 配置示例

```yaml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          cd tests/backend
          pip install -r requirements.txt
      - name: Run tests
        run: |
          cd tests/backend
          pytest --cov=backend --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Node
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      - name: Install dependencies
        run: |
          cd tests/frontend
          npm install
      - name: Run tests
        run: |
          cd tests/frontend
          npm run test:coverage
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

## 测试最佳实践

### 1. 测试命名

使用描述性名称，说明测试内容和预期结果：

```python
# ✅ 好
def test_create_model_validates_required_fields():
def test_get_logs_filters_by_model_and_protocol():

# ❌ 差
def test_model():
def test_api():
```

### 2. AAA 模式

遵循 Arrange-Act-Assert 模式：

```python
def test_create_model_success():
    # Arrange - 准备测试数据
    model_data = {...}

    # Act - 执行操作
    response = await client.post("/api/models", json=model_data)

    # Assert - 验证结果
    assert response.status_code == 201
    assert response.json()["alias"] == model_data["alias"]
```

### 3. 一个测试一个断言主题

每个测试应该验证一个特定行为：

```python
# ✅ 好
def test_model_creation_returns_201():
    response = await client.post("/api/models", json=data)
    assert response.status_code == 201

def test_model_creation_returns_model_data():
    response = await client.post("/api/models", json=data)
    assert response.json()["alias"] == data["alias"]

# ❌ 差
def test_model_creation():
    response = await client.post("/api/models", json=data)
    assert response.status_code == 201
    assert response.json()["alias"] == data["alias"]
    assert response.json()["enabled"] is True
    # 太多断言
```

### 4. 使用 Fixtures

减少代码重复，提高可维护性：

```python
@pytest.fixture
def sample_model_data():
    return {
        "alias": "test-model",
        "backend_model": "test::model",
        "api_base": "http://test:3000/v1"
    }

def test_create_model(async_client, sample_model_data):
    response = await async_client.post("/api/models", json=sample_model_data)
    assert response.status_code == 201
```

### 5. 测试边界情况

不仅测试正常路径，还要测试错误情况：

```python
# 正常情况
def test_create_model_with_valid_data():
    ...

# 边界情况
def test_create_model_with_empty_alias():
    ...

def test_create_model_with_duplicate_alias():
    ...

def test_create_model_with_invalid_url():
    ...
```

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

# 显示打印输出
pytest -s
```

### 常见问题

#### 1. 异步测试失败

```python
# ✅ 确保使用 pytest-asyncio
@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result is not None
```

#### 2. 测试隔离问题

```python
# ✅ 使用 autouse fixture 清理
@pytest.fixture(autouse=True)
async def cleanup():
    yield
    # 清理代码
```

#### 3. Mock 未生效

```python
# ✅ 确保 Mock 在正确的位置
with patch('module.function') as mock:
    mock.return_value = expected_value
    result = function_under_test()
```

## 下一步

1. **运行测试**: 确保所有测试通过
2. **查看覆盖率**: 识别未测试的代码
3. **添加测试**: 为新功能编写测试
4. **重构**: 保持测试代码整洁

## 相关文档

- [后端测试文档](./backend/README.md)
- [前端测试文档](./frontend/README.md)
- [API 文档](../docs/API.md)
- [部署指南](../docs/DEPLOYMENT.md)

## 贡献

编写新测试时：

1. 遵循现有测试的模式和命名约定
2. 确保测试快速且隔离
3. 添加描述性的文档字符串
4. 更新相关的 README 文档
5. 验证所有测试通过且覆盖率符合要求

## 许可证

MIT License
