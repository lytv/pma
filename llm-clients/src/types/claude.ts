/**
 * Claude API Client Types
 * Defines the interfaces and types for Claude API interactions
 */

/**
 * Claude message role types
 */
export type ClaudeRole = 'user' | 'assistant' | 'system';

/**
 * Claude message interface
 */
export interface ClaudeMessage {
  role: ClaudeRole;
  content: string;
}

/**
 * Claude API request configuration
 */
export interface ClaudeRequestConfig {
  model: string;
  maxTokens?: number;
  temperature?: number;
  topP?: number;
  system?: string;
  messages: ClaudeMessage[];
  stream?: boolean;
}

/**
 * Claude API response interface
 */
export interface ClaudeResponse {
  id: string;
  type: string;
  role: string;
  content: Array<{
    type: string;
    text: string;
  }>;
  model: string;
  stop_reason: string | null;
  usage: {
    input_tokens: number;
    output_tokens: number;
  };
}

/**
 * Claude streaming chunk interface
 */
export interface ClaudeStreamChunk {
  type: string;
  delta?: {
    type: string;
    text: string;
  };
  usage?: {
    input_tokens: number;
    output_tokens: number;
  };
}

/**
 * Claude API client configuration
 */
export interface ClaudeClientConfig {
  apiKey: string;
  baseUrl?: string;
  version?: string;
  maxRetries?: number;
  retryDelay?: number;
  timeout?: number;
}

/**
 * Claude API error interface
 */
export interface ClaudeApiError {
  type: string;
  message: string;
  code?: string;
}

/**
 * Streaming callback function type
 */
export type StreamingCallback = (chunk: ClaudeStreamChunk) => void;

/**
 * Retry configuration
 */
export interface RetryConfig {
  maxRetries: number;
  baseDelay: number;
  maxDelay: number;
  backoffMultiplier: number;
}
