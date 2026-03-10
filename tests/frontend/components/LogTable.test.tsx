/**
 * Component tests for LogTable
 * Tests log display, filtering, and pagination
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, within } from '@testing-library/react';
import '@testing-library/jest-dom';
import LogTable from '@/components/LogTable';

const mockLogs = [
  {
    id: 'req_1',
    timestamp: '2024-03-09T10:30:45Z',
    model: 'gpt-4o',
    protocol: 'openai',
    status: 'success',
    latency_ms: 1234,
    input_tokens: 45,
    output_tokens: 128,
    total_tokens: 173
  },
  {
    id: 'req_2',
    timestamp: '2024-03-09T10:31:12Z',
    model: 'claude-3-5-sonnet-20241022',
    protocol: 'anthropic',
    status: 'error',
    latency_ms: 5000,
    input_tokens: 30,
    output_tokens: 0,
    total_tokens: 30
  }
];

describe('LogTable Component', () => {
  it('should render table headers correctly', () => {
    render(<LogTable logs={mockLogs} />);

    expect(screen.getByText('时间')).toBeInTheDocument();
    expect(screen.getByText('协议')).toBeInTheDocument();
    expect(screen.getByText('模型')).toBeInTheDocument();
    expect(screen.getByText('状态')).toBeInTheDocument();
    expect(screen.getByText('耗时')).toBeInTheDocument();
    expect(screen.getByText('Input Token')).toBeInTheDocument();
    expect(screen.getByText('Output Token')).toBeInTheDocument();
  });

  it('should render all log entries', () => {
    render(<LogTable logs={mockLogs} />);

    expect(screen.getByText('gpt-4o')).toBeInTheDocument();
    expect(screen.getByText('claude-3-5-sonnet-20241022')).toBeInTheDocument();
  });

  it('should format timestamps correctly', () => {
    render(<LogTable logs={mockLogs} />);

    // Should display formatted time
    expect(screen.getByText(/2024-03-09/)).toBeInTheDocument();
    expect(screen.getByText(/10:30/)).toBeInTheDocument();
  });

  it('should display protocol badges', () => {
    render(<LogTable logs={mockLogs} />);

    expect(screen.getByText('openai')).toBeInTheDocument();
    expect(screen.getByText('anthropic')).toBeInTheDocument();
  });

  it('should display status badges with correct colors', () => {
    render(<LogTable logs={mockLogs} />);

    const successBadge = screen.getByText('成功');
    const errorBadge = screen.getByText('失败');

    expect(successBadge).toBeInTheDocument();
    expect(errorBadge).toBeInTheDocument();

    // Should have different styles
    expect(successBadge).toHaveClass(/success|green/i);
    expect(errorBadge).toHaveClass(/error|red/i);
  });

  it('should format latency with units', () => {
    render(<LogTable logs={mockLogs} />);

    expect(screen.getByText('1234ms')).toBeInTheDocument();
    expect(screen.getByText('5000ms')).toBeInTheDocument();
  });

  it('should display token counts', () => {
    render(<LogTable logs={mockLogs} />);

    expect(screen.getByText('45')).toBeInTheDocument();
    expect(screen.getByText('128')).toBeInTheDocument();
    expect(screen.getByText('30')).toBeInTheDocument();
  });

  it('should handle empty logs array', () => {
    render(<LogTable logs={[]} />);

    expect(screen.getByText(/暂无日志|没有数据/i)).toBeInTheDocument();
  });

  it('should sort by timestamp by default', () => {
    render(<LogTable logs={mockLogs} />);

    const rows = screen.getAllByRole('row').slice(1); // Skip header
    const firstRow = rows[0];
    const secondRow = rows[1];

    // Most recent should be first
    expect(within(firstRow).getByText('10:31')).toBeInTheDocument();
    expect(within(secondRow).getByText('10:30')).toBeInTheDocument();
  });

  it('should support column sorting', async () => {
    render(<LogTable logs={mockLogs} sortable={true} />);

    const latencyHeader = screen.getByText('耗时');
    fireEvent.click(latencyHeader);

    // Should sort by latency ascending
    const rows = screen.getAllByRole('row').slice(1);
    const firstRow = rows[0];

    expect(within(firstRow).getByText('1234ms')).toBeInTheDocument();
  });
});

describe('LogTable Pagination', () => {
  const manyLogs = Array.from({ length: 100 }, (_, i) => ({
    id: `req_${i}`,
    timestamp: new Date(Date.now() - i * 60000).toISOString(),
    model: 'gpt-4o',
    protocol: 'openai',
    status: 'success',
    latency_ms: 1000 + i,
    input_tokens: 10 + i,
    output_tokens: 20 + i,
    total_tokens: 30 + i * 2
  }));

  it('should paginate logs', () => {
    render(<LogTable logs={manyLogs} pageSize={10} />);

    const rows = screen.getAllByRole('row').slice(1);

    // Should show only 10 rows per page
    expect(rows).toHaveLength(10);
  });

  it('should show pagination controls', () => {
    render(<LogTable logs={manyLogs} pageSize={10} />);

    expect(screen.getByRole('button', { name: /上一页|previous/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /下一页|next/i })).toBeInTheDocument();
    expect(screen.getByText(/第 1 页/i)).toBeInTheDocument();
  });

  it('should navigate between pages', async () => {
    render(<LogTable logs={manyLogs} pageSize={10} />);

    const nextButton = screen.getByRole('button', { name: /下一页|next/i });
    fireEvent.click(nextButton);

    // Should show page 2
    expect(screen.getByText(/第 2 页/i)).toBeInTheDocument();
  });

  it('should disable previous button on first page', () => {
    render(<LogTable logs={manyLogs} pageSize={10} />);

    const prevButton = screen.getByRole('button', { name: /上一页|previous/i });
    expect(prevButton).toBeDisabled();
  });

  it('should disable next button on last page', () => {
    render(<LogTable logs={manyLogs.slice(0, 10)} pageSize={10} />);

    const nextButton = screen.getByRole('button', { name: /下一页|next/i });
    expect(nextButton).toBeDisabled();
  });
});

describe('LogTable Filtering', () => {
  it('should filter by model', () => {
    const onFilterChange = vi.fn();

    render(
      <LogTable
        logs={mockLogs}
        onFilterChange={onFilterChange}
        filterable={true}
      />
    );

    const modelFilter = screen.getByLabelText(/模型/i);
    fireEvent.change(modelFilter, { target: { value: 'gpt-4o' } });

    expect(onFilterChange).toHaveBeenCalledWith({ model: 'gpt-4o' });
  });

  it('should filter by protocol', () => {
    const onFilterChange = vi.fn();

    render(
      <LogTable
        logs={mockLogs}
        onFilterChange={onFilterChange}
        filterable={true}
      />
    );

    const protocolFilter = screen.getByLabelText(/协议/i);
    fireEvent.change(protocolFilter, { target: { value: 'openai' } });

    expect(onFilterChange).toHaveBeenCalledWith({ protocol: 'openai' });
  });

  it('should filter by status', () => {
    const onFilterChange = vi.fn();

    render(
      <LogTable
        logs={mockLogs}
        onFilterChange={onFilterChange}
        filterable={true}
      />
    );

    const statusFilter = screen.getByLabelText(/状态/i);
    fireEvent.change(statusFilter, { target: { value: 'success' } });

    expect(onFilterChange).toHaveBeenCalledWith({ status: 'success' });
  });
});

describe('LogTable Accessibility', () => {
  it('should have proper table semantics', () => {
    render(<LogTable logs={mockLogs} />);

    expect(screen.getByRole('table')).toBeInTheDocument();
    expect(screen.getAllByRole('row').length).toBeGreaterThan(0);
    expect(screen.getAllByRole('columnheader').length).toBeGreaterThan(0);
  });

  it('should support keyboard navigation', () => {
    render(<LogTable logs={mockLogs} />);

    const table = screen.getByRole('table');
    expect(table).toHaveAttribute('tabindex', '0');
  });
});
