/**
 * API client tests
 * Tests for API communication layer
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { rest } from 'msw';
import { setupServer } from 'msw/node';
import {
  getModels,
  createModel,
  updateModel,
  deleteModel,
  testModel,
  getLogs,
  getLogsStats,
  getSystemStatus,
  reloadSystem,
  restartSystem,
  getEndpoints
} from '@/api/client';

const API_BASE_URL = 'http://localhost:8000';

// Mock server
const server = setupServer();

beforeEach(() => server.listen());
afterEach(() => server.resetHandlers());
afterEach(() => server.close());

describe('Models API', () => {
  describe('getModels', () => {
    it('should fetch all models', async () => {
      const mockModels = [
        {
          alias: 'gpt-4o',
          backend_model: 'tensorzero::model_name::qwen3-235b',
          api_base: 'http://test:3000/v1',
          api_key: 'none',
          enabled: true,
          description: 'Test model'
        }
      ];

      server.use(
        rest.get(`${API_BASE_URL}/api/models`, (req, res, ctx) => {
          return res(ctx.json(mockModels));
        })
      );

      const models = await getModels();

      expect(models).toEqual(mockModels);
      expect(models).toHaveLength(1);
      expect(models[0].alias).toBe('gpt-4o');
    });

    it('should handle network errors', async () => {
      server.use(
        rest.get(`${API_BASE_URL}/api/models`, (req, res, ctx) => {
          return res.networkError('Network error');
        })
      );

      await expect(getModels()).rejects.toThrow();
    });

    it('should handle 500 errors', async () => {
      server.use(
        rest.get(`${API_BASE_URL}/api/models`, (req, res, ctx) => {
          return res(ctx.status(500), ctx.json({ error: 'Internal server error' }));
        })
      );

      await expect(getModels()).rejects.toThrow();
    });
  });

  describe('createModel', () => {
    it('should create a new model', async () => {
      const newModel = {
        alias: 'test-model',
        backend_model: 'tensorzero::model_name::qwen3',
        api_base: 'http://test:3000/v1',
        api_key: 'none',
        enabled: true,
        description: 'Test model'
      };

      server.use(
        rest.post(`${API_BASE_URL}/api/models`, async (req, res, ctx) => {
          const body = await req.json();
          expect(body).toEqual(newModel);
          return res(ctx.status(201), ctx.json(newModel));
        })
      );

      const result = await createModel(newModel);

      expect(result).toEqual(newModel);
    });

    it('should handle validation errors', async () => {
      server.use(
        rest.post(`${API_BASE_URL}/api/models`, (req, res, ctx) => {
          return res(
            ctx.status(422),
            ctx.json({
              error: 'Validation error',
              details: { alias: 'Required field' }
            })
          );
        })
      );

      await expect(createModel({} as any)).rejects.toThrow();
    });

    it('should handle duplicate alias errors', async () => {
      server.use(
        rest.post(`${API_BASE_URL}/api/models`, (req, res, ctx) => {
          return res(
            ctx.status(409),
            ctx.json({ error: 'Model alias already exists' })
          );
        })
      );

      const model = {
        alias: 'existing-model',
        backend_model: 'test',
        api_base: 'http://test:3000/v1'
      };

      await expect(createModel(model as any)).rejects.toThrow();
    });
  });

  describe('updateModel', () => {
    it('should update an existing model', async () => {
      const updatedModel = {
        alias: 'test-model',
        backend_model: 'tensorzero::model_name::new-model',
        api_base: 'http://test:3000/v1',
        api_key: 'none',
        enabled: false,
        description: 'Updated description'
      };

      server.use(
        rest.put(`${API_BASE_URL}/api/models/test-model`, async (req, res, ctx) => {
          const body = await req.json();
          expect(body).toEqual(updatedModel);
          return res(ctx.json(updatedModel));
        })
      );

      const result = await updateModel('test-model', updatedModel);

      expect(result).toEqual(updatedModel);
    });

    it('should handle 404 for non-existent model', async () => {
      server.use(
        rest.put(`${API_BASE_URL}/api/models/nonexistent`, (req, res, ctx) => {
          return res(ctx.status(404), ctx.json({ error: 'Model not found' }));
        })
      );

      await expect(updateModel('nonexistent', {} as any)).rejects.toThrow();
    });
  });

  describe('deleteModel', () => {
    it('should delete a model', async () => {
      server.use(
        rest.delete(`${API_BASE_URL}/api/models/test-model`, (req, res, ctx) => {
          return res(ctx.status(204));
        })
      );

      await expect(deleteModel('test-model')).resolves.toBeUndefined();
    });

    it('should handle 404 for non-existent model', async () => {
      server.use(
        rest.delete(`${API_BASE_URL}/api/models/nonexistent`, (req, res, ctx) => {
          return res(ctx.status(404), ctx.json({ error: 'Model not found' }));
        })
      );

      await expect(deleteModel('nonexistent')).rejects.toThrow();
    });
  });

  describe('testModel', () => {
    it('should test model connectivity successfully', async () => {
      const testResult = {
        status: 'success',
        latency_ms: 234,
        message: 'Model is healthy'
      };

      server.use(
        rest.post(`${API_BASE_URL}/api/models/gpt-4o/test`, (req, res, ctx) => {
          return res(ctx.json(testResult));
        })
      );

      const result = await testModel('gpt-4o');

      expect(result).toEqual(testResult);
      expect(result.status).toBe('success');
      expect(result.latency_ms).toBe(234);
    });

    it('should return error for failed connectivity test', async () => {
      const testResult = {
        status: 'error',
        error: 'Connection timeout',
        message: 'Failed to connect to backend'
      };

      server.use(
        rest.post(`${API_BASE_URL}/api/models/invalid-model/test`, (req, res, ctx) => {
          return res(ctx.json(testResult));
        })
      );

      const result = await testModel('invalid-model');

      expect(result.status).toBe('error');
      expect(result.error).toBe('Connection timeout');
    });
  });
});

describe('Logs API', () => {
  describe('getLogs', () => {
    it('should fetch logs with default params', async () => {
      const mockLogsResponse = {
        total: 100,
        page: 1,
        page_size: 50,
        items: [
          {
            id: 'req_1',
            timestamp: '2024-03-09T10:30:45Z',
            model: 'gpt-4o',
            protocol: 'openai',
            status: 'success',
            latency_ms: 1234,
            input_tokens: 45,
            output_tokens: 128
          }
        ]
      };

      server.use(
        rest.get(`${API_BASE_URL}/api/logs`, (req, res, ctx) => {
          return res(ctx.json(mockLogsResponse));
        })
      );

      const logs = await getLogs();

      expect(logs.items).toHaveLength(1);
      expect(logs.total).toBe(100);
      expect(logs.page).toBe(1);
    });

    it('should fetch logs with filters', async () => {
      server.use(
        rest.get(`${API_BASE_URL}/api/logs`, (req, res, ctx) => {
          const model = req.url.searchParams.get('model');
          const protocol = req.url.searchParams.get('protocol');

          expect(model).toBe('gpt-4o');
          expect(protocol).toBe('openai');

          return res(ctx.json({ total: 0, page: 1, page_size: 50, items: [] }));
        })
      );

      await getLogs({ model: 'gpt-4o', protocol: 'openai' });
    });

    it('should fetch logs with pagination', async () => {
      server.use(
        rest.get(`${API_BASE_URL}/api/logs`, (req, res, ctx) => {
          const page = req.url.searchParams.get('page');
          const pageSize = req.url.searchParams.get('page_size');

          expect(page).toBe('2');
          expect(pageSize).toBe('20');

          return res(ctx.json({ total: 100, page: 2, page_size: 20, items: [] }));
        })
      );

      await getLogs({ page: 2, page_size: 20 });
    });
  });

  describe('getLogsStats', () => {
    it('should fetch log statistics', async () => {
      const mockStats = {
        total_requests: 15234,
        total_tokens: 2345678,
        average_latency_ms: 856,
        success_rate: 0.982,
        error_rate: 0.018
      };

      server.use(
        rest.get(`${API_BASE_URL}/api/logs/stats`, (req, res, ctx) => {
          return res(ctx.json(mockStats));
        })
      );

      const stats = await getLogsStats();

      expect(stats).toEqual(mockStats);
      expect(stats.total_requests).toBe(15234);
      expect(stats.success_rate).toBeCloseTo(0.982);
    });
  });
});

describe('System API', () => {
  describe('getSystemStatus', () => {
    it('should fetch system status', async () => {
      const mockStatus = {
        status: 'healthy',
        running: true,
        uptime_seconds: 9045,
        total_models: 8
      };

      server.use(
        rest.get(`${API_BASE_URL}/api/system/status`, (req, res, ctx) => {
          return res(ctx.json(mockStatus));
        })
      );

      const status = await getSystemStatus();

      expect(status).toEqual(mockStatus);
      expect(status.status).toBe('healthy');
      expect(status.running).toBe(true);
    });
  });

  describe('reloadSystem', () => {
    it('should reload system configuration', async () => {
      const mockResponse = {
        status: 'success',
        message: 'Configuration reloaded successfully'
      };

      server.use(
        rest.post(`${API_BASE_URL}/api/system/reload`, (req, res, ctx) => {
          return res(ctx.json(mockResponse));
        })
      );

      const result = await reloadSystem();

      expect(result).toEqual(mockResponse);
      expect(result.status).toBe('success');
    });

    it('should handle reload failures', async () => {
      server.use(
        rest.post(`${API_BASE_URL}/api/system/reload`, (req, res, ctx) => {
          return res(
            ctx.status(500),
            ctx.json({ error: 'Failed to reload configuration' })
          );
        })
      );

      await expect(reloadSystem()).rejects.toThrow();
    });
  });

  describe('restartSystem', () => {
    it('should restart system with confirmation', async () => {
      const mockResponse = {
        status: 'success',
        message: 'Service restart initiated'
      };

      server.use(
        rest.post(`${API_BASE_URL}/api/system/restart`, async (req, res, ctx) => {
          const body = await req.json();
          expect(body.confirm).toBe(true);
          return res(ctx.json(mockResponse));
        })
      );

      const result = await restartSystem(true);

      expect(result).toEqual(mockResponse);
    });

    it('should reject restart without confirmation', async () => {
      server.use(
        rest.post(`${API_BASE_URL}/api/system/restart`, (req, res, ctx) => {
          return res(
            ctx.status(400),
            ctx.json({ error: 'Confirmation required' })
          );
        })
      );

      await expect(restartSystem(false)).rejects.toThrow();
    });
  });

  describe('getEndpoints', () => {
    it('should fetch endpoint information', async () => {
      const mockEndpoints = {
        openai: {
          base_url: 'http://localhost:4000/v1',
          available_models: ['gpt-4o', 'gpt-4o-mini']
        },
        anthropic: {
          base_url: 'http://localhost:4000/anthropic',
          available_models: ['claude-3-5-sonnet-20241022']
        },
        gemini: {
          base_url: 'http://localhost:4000/gemini/v1beta',
          available_models: ['gemini-1.5-pro']
        }
      };

      server.use(
        rest.get(`${API_BASE_URL}/api/endpoints`, (req, res, ctx) => {
          return res(ctx.json(mockEndpoints));
        })
      );

      const endpoints = await getEndpoints();

      expect(endpoints).toEqual(mockEndpoints);
      expect(endpoints.openai.base_url).toBe('http://localhost:4000/v1');
      expect(endpoints.anthropic.available_models).toContain('claude-3-5-sonnet-20241022');
    });
  });
});
