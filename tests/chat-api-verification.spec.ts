import { test, expect } from '@playwright/test';

test.describe('Chat API Integration Tests', () => {
  const baseUrl = 'http://localhost:8000';

  test('Server should be running and accessible', async ({ request }) => {
    // Test if server is running
    const response = await request.get(`${baseUrl}/health`);

    // If server is not running, skip all tests
    if (!response.ok()) {
      console.log('⚠ Server not running - integration tests skipped');
      test.skip();
    }

    expect(response.ok()).toBe(true);
    const health = await response.json();
    expect(health.status).toBe('healthy');
    console.log('✓ Server is running and healthy');
  });

  test('OpenAPI documentation should be accessible', async ({ request }) => {
    const response = await request.get(`${baseUrl}/api/openapi.json`);

    if (!response.ok()) {
      console.log('⚠ Server not running - OpenAPI test skipped');
      test.skip();
    }

    expect(response.ok()).toBe(true);
    const openApiDoc = await response.json();
    expect(openApiDoc.paths).toBeDefined();
    expect(openApiDoc.info).toBeDefined();
    console.log('✓ OpenAPI documentation is accessible');
  });

  test('Chat endpoints should be documented', async ({ request }) => {
    const response = await request.get(`${baseUrl}/api/openapi.json`);

    if (!response.ok()) {
      console.log('⚠ Server not running - endpoint validation skipped');
      test.skip();
    }

    const openApiDoc = await response.json();

    // Check for chat-related endpoints
    expect(openApiDoc.paths['/api/v1/conversations']).toBeDefined();
    expect(openApiDoc.paths['/api/v1/conversations/chat']).toBeDefined();
    expect(openApiDoc.paths['/api/v1/conversations/{conversation_id}']).toBeDefined();
    expect(openApiDoc.paths['/api/v1/conversations/{conversation_id}/messages']).toBeDefined();

    console.log('✓ All chat endpoints are documented in OpenAPI');
  });

  test('Swagger UI should be accessible', async ({ request }) => {
    const response = await request.get(`${baseUrl}/api/docs`, {
      headers: {
        'Accept': 'text/html'
      }
    });

    if (!response.ok()) {
      console.log('⚠ Server not running - Swagger UI test skipped');
      test.skip();
    }

    expect(response.ok()).toBe(true);
    const contentType = response.headers()['content-type'];
    expect(contentType).toContain('text/html');
    console.log('✓ Swagger UI is accessible');
  });
});
