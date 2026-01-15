import { test, expect } from '@playwright/test';

test.describe('PM Agent Monorepo Setup Verification', () => {
  test('Frontend should load successfully', async ({ page }) => {
    // Navigate to the frontend
    await page.goto('http://localhost:3001');

    // Check if the page loads
    await expect(page).toHaveTitle(/PM Agent/);

    // Check for main heading
    const heading = page.getByRole('heading', { name: /PM Agent/i });
    await expect(heading).toBeVisible();
  });

  test('Dashboard should load with Feature Backlog', async ({ page }) => {
    // Navigate to dashboard
    await page.goto('http://localhost:3001/dashboard');

    // Check for Feature Backlog heading
    const heading = page.getByRole('heading', { name: /Feature Backlog/i });
    await expect(heading).toBeVisible();
  });

  test('Feature Backlog should display features', async ({ page }) => {
    await page.goto('http://localhost:3001/dashboard');

    // Wait for features to load
    await page.waitForSelector('text=Feature Backlog Management UI');

    // Check that features are displayed
    const features = page.locator('.bg-white.rounded-b-lg.border.border-gray-200').locator('div').filter({ hasText: /Feature Backlog Management UI|Chat Interface Frontend|User Authentication/i });
    await expect(features.first()).toBeVisible();
  });

  test('Search functionality should work', async ({ page }) => {
    await page.goto('http://localhost:3001/dashboard');

    // Type in search box
    const searchInput = page.getByPlaceholder('Search features...');
    await searchInput.fill('authentication');

    // Check if search filters results
    await expect(page.getByText('User Authentication & Authorization')).toBeVisible();
  });

  test('Filter panel should be toggleable', async ({ page }) => {
    await page.goto('http://localhost:3001/dashboard');

    // Click filter button
    const filterButton = page.getByRole('button', { name: /Filters/i });
    await filterButton.click();

    // Check if filter panel is visible
    const categoryFilter = page.getByLabel('Category');
    await expect(categoryFilter).toBeVisible();
  });

  test('API health endpoint should be accessible', async ({ request }) => {
    // Make request to backend health endpoint
    const response = await request.get('http://localhost:8000/api/v1/health');

    // Check response
    expect(response.ok()).toBeTruthy();
    const body = await response.json();
    expect(body.status).toBe('healthy');
  });

  test('Backend version endpoint should return correct info', async ({ request }) => {
    const response = await request.get('http://localhost:8000/api/v1/version');

    expect(response.ok()).toBeTruthy();
    const body = await response.json();
    expect(body.name).toBe('PM Agent Backend');
    expect(body.framework).toBe('FastAPI');
    expect(body.version).toBe('1.0.0');
  });
});
