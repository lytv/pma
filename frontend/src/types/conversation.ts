/** Conversation and message types for frontend */

export interface Message {
  id: number;
  conversation_id: number;
  role: 'user' | 'assistant' | 'system';
  content: string;
  token_count?: number;
  metadata?: Record<string, unknown>;
  created_at: string;
}

export interface Conversation {
  id: number;
  user_id: number;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
  messages?: Message[];
  metadata?: Record<string, unknown>;
}

export interface ConversationListItem {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface CreateConversationRequest {
  title?: string;
}

export interface ChatRequest {
  message: string;
  conversation_id?: number;
  context_enabled?: boolean;
  max_context_docs?: number;
}

export interface ChatResponse {
  conversation_id: number;
  message_id: number;
  response: string;
  message: Message;
  context_used?: string[];
}

export interface ConversationContext {
  conversation_id: number;
  formatted_context: string;
  memory_variables: Record<string, unknown>;
  message_count: number;
}
