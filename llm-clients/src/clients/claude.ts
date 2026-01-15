/**
 * Claude API Client
 * Implements async/await patterns, error handling, retry logic, and response streaming
 */

import axios, { AxiosInstance, AxiosError } from 'axios';
import { Readable } from 'stream';
import {
  ClaudeClientConfig,
  ClaudeRequestConfig,
  ClaudeResponse,
  ClaudeStreamChunk,
  StreamingCallback,
  ClaudeMessage
} from '../types/claude';
import {
  ClaudeApiError,
  handleClaudeApiError,
  isRetryableError,
} from '../utils/errors';
import { withRetry, RetryConfig } from '../utils/retry';

/**
 * Claude API Client Class
 */
export class ClaudeClient {
  private client: AxiosInstance;
  private config: Required<ClaudeClientConfig>;
  private defaultRetryConfig: RetryConfig;

  /**
   * Create a new Claude API client
   */
  constructor(clientConfig: ClaudeClientConfig) {
    this.config = {
      apiKey: clientConfig.apiKey,
      baseUrl: clientConfig.baseUrl || 'https://api.anthropic.com',
      version: clientConfig.version || '2023-06-01',
      maxRetries: clientConfig.maxRetries ?? 3,
      retryDelay: clientConfig.retryDelay ?? 1000,
      timeout: clientConfig.timeout ?? 60000,
    };

    this.defaultRetryConfig = {
      maxRetries: this.config.maxRetries,
      baseDelay: this.config.retryDelay,
      maxDelay: 30000,
      backoffMultiplier: 2,
    };

    // Initialize axios instance
    this.client = axios.create({
      baseURL: this.config.baseUrl,
      timeout: this.config.timeout,
      headers: {
        'x-api-key': this.config.apiKey,
        'anthropic-version': this.config.version,
        'Content-Type': 'application/json',
        'anthropic-dangerous-direct-browser-access': 'true',
      },
    });

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        const statusCode = error.response?.status || 0;
        const errorData = error.response?.data as { error?: { type?: string; message?: string } };
        const claudeError = handleClaudeApiError(statusCode, errorData || {});
        return Promise.reject(claudeError);
      }
    );
  }

  /**
   * Send a non-streaming request to the Claude API
   */
  async complete(request: ClaudeRequestConfig): Promise<ClaudeResponse> {
    const payload = this.buildRequestPayload(request);

    return withRetry(
      async () => {
        const response = await this.client.post('/v1/messages', payload);
        return response.data as ClaudeResponse;
      },
      this.defaultRetryConfig
    );
  }

  /**
   * Send a streaming request to the Claude API
   */
  async *stream(request: ClaudeRequestConfig): AsyncGenerator<ClaudeStreamChunk> {
    const payload = this.buildRequestPayload(request, true);

    try {
      const response = await withRetry(
        async () => {
          return await this.client.post('/v1/messages', payload, {
            responseType: 'stream',
          });
        },
        this.defaultRetryConfig
      );

      const stream = response.data as Readable;
      let buffer = '';

      for await (const chunk of stream) {
        buffer += chunk.toString();

        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);

            if (data === '[DONE]') {
              return;
            }

            try {
              const parsedChunk = JSON.parse(data) as ClaudeStreamChunk;
              yield parsedChunk;
            } catch (error) {
              console.error('Failed to parse streaming chunk:', error);
            }
          }
        }
      }

      // Process any remaining data in buffer
      if (buffer) {
        if (buffer.startsWith('data: ')) {
          const data = buffer.slice(6);
          if (data !== '[DONE]') {
            try {
              const parsedChunk = JSON.parse(data) as ClaudeStreamChunk;
              yield parsedChunk;
            } catch (error) {
              console.error('Failed to parse final chunk:', error);
            }
          }
        }
      }
    } catch (error) {
      if (error instanceof ClaudeApiError) {
        throw error;
      }
      throw new ClaudeApiError(
        `Failed to initiate stream: ${(error as Error).message}`,
        'STREAM_INIT_ERROR',
        0,
        isRetryableError(error)
      );
    }
  }

  /**
   * Send a streaming request with a callback
   */
  async streamWithCallback(
    request: ClaudeRequestConfig,
    callback: StreamingCallback
  ): Promise<void> {
    const payload = this.buildRequestPayload(request, true);

    await withRetry(
      async () => {
        const response = await this.client.post('/v1/messages', payload, {
          responseType: 'stream',
        });

        const stream = response.data as Readable;
        let buffer = '';

        return new Promise<void>((resolve, reject) => {
          stream.on('data', (chunk: Buffer) => {
            buffer += chunk.toString();

            const lines = buffer.split('\n');
            buffer = lines.pop() || '';

            for (const line of lines) {
              if (line.startsWith('data: ')) {
                const data = line.slice(6);

                if (data === '[DONE]') {
                  resolve();
                  return;
                }

                try {
                  const parsedChunk = JSON.parse(data) as ClaudeStreamChunk;
                  callback(parsedChunk);
                } catch (error) {
                  console.error('Failed to parse streaming chunk:', error);
                }
              }
            }
          });

          stream.on('end', () => {
            if (buffer) {
              try {
                const parsedChunk = JSON.parse(buffer) as ClaudeStreamChunk;
                callback(parsedChunk);
              } catch (error) {
                console.error('Failed to parse final chunk:', error);
              }
            }
            resolve();
          });

          stream.on('error', (error: Error) => {
            reject(new ClaudeApiError(
              `Stream error: ${error.message}`,
              'STREAM_ERROR',
              0,
              true
            ));
          });
        });
      },
      this.defaultRetryConfig
    );
  }

  /**
   * Build the request payload for the Claude API
   */
  private buildRequestPayload(
    request: ClaudeRequestConfig,
    stream: boolean = false
  ): object {
    const messages: object[] = request.messages.map((msg: ClaudeMessage) => ({
      role: msg.role,
      content: msg.content,
    }));

    const payload: Record<string, unknown> = {
      model: request.model,
      max_tokens: request.maxTokens || 1024,
      messages,
      stream,
    };

    // Add optional parameters if provided
    if (request.temperature !== undefined) {
      payload.temperature = request.temperature;
    }

    if (request.topP !== undefined) {
      payload.top_p = request.topP;
    }

    if (request.system) {
      payload.system = request.system;
    }

    return payload;
  }

  /**
   * Create a chat completion with messages
   */
  async chat(
    messages: ClaudeMessage[],
    options: {
      model?: string;
      maxTokens?: number;
      temperature?: number;
      system?: string;
    } = {}
  ): Promise<ClaudeResponse> {
    return this.complete({
      model: options.model || 'claude-sonnet-4-20250514',
      maxTokens: options.maxTokens,
      temperature: options.temperature,
      system: options.system,
      messages,
    });
  }

  /**
   * Create a streaming chat completion
   */
  async *chatStream(
    messages: ClaudeMessage[],
    options: {
      model?: string;
      maxTokens?: number;
      temperature?: number;
      system?: string;
    } = {}
  ): AsyncGenerator<ClaudeStreamChunk> {
    const request: ClaudeRequestConfig = {
      model: options.model || 'claude-sonnet-4-20250514',
      maxTokens: options.maxTokens,
      temperature: options.temperature,
      system: options.system,
      messages,
      stream: true,
    };

    yield* this.stream(request);
  }

  /**
   * Validate the API key
   */
  async validateApiKey(): Promise<boolean> {
    try {
      await this.complete({
        model: 'claude-sonnet-4-20250514',
        messages: [{ role: 'user', content: 'test' }],
        maxTokens: 1,
      });
      return true;
    } catch {
      return false;
    }
  }

  /**
   * Get client configuration (without API key)
   */
  getConfig(): Omit<ClaudeClientConfig, 'apiKey'> {
    return {
      baseUrl: this.config.baseUrl,
      version: this.config.version,
      maxRetries: this.config.maxRetries,
      retryDelay: this.config.retryDelay,
      timeout: this.config.timeout,
    };
  }
}

/**
 * Factory function to create a Claude client
 */
export function createClaudeClient(config: ClaudeClientConfig): ClaudeClient {
  return new ClaudeClient(config);
}
