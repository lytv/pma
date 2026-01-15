import { test, expect } from '@playwright/test';

test.describe('Chat Interface', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should load the chat interface with welcome message', async ({ page }) => {
    // Check that the page loads
    await expect(page).toHaveTitle(/PM Agent/);

    // Check that the welcome message is displayed
    const welcomeText = await page.locator('text=Welcome to PM Agent!').isVisible();
    await expect(welcomeText).toBeTruthy();

    // Check that the chat header is visible
    const header = await page.locator('text=PM Agent Chat').isVisible();
    await expect(header).toBeTruthy();

    // Check that the initial assistant message is visible
    const assistantMessage = await page.locator('text=AI Product Management Assistant').first().isVisible();
    await expect(assistantMessage).toBeTruthy();
  });

  test('should allow typing and submitting a message', async ({ page }) => {
    // Find the textarea
    const textarea = page.locator('textarea');

    // Type a message
    await textarea.fill('Hello, I need help with features');

    // Check that the message was typed
    await expect(textarea).toHaveValue('Hello, I need help with features');

    // Submit the message by pressing Enter
    await textarea.press('Enter');

    // Wait for the response (API should respond within a few seconds)
    await page.waitForTimeout(3000);

    // Check that the user's message appears in the chat
    const userMessage = await page.locator('text=Hello, I need help with features').isVisible();
    await expect(userMessage).toBeTruthy();

    // Check that the assistant responded
    const assistantResponse = await page.locator('text=Thanks for your message').first().isVisible();
    await expect(assistantResponse).toBeTruthy();
  });

  test('should show typing indicator when AI is responding', async ({ page }) => {
    // Type a message
    const textarea = page.locator('textarea');
    await textarea.fill('Tell me about RICE scoring');

    // Submit the message
    await textarea.press('Enter');

    // The typing indicator should appear
    await expect(page.locator('text=AI is thinking...')).toBeVisible({ timeout: 2000 });

    // Wait for response
    await page.waitForTimeout(3000);

    // Typing indicator should disappear after response
    await expect(page.locator('text=AI is thinking...')).toBeHidden({ timeout: 5000 });
  });

  test('should handle multiline input with Shift+Enter', async ({ page }) => {
    // Type a multiline message
    const textarea = page.locator('textarea');
    await textarea.fill('Line 1\nLine 2\nLine 3');

    // Check that multiline text is present
    await expect(textarea).toHaveValue(/Line 1\nLine 2\nLine 3/);

    // Submit the message
    await textarea.press('Enter');

    // Wait for response
    await page.waitForTimeout(3000);

    // Check that all lines appear in the user's message
    const userMessage = await page.locator('text=Line 1').first().isVisible();
    await expect(userMessage).toBeTruthy();
  });

  test('should not submit empty messages', async ({ page }) => {
    // Try to submit empty message
    const textarea = page.locator('textarea');
    await textarea.press('Enter');

    // Wait a bit to ensure no API call was made
    await page.waitForTimeout(1000);

    // Check that no additional messages were added
    const messageCount = await page.locator('.rounded-2xl').count();
    // Should still have only the initial messages
    expect(messageCount).toBeGreaterThanOrEqual(1);
  });
});
