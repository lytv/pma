/**
 * Claude API Client - Main Entry Point
 * Exports all components of the Claude API client
 */

// Types
export * from './types/claude';

// Error classes
export {
  ClaudeApiError,
  ClaudeAuthenticationError,
  ClaudeRateLimitError,
  ClaudeValidationError,
  ClaudeTimeoutError,
  ClaudeNetworkError,
  ClaudeStreamError,
  handleClaudeApiError,
  isRetryableError,
} from './utils/errors';

// Retry utilities
export {
  withRetry,
  withRetryIf,
  DEFAULT_RETRY_CONFIG,
  type RetryConfig,
} from './utils/retry';

// Client
export { ClaudeClient, createClaudeClient } from './clients/claude';
