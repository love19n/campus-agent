export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  role: ChatRole;
  content: string;
  route?: string;
  citations?: Citation[];
}

export interface Citation {
  id: string;
  title: string;
  category: string;
  content: string;
  source: string;
}

export interface ChatResponse {
  answer: string;
  route: string;
  citations: Citation[];
  trace: unknown[];
  tool_result?: unknown;
}

export async function sendChat(message: string, history: ChatMessage[]): Promise<ChatResponse> {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      history: history.map((item) => ({ role: item.role, content: item.content })),
    }),
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return (await response.json()) as ChatResponse;
}
