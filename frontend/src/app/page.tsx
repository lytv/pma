'use client';

import { ChatProvider, ChatWindow, ChatInput } from '@/components';

export default function Home() {
  return (
    <ChatProvider>
      <div className="h-screen flex flex-col bg-white">
        <ChatWindow />
        <ChatInput />
      </div>
    </ChatProvider>
  );
}
