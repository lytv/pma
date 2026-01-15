/**
 * Claude API Error Classes
 * Custom error classes for Claude API client
 */

export class ClaudeApiError extends Error {
  public readonly code: string;
  public readonly statusCode: number;
  public readonly isRetryable: boolean;
  public readonly timestamp: Date;

  constructor(
    message: string,
    code: string = 'UNKNOWN_ERROR',
    statusCode: number = 500,
    isRetryable: boolean = false
  ) {
    super(message);
    this.name = 'ClaudeApiError';
    this.code = code;
    this.statusCode = statusCode;
    this.isRetryable = isRetryable;
    this.timestamp = new Date();

    // Ensure proper stack trace
    if (Error.captureStackTrace) {
      Error.captureStackTrace(this, ClaudeApiError);
    }
  }
}

export class ClaudeAuthenticationError extends ClaudeApiError {
  constructor(message: string = 'Invalid API key or authentication failed') {
    super(message, 'AUTHENTICATION_ERROR', 401, false);
    this.name = 'ClaudeAuthenticationError';
  }
}

export class ClaudeRateLimitError extends ClaudeApiError {
  public readonly retryAfter?: number;

  constructor(message: string = 'Rate limit exceeded', retryAfter?: number) {
    super(message, 'RATE_LIMIT_ERROR', 429, true);
    this.name = 'ClaudeRateLimitError';
    this.retryAfter = retryAfter;
  }
}

export class ClaudeValidationError extends ClaudeApiError {
  constructor(message: string = 'Invalid request parameters') {
    super(message, 'VALIDATION_ERROR', 400, false);
    this.name = 'ClaudeValidationError';
  }
}

export class ClaudeTimeoutError extends ClaudeApiError {
  constructor(message: string = 'Request timed out') {
    super(message, 'TIMEOUT_ERROR', 408, true);
    this.name = 'ClaudeTimeoutError';
  }
}

export class ClaudeNetworkError extends ClaudeApiError {
  constructor(message: string = 'Network error occurred') {
    super(message, 'NETWORK_ERROR', 0, true);
    this.name = 'ClaudeNetworkError';
  }
}

export class ClaudeStreamError extends Error {
  public readonly chunk: unknown;

  constructor(message: string, chunk: unknown) {
    super(message);
    this.name = 'ClaudeStreamError';
    this.chunk = chunk;
  }
}

/**
 * Error handler function
 * Maps HTTP status codes and error types to appropriate error classes
 */
export function handleClaudeApiError(
  statusCode: number,
  errorData: { error?: { type?: string; message?: string } }
): ClaudeApiError {
  const errorType = errorData?.error?.type || 'unknown';
  const errorMessage = errorData?.error?.message || 'An unexpected error occurred';

  switch (statusCode) {
    case 400:
      return new ClaudeValidationError(errorMessage);

    case 401:
      return new ClaudeAuthenticationError(errorMessage);

    case 429:
      return new ClaudeRateLimitError(errorMessage);

    case 408:
      return new ClaudeTimeoutError(errorMessage);

    default:
      const isRetryable = statusCode >= 500 || statusCode === 0;
      return new ClaudeApiError(errorMessage, errorType, statusCode, isRetryable);
  }
}

/**
 * Check if error is retryable
 */
export function isRetryableError(error: unknown): boolean {
  if (error instanceof ClaudeApiError) {
    return error.isRetryable;
  }
  return false;
}
