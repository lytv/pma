import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { message, history } = body;

    if (!message || typeof message !== 'string') {
      return NextResponse.json(
        { error: 'Message is required and must be a string' },
        { status: 400 }
      );
    }

    // Simulate AI response - in production, this would call an LLM API
    const response = await generateAIResponse(message, history);

    return NextResponse.json({ response });
  } catch (error) {
    console.error('Chat API error:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}

async function generateAIResponse(message: string, history: any[]): Promise<string> {
  // Simulate network delay
  await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 1000));

  const lowerMessage = message.toLowerCase();

  // Simple rule-based responses for demo purposes
  if (lowerMessage.includes('hello') || lowerMessage.includes('hi')) {
    return "Hello! I'm your AI Product Management Assistant. I can help you with:\• Feature prioritization (RICE, Mon\nSCoW, Kano analysis)\n• User story generation\n• Product roadmap planning\n• Competitive research\n• PRD creation\n\nWhat would you like help with?";
  }

  if (lowerMessage.includes('feature') && lowerMessage.includes('priorit')) {
    return "Great question! Here are some popular prioritization frameworks:\n\n**RICE Scoring:**\n- Reach, Impact, Confidence, Effort\n- Score = (Reach × Impact × Confidence) / Effort\n\n**MoSCoW Method:**\n- Must have, Should have, Could have, Won't have\n\n**Kano Model:**\n- Basic, Performance, Delighters\n\nWould you like me to help you apply any of these frameworks to your features?";
  }

  if (lowerMessage.includes('user story')) {
    return "Here's a template for writing user stories:\n\n**Format:** As a [type of user], I want [goal] so that [benefit].\n\n**Example:**\n*As a project manager, I want to view team workload so that I can allocate resources effectively.*\n\n**Key elements:**\n- Who: The user role\n- What: The goal or feature\n- Why: The benefit or value\n\nWould you like me to help you create user stories for a specific feature?";
  }

  if (lowerMessage.includes('roadmap')) {
    return "I'd be happy to help with roadmap planning! A good product roadmap includes:\n\n1. **Vision & Strategy** - Where you're heading\n2. **Themes** - Strategic areas of focus\n3. **Initiatives** - Large bodies of work\n4. **Features** - Specific deliverables\n5. **Timeline** - When items will be delivered\n\nDo you have a product vision or strategy defined? I can help you break it down into a structured roadmap.";
  }

  if (lowerMessage.includes('prd') || lowerMessage.includes('product requirement')) {
    return "A Product Requirements Document (PRD) typically includes:\n\n1. **Executive Summary** - High-level overview\n2. **Problem Statement** - The issue you're solving\n3. **Goals & Success Metrics** - What success looks like\n4. **User Personas** - Who you're building for\n5. **Functional Requirements** - What the product must do\n6. **Non-Functional Requirements** - Performance, security, etc.\n7. **User Flow** - How users interact with the product\n8. **Milestones** - Key deliverables and timeline\n\nWould you like help drafting a PRD for a specific feature?";
  }

  if (lowerMessage.includes('thank')) {
    return "You're welcome! Feel free to ask me any other questions about product management. I'm here to help!";
  }

  // Default response
  return `Thanks for your message: "${message}"\n\nAs your AI Product Management Assistant, I can help you with:\n\n• Feature prioritization (RICE, MoSCoW, Kano)\n• User story creation\n• Roadmap planning\n• PRD generation\n• Competitive analysis\n\nCould you provide more details about what you'd like help with?`;
}
