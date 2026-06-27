/**
 * SentinelAI — Chat Page
 *
 * AI-powered chat assistant for security Q&A.
 */

"use client";

import { useState, useEffect, useRef } from "react";
import api from "@/lib/api";

export default function ChatPage() {
  const [chats, setChats] = useState<any[]>([]);
  const [activeChat, setActiveChat] = useState<any>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [loading, setLoading] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadChats();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const loadChats = async () => {
    try {
      const data = await api.getChats();
      setChats(data.chats || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const createChat = async () => {
    try {
      const chat = await api.createChat();
      setChats([chat, ...chats]);
      setActiveChat(chat);
      setMessages([]);
    } catch (err) {
      console.error(err);
    }
  };

  const selectChat = async (chat: any) => {
    setActiveChat(chat);
    try {
      const data = await api.getChatMessages(chat.id);
      setMessages(data.messages || []);
    } catch (err) {
      console.error(err);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || !activeChat || sending) return;
    const content = input;
    setInput("");
    setSending(true);

    // Optimistic user message
    setMessages((prev) => [...prev, { id: Date.now(), role: "user", content, created_at: new Date().toISOString() }]);

    try {
      const response = await api.sendMessage(activeChat.id, content);
      setMessages((prev) => [...prev, response]);
    } catch (err: any) {
      setMessages((prev) => [...prev, { id: Date.now() + 1, role: "assistant", content: `Error: ${err.message}`, created_at: new Date().toISOString() }]);
    } finally {
      setSending(false);
    }
  };

  const suggestedPrompts = [
    "Explain the detected attacks in simple terms",
    "Why was this classified as Critical?",
    "How can I prevent this type of attack?",
    "Generate an incident notification email",
    "Create a SOC report summary",
  ];

  return (
    <div style={{ height: "calc(100vh - 48px)", display: "flex", flexDirection: "column" }}>
      <div style={{ marginBottom: "20px" }}>
        <h1 style={{ fontSize: "28px", fontWeight: 800, marginBottom: "4px" }}>Chat Assistant</h1>
        <p style={{ color: "var(--text-muted)", fontSize: "14px" }}>Ask questions about threats, get recommendations, or generate reports</p>
      </div>

      <div style={{ flex: 1, display: "grid", gridTemplateColumns: "280px 1fr", gap: "16px", minHeight: 0 }}>
        {/* Chat List */}
        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          <button className="btn-primary" onClick={createChat} style={{ width: "100%" }} id="new-chat-button">
            + New Chat
          </button>
          <div style={{ flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: "4px" }}>
            {chats.map((chat) => (
              <div
                key={chat.id}
                onClick={() => selectChat(chat)}
                className="glass-card"
                style={{
                  padding: "12px 16px",
                  cursor: "pointer",
                  borderLeft: activeChat?.id === chat.id ? "2px solid var(--accent-cyan)" : "2px solid transparent",
                  fontSize: "13px",
                }}
              >
                <p style={{ fontWeight: 500, color: "var(--text-primary)", margin: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  {chat.title}
                </p>
                <p style={{ fontSize: "11px", color: "var(--text-muted)", margin: "4px 0 0" }}>
                  {new Date(chat.created_at).toLocaleDateString()}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Chat Area */}
        <div className="glass-card" style={{ display: "flex", flexDirection: "column", overflow: "hidden" }}>
          {activeChat ? (
            <>
              {/* Messages */}
              <div style={{ flex: 1, overflowY: "auto", padding: "20px", display: "flex", flexDirection: "column", gap: "12px" }}>
                {messages.length === 0 && (
                  <div style={{ textAlign: "center", padding: "40px 0" }}>
                    <p style={{ fontSize: "40px", marginBottom: "12px" }}>💬</p>
                    <p style={{ fontWeight: 600, marginBottom: "16px" }}>Start a conversation</p>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", justifyContent: "center" }}>
                      {suggestedPrompts.map((prompt) => (
                        <button
                          key={prompt}
                          className="btn-secondary"
                          onClick={() => { setInput(prompt); }}
                          style={{ fontSize: "12px", padding: "6px 12px" }}
                        >
                          {prompt}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
                {messages.map((msg) => (
                  <div key={msg.id} className={`chat-bubble ${msg.role}`}>
                    <div style={{ whiteSpace: "pre-wrap" }}>{msg.content}</div>
                  </div>
                ))}
                {sending && (
                  <div className="chat-bubble assistant" style={{ display: "flex", gap: "8px", alignItems: "center" }}>
                    <div className="spinner" />
                    <span style={{ color: "var(--text-muted)" }}>Thinking...</span>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>

              {/* Input */}
              <div style={{ padding: "16px 20px", borderTop: "1px solid var(--border-subtle)", display: "flex", gap: "12px" }}>
                <input
                  type="text"
                  className="input-field"
                  placeholder="Ask about threats, prevention, or generate reports..."
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && sendMessage()}
                  disabled={sending}
                  id="chat-input"
                />
                <button className="btn-primary" onClick={sendMessage} disabled={sending || !input.trim()} style={{ flexShrink: 0 }} id="chat-send">
                  Send
                </button>
              </div>
            </>
          ) : (
            <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%", color: "var(--text-muted)" }}>
              <div style={{ textAlign: "center" }}>
                <p style={{ fontSize: "48px", marginBottom: "12px" }}>🤖</p>
                <p style={{ fontSize: "16px", fontWeight: 600 }}>Select or create a chat</p>
                <p style={{ fontSize: "13px" }}>Your AI security assistant is ready</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
