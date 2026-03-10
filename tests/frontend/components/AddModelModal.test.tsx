/**
 * Component tests for AddModelModal
 * Tests modal form validation and submission
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';
import AddModelModal from '@/components/AddModelModal';

describe('AddModelModal Component', () => {
  let mockOnSubmit: ReturnType<typeof vi.fn>;
  let mockOnClose: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    mockOnSubmit = vi.fn();
    mockOnClose = vi.fn();
  });

  it('should render modal when open', () => {
    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByText('添加模型')).toBeInTheDocument();
  });

  it('should not render modal when closed', () => {
    render(
      <AddModelModal
        isOpen={false}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('should render all form fields', () => {
    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    expect(screen.getByLabelText(/模型别名/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/实际模型名/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/后端地址/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/API Key/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/用途说明/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/启用状态/i)).toBeInTheDocument();
  });

  it('should validate required fields', async () => {
    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    const submitButton = screen.getByRole('button', { name: /确定/i });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/模型别名不能为空/i)).toBeInTheDocument();
      expect(screen.getByText(/实际模型名不能为空/i)).toBeInTheDocument();
      expect(screen.getByText(/后端地址不能为空/i)).toBeInTheDocument();
    });

    expect(mockOnSubmit).not.toHaveBeenCalled();
  });

  it('should submit form with valid data', async () => {
    const user = userEvent.setup();

    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    // Fill in form
    await user.type(screen.getByLabelText(/模型别名/i), 'test-model');
    await user.type(
      screen.getByLabelText(/实际模型名/i),
      'tensorzero::model_name::qwen3'
    );
    await user.type(
      screen.getByLabelText(/后端地址/i),
      'http://test:3000/v1'
    );
    await user.type(screen.getByLabelText(/用途说明/i), 'Test model');

    // Submit form
    const submitButton = screen.getByRole('button', { name: /确定/i });
    await user.click(submitButton);

    await waitFor(() => {
      expect(mockOnSubmit).toHaveBeenCalledWith({
        alias: 'test-model',
        backend_model: 'tensorzero::model_name::qwen3',
        api_base: 'http://test:3000/v1',
        api_key: 'none',
        enabled: true,
        description: 'Test model'
      });
    });
  });

  it('should populate form with initial data when editing', () => {
    const initialData = {
      alias: 'existing-model',
      backend_model: 'tensorzero::model_name::qwen3',
      api_base: 'http://test:3000/v1',
      api_key: 'none',
      enabled: false,
      description: 'Existing model'
    };

    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
        initialData={initialData}
      />
    );

    expect(screen.getByDisplayValue('existing-model')).toBeInTheDocument();
    expect(screen.getByDisplayValue('tensorzero::model_name::qwen3')).toBeInTheDocument();
    expect(screen.getByDisplayValue('http://test:3000/v1')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Existing model')).toBeInTheDocument();
  });

  it('should close modal when cancel button is clicked', async () => {
    const user = userEvent.setup();

    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    const cancelButton = screen.getByRole('button', { name: /取消/i });
    await user.click(cancelButton);

    expect(mockOnClose).toHaveBeenCalled();
  });

  it('should close modal on backdrop click', async () => {
    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    const backdrop = screen.getByRole('dialog').parentElement;
    if (backdrop) {
      fireEvent.click(backdrop);
      expect(mockOnClose).toHaveBeenCalled();
    }
  });

  it('should toggle enabled switch', async () => {
    const user = userEvent.setup();

    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    const enabledSwitch = screen.getByLabelText(/启用状态/i);

    // Should be enabled by default
    expect(enabledSwitch).toBeChecked();

    // Toggle off
    await user.click(enabledSwitch);
    expect(enabledSwitch).not.toBeChecked();

    // Toggle back on
    await user.click(enabledSwitch);
    expect(enabledSwitch).toBeChecked();
  });

  it('should clear form after successful submission', async () => {
    const user = userEvent.setup();

    render(
      <AddModelModal
        isOpen={true}
        onClose={mockOnClose}
        onSubmit={mockOnSubmit}
      />
    );

    // Fill in form
    await user.type(screen.getByLabelText(/模型别名/i), 'test-model');

    // Submit
    const submitButton = screen.getByRole('button', { name: /确定/i });
    await user.click(submitButton);

    await waitFor(() => {
      expect(mockOnSubmit).toHaveBeenCalled();
    });

    // Form should be cleared
    expect(screen.getByLabelText(/模型别名/i)).toHaveValue('');
  });
});

describe('AddModelModal Validation', () => {
  it('should validate URL format for api_base', async () => {
    const user = userEvent.setup();

    render(
      <AddModelModal
        isOpen={true}
        onClose={vi.fn()}
        onSubmit={vi.fn()}
      />
    );

    const apiBaseInput = screen.getByLabelText(/后端地址/i);

    // Invalid URL
    await user.type(apiBaseInput, 'invalid-url');
    await user.tab();

    await waitFor(() => {
      expect(screen.getByText(/请输入有效的URL/i)).toBeInTheDocument();
    });
  });

  it('should validate alias format', async () => {
    const user = userEvent.setup();

    render(
      <AddModelModal
        isOpen={true}
        onClose={vi.fn()}
        onSubmit={vi.fn()}
      />
    );

    const aliasInput = screen.getByLabelText(/模型别名/i);

    // Invalid characters
    await user.type(aliasInput, 'invalid alias with spaces');
    await user.tab();

    await waitFor(() => {
      expect(
        screen.getByText(/别名只能包含字母、数字、连字符和下划线/i)
      ).toBeInTheDocument();
    });
  });

  it('should show character limit for description', async () => {
    const user = userEvent.setup();

    render(
      <AddModelModal
        isOpen={true}
        onClose={vi.fn()}
        onSubmit={vi.fn()}
      />
    );

    const descriptionInput = screen.getByLabelText(/用途说明/i);
    const longText = 'a'.repeat(500);

    await user.type(descriptionInput, longText);

    await waitFor(() => {
      expect(screen.getByText(/最多500个字符/i)).toBeInTheDocument();
    });
  });
});
