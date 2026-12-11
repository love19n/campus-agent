import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { sendChat } from "../api";
import type { ChatMessage } from "../api";
import DigitalHuman from "./DigitalHuman";

const SUGGESTIONS = [
  "计算机专业的录取分数线是多少？",
  "这学期什么时候选课？",
  "图书馆的开放时间是多少？",
  "宿舍报修怎么处理？",
];

const WELCOME: ChatMessage = {
  role: "assistant",
  content: "你好，我是校园小助手。可以问我招生政策、选课考试、宿舍后勤，也可以查课表、校历和场馆开放时间。",
};

export default function ChatWindow() {
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, loading]);

  async function submit(text: string) {
    const trimmed = text.trim();
    if (!trimmed || loading) return;
    setError("");
    const userMessage: ChatMessage = { role: "user", content: trimmed };
    const nextMessages = [...messages, userMessage];
    setMessages(nextMessages);
    setInput("");
    setLoading(true);
    try {
      const response = await sendChat(trimmed, messages);
      setMessages([
        ...nextMessages,
        {
          role: "assistant",
          content: response.answer,
          route: response.route,
          citations: response.citations,
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "请求失败，请确认后端已启动。");
    } finally {
      setLoading(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    void submit(input);
  }

  return (
    <section className="chat-card">
      <DigitalHuman status={loading ? "thinking" : "idle"} />
      <div className="chat-scroll" ref={scrollRef}>
        {messages.map((message, index) => (
          <div key={index} className={`message message-${message.role}`}>
            <div className="bubble">
              <div className="bubble-content">{message.content}</div>
              {message.route && <div className="route-tag">路由：{message.route}</div>}
              {message.citations && message.citations.length > 0 && (
                <div className="citations">
                  {message.citations.map((citation) => (
                    <div key={citation.id} className="citation">
                      <strong>{citation.title}</strong>
                      <span>{citation.source}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message message-assistant">
            <div className="bubble typing">
              <span />
              <span />
              <span />
            </div>
          </div>
        )}
      </div>
      {messages.length <= 1 && (
        <div className="suggestions">
          {SUGGESTIONS.map((suggestion) => (
            <button key={suggestion} onClick={() => void submit(suggestion)}>
              {suggestion}
            </button>
          ))}
        </div>
      )}
      {error && <div className="error">{error}</div>}
      <form className="composer" onSubmit={onSubmit}>
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="问问招生、选课、宿舍或图书馆开放时间…"
        />
        <button type="submit" disabled={loading || !input.trim()}>
          发送
        </button>
      </form>
    </section>
  );
}
