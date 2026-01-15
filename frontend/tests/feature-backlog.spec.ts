import { test, expect } from '@playwright/test';

test.describe('Feature Backlog UI', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the feature backlog page
    await page.goto('http://localhost:3000');
    // Wait for the page to load
    await page.waitForLoadState('networkidle');
  });

  test('should display feature backlog header', async ({ page }) => {
    // Check that the header is visible
    await expect(page.locator('h1')).toContainText('Feature Backlog');
  });

  test('should display list of features', async ({ page }) => {
    // Check that features are displayed
    await expect(page.locator('text=Feature Backlog Management UI')).toBeVisible();
    await expect(page.locator('text=Chat Interface Frontend')).toBeVisible();
    await expect(page.locator('text=User Authentication & Authorization')).toBeVisible();
  });

  test('should allow filtering by search term', async ({ page }) => {
    // Search for a specific feature
    await page.fill('input[placeholder="Search features..."]', 'Chat');

    // Verify that only matching features are shown
    await expect(page.locator('text=Chat Interface Frontend')).toBeVisible();
    await expect(page.locator('text=Feature Backlog Management UI')).not.toBeVisible();

    // Clear the search
    await page.fill('input[placeholder="Search features..."]', '');
  });

  test('should allow filtering by category', async ({ page }) => {
    // Click on the filter button to expand filters
    await page.click('button:has-text("Filters")');

    // Select a category filter
    await page.selectOption('select:has-text("Category")', 'UI');

    // Verify that only UI features are shown
    await expect(page.locator('text=Chat Interface Frontend')).toBeVisible();
    await expect(page.locator('text=Feature Backlog Management UI')).toBeVisible();
    await expect(page.locator('text=RICE Prioritization Framework')).not.toBeVisible();

    // Clear filters
    await page.click('button:has-text("Clear Filters")');
  });

  test('should allow sorting by RICE score', async ({ page }) => {
    // Click on RICE Score header to sort
    await page.click('button:has-text("RICE Score")');

    // Verify that sorting indicator appears
    await expect(page.locator('svg.lucide-trending-up')).toBeVisible();
  });

  test('should allow selecting multiple features', async ({ page }) => {
    // Select the first feature checkbox
    await page.click('input[type="checkbox"]:first-of-type');

    // Verify that selection is active
    await expect(page.locator('text=1 selected').first()).toBeVisible();

    // Select another feature
    await page.locator('input[type="checkbox"]').nth(1).click();

    // Verify that 2 features are selected
    await expect(page.locator('text=2 selected')).toBeVisible();
  });

  test('should show bulk actions when features are selected', async ({ page }) => {
    // Select a feature
    await page.click('input[type="checkbox"]:first-of-type');

    // Verify that bulk action buttons appear
    await expect(page.locator('button:has-text("Move to In Progress")')).toBeVisible();
    await expect(page.locator('button:has-text("Mark Complete")')).toBeVisible();
    await expect(page.locator('button:has-text("Delete")')).toBeVisible();
  });

  test('should display RICE score visualization', async ({ page }) => {
    // Verify that RICE scores are displayed with progress bars
    await expect(page.locator('.bg-gradient-to-r').first()).toBeVisible();

    // Verify that score values are visible
    await expect(page.locator('text=127').first()).toBeVisible();
  });

  test('should display status badges', async ({ page }) => {
    // Verify that status badges are visible
    await expect(page.locator('text=in progress').first()).toBeVisible();
    await expect(page.locator('text=backlog').first()).toBeVisible();
  });

  test('should display complexity badges', async ({ page }) => {
    // Verify that complexity badges are visible
    await expect(page.locator('text=simple').first()).toBeVisible();
    await expect(page.locator('text=moderate').first()).toBeVisible();
    await expect(page.locator('text=complex').first()).toBeVisible();
  });

  test('should allow clearing filters', async ({ page }) => {
    // Expand filters
    await page.click('button:has-text("Filters")');

    // Apply some filters
    await page.selectOption('select:has-text("Category")', 'UI');

    // Clear filters
    await page.click('button:has-text("Clear Filters")');

    // Verify that all categories are shown again
    await expect(page.locator('text=RICE Prioritization Framework')).toBeVisible();
  });
});
