import { test, expect } from '@playwright/test';

test.describe('Backend API Tests', () => {
  test('API should return version information', async ({ request }) => {
    const response = await request.get('http://localhost:8000/api/v1/version');

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.name).toBe('PM Agent Backend');
    expect(data.version).toBe('1.0.0');
    expect(data.framework).toBe('FastAPI');
  });

  test('Health endpoint should be healthy', async ({ request }) => {
    const response = await request.get('http://localhost:8000/api/v1/health');

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.status).toBe('healthy');
    expect(data.version).toBeDefined();
  });

  test('Readiness endpoint should be ready', async ({ request }) => {
    const response = await request.get('http://localhost:8000/api/v1/ready');

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.status).toBe('ready');
  });

  test('Root endpoint should return application info', async ({ request }) => {
    const response = await request.get('http://localhost:8000/');

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.name).toBe('PM Agent');
    expect(data.version).toBe('1.0.0');
  });

  test('User story generation endpoint should work', async ({ request }) => {
    const response = await request.post('http://localhost:8000/api/v1/stories/generate', {
      data: {
        feature_description: 'Implement user login functionality',
        context: 'Users need to authenticate to access the system',
        user_persona: 'Registered User'
      }
    });

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.user_story).toBeDefined();
    expect(data.acceptance_criteria).toBeDefined();
    expect(data.priority).toBeDefined();
    expect(data.estimated_effort).toBeDefined();
  });

  test('Feature prioritization endpoint should work', async ({ request }) => {
    const response = await request.post('http://localhost:8000/api/v1/features/prioritize', {
      data: {
        features: [
          { name: 'Feature 1', reach: 100, impact: 8, confidence: 0.9, effort: 5 },
          { name: 'Feature 2', reach: 50, impact: 9, confidence: 0.85, effort: 8 }
        ],
        framework: 'RICE'
      }
    });

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.ranked_features).toBeDefined();
    expect(data.framework_used).toBe('RICE');
    expect(data.total_features).toBe(2);
  });

  test('Story templates endpoint should return templates', async ({ request }) => {
    const response = await request.get('http://localhost:8000/api/v1/stories/templates');

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.templates).toBeDefined();
    expect(data.templates.length).toBeGreaterThan(0);
  });

  test('Feature frameworks endpoint should return frameworks', async ({ request }) => {
    const response = await request.get('http://localhost:8000/api/v1/features/frameworks');

    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.frameworks).toBeDefined();
    expect(data.frameworks.length).toBe(3);
  });
});
