/**
 * Example usage of Claude API Client
 */

import { ClaudeClient, createClaudeClient } from './clients/claude';
import { ClaudeMessage } from './types/claude';

async function main() {
  // Create client with API key from environment
  const client = createClaudeClient({
    apiKey: process.env.ANTHROPIC_API_KEY || 'your-api-key-here',
    maxRetries: 3,
    retryDelay: 1000,
    timeout: 60000,
  });

  // Simple chat completion
  const messages: ClaudeMessage[] = [
    { role: 'user', content: 'Hello, Claude! How are you?' }
  ];

  try {
    console.log('Sending non-streaming request...');
    const response = await client.chat(messages, {
      model: 'claude-sonnet-4-20250514',
      maxTokens: 100,
      temperature: 0.7,
    });

    console.log('Response:', response.content[0].text);
    console.log('Usage:', response.usage);
  } catch (error) {
    console.error('Error:', error);
  }

  // Streaming example
  console.log('\nSending streaming request...');
  try {
    const stream = client.chatStream(messages, {
      model: 'claude-sonnet-4-20250514',
      maxTokens: 100,
    });

    for await (const chunk of stream) {
      if (chunk.delta?.text) {
        process.stdout.write(chunk.delta.text);
      }
    }
    console.log('\n');
  } catch (error) {
    console.error('Stream error:', error);
  }
}

// Run if executed directly
if (require.main === module) {
  main().catch(console.error);
}

export { main };
