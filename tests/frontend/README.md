# Frontend Tests

前端测试套件，使用 Vitest + React Testing Library。

## 运行测试

```bash
cd tests/frontend

# 安装依赖
npm install

# 运行所有测试
npm test

# 运行测试（带 UI）
npm run test:ui

# 生成覆盖率报告
npm run test:coverage
```

## 测试文件

### 组件测试

- `components/ModelCard.test.tsx` - 模型卡片组件测试
- `components/AddModelModal.test.tsx` - 添加模型弹窗测试
- `components/LogTable.test.tsx` - 日志表格组件测试

### API 客户端测试

- `api/client.test.ts` - API 客户端测试

## 测试覆盖率

目标覆盖率:
- Statements: >80%
- Branches: >75%
- Functions: >80%
- Lines: >80%

## 编写测试

使用 Vitest + React Testing Library:

```typescript
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import MyComponent from '@/components/MyComponent';

describe('MyComponent', () => {
  it('should render correctly', () => {
    render(<MyComponent />);
    expect(screen.getByText('Hello')).toBeInTheDocument();
  });
});
```
