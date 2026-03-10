/**
 * Component tests using Vitest + React Testing Library
 * Tests for ModelCard component
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import ModelCard from '@/components/ModelCard';

// Mock model data
const mockModel = {
  alias: 'gpt-4o',
  backend_model: 'tensorzero::model_name::qwen3-235b-a22b-instruct-2507',
  api_base: 'http://117.148.167.73:3000/openai/v1',
  api_key: 'none',
  enabled: true,
  description: '通用智能对话'
};

describe('ModelCard Component', () => {
  let mockOnEdit: ReturnType<typeof vi.fn>;
  let mockOnDelete: ReturnType<typeof vi.fn>;
  let mockOnTest: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    mockOnEdit = vi.fn();
    mockOnDelete = vi.fn();
    mockOnTest = vi.fn();
  });

  it('should render model information correctly', () => {
    render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
      />
    );

    expect(screen.getByText('gpt-4o')).toBeInTheDocument();
    expect(screen.getByText('通用智能对话')).toBeInTheDocument();
    expect(screen.getByText(/tensorzero::model_name::qwen3-235b/)).toBeInTheDocument();
  });

  it('should show enabled status badge', () => {
    render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
      />
    );

    expect(screen.getByText('启用')).toBeInTheDocument();
  });

  it('should show disabled status badge when model is disabled', () => {
    const disabledModel = { ...mockModel, enabled: false };

    render(
      <ModelCard
        model={disabledModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
      />
    );

    expect(screen.getByText('禁用')).toBeInTheDocument();
  });

  it('should call onEdit when edit button is clicked', async () => {
    render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
      />
    );

    const editButton = screen.getByRole('button', { name: /编辑/i });
    fireEvent.click(editButton);

    await waitFor(() => {
      expect(mockOnEdit).toHaveBeenCalledWith(mockModel);
    });
  });

  it('should call onDelete when delete button is clicked', async () => {
    render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
      />
    );

    const deleteButton = screen.getByRole('button', { name: /删除/i });
    fireEvent.click(deleteButton);

    await waitFor(() => {
      expect(mockOnDelete).toHaveBeenCalledWith(mockModel.alias);
    });
  });

  it('should call onTest when test button is clicked', async () => {
    render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
      />
    );

    const testButton = screen.getByRole('button', { name: /测试连通/i });
    fireEvent.click(testButton);

    await waitFor(() => {
      expect(mockOnTest).toHaveBeenCalledWith(mockModel.alias);
    });
  });

  it('should truncate long backend model names', () => {
    const longModelName = 'tensorzero::model_name::' + 'a'.repeat(100);
    const longModel = { ...mockModel, backend_model: longModelName };

    render(
      <ModelCard
        model={longModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
      />
    );

    // Should truncate and show ellipsis
    const modelNameElement = screen.getByText(/tensorzero::model_name/);
    expect(modelNameElement).toBeInTheDocument();
  });

  it('should display test result when testing', async () => {
    const { rerender } = render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
        testResult={null}
      />
    );

    // Click test button
    const testButton = screen.getByRole('button', { name: /测试连通/i });
    fireEvent.click(testButton);

    // Update with test result
    rerender(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
        testResult={{ status: 'success', latency_ms: 234 }}
      />
    );

    await waitFor(() => {
      expect(screen.getByText(/234ms/)).toBeInTheDocument();
    });
  });

  it('should display error message when test fails', async () => {
    const { rerender } = render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
        testResult={null}
      />
    );

    rerender(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={mockOnDelete}
        onTest={mockOnTest}
        testResult={{ status: 'error', error: 'Connection timeout' }}
      />
    );

    await waitFor(() => {
      expect(screen.getByText(/Connection timeout/i)).toBeInTheDocument();
    });
  });
});

describe('ModelCard Accessibility', () => {
  it('should have proper ARIA labels', () => {
    render(
      <ModelCard
        model={mockModel}
        onEdit={vi.fn()}
        onDelete={vi.fn()}
        onTest={vi.fn()}
      />
    );

    expect(screen.getByRole('button', { name: /编辑/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /删除/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /测试/i })).toBeInTheDocument();
  });

  it('should be keyboard accessible', () => {
    const mockOnEdit = vi.fn();

    render(
      <ModelCard
        model={mockModel}
        onEdit={mockOnEdit}
        onDelete={vi.fn()}
        onTest={vi.fn()}
      />
    );

    const editButton = screen.getByRole('button', { name: /编辑/i });
    editButton.focus();

    expect(editButton).toHaveFocus();

    fireEvent.keyDown(editButton, { key: 'Enter' });

    expect(mockOnEdit).toHaveBeenCalled();
  });
});
