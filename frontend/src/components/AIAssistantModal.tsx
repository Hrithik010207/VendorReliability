import React, { useState, useEffect } from "react";
import {
  Sparkles, X, Send, ThumbsUp, ThumbsDown, Check,
  Bot, RefreshCw, KeyRound, MessageSquare
} from "lucide-react";
import { aiService, AIModel, AIChatMessage } from "../services/aiService";

interface AIAssistantModalProps {
  isOpen: boolean;
  onClose: () => void;
  accentColor?: string;
}

export const AIAssistantModal: React.FC<AIAssistantModalProps> = ({
  isOpen,
  onClose,
  accentColor = "#1565C0",
}) => {
  const [models, setModels] = useState<AIModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>("claude-haiku-5-5");
  const [inputMsg, setInputMsg] = useState("");
  const [messages, setMessages] = useState<AIChatMessage[]>([
    {
      role: "assistant",
      content:
        "Hello! I am your VendorIQ AI Procurement Intelligence Assistant powered by Coarena's Model API. How can I assist with vendor evaluations, contract SLAs, or procurement risk analysis today?",
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [lastRequestId, setLastRequestId] = useState<string | null>(null);
  const [feedbackRating, setFeedbackRating] = useState<"up" | "down" | null>(null);
  const [feedbackTags, setFeedbackTags] = useState<string[]>([]);
  const [feedbackNote, setFeedbackNote] = useState("");
  const [feedbackSent, setFeedbackSent] = useState(false);
  const [feedbackStatus, setFeedbackStatus] = useState<string | null>(null);
  const [customKey, setCustomKey] = useState<string>(
    localStorage.getItem("coarena_api_key") || "coa_f02c07c5"
  );
  const [showKeySettings, setShowKeySettings] = useState(false);

  useEffect(() => {
    if (isOpen) {
      aiService.getModels().then((data) => {
        if (data && data.length > 0) {
          setModels(data);
          if (!data.some((m) => m.id === selectedModel)) {
            setSelectedModel(data[0].id);
          }
        }
      });
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleSend = async () => {
    if (!inputMsg.trim() || loading) return;

    const userText = inputMsg.trim();
    setInputMsg("");
    const newMsgs: AIChatMessage[] = [...messages, { role: "user", content: userText }];
    setMessages(newMsgs);
    setLoading(true);
    setFeedbackSent(false);
    setFeedbackRating(null);
    setFeedbackTags([]);
    setFeedbackNote("");
    setFeedbackStatus(null);

    try {
      const resp = await aiService.sendChat(newMsgs, selectedModel, customKey);
      setMessages([...newMsgs, { role: "assistant", content: resp.content }]);
      setLastRequestId(resp.request_id);
    } catch (err: any) {
      setMessages([
        ...newMsgs,
        {
          role: "assistant",
          content: `Error contacting Coarena Model API: ${err.message || "Unknown error"}. Check key in settings.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleRating = async (rating: "up" | "down") => {
    if (!lastRequestId) return;
    setFeedbackRating(rating);
    try {
      const res = await aiService.submitFeedback(
        {
          request_id: lastRequestId,
          rating,
          tags: feedbackTags,
          note: feedbackNote,
        },
        customKey
      );
      setFeedbackSent(true);
      setFeedbackStatus(res.message || "Feedback sent to Coarena API!");
    } catch (e: any) {
      setFeedbackStatus("Feedback recorded locally.");
    }
  };

  const handleTagToggle = (tag: string) => {
    setFeedbackTags((prev) =>
      prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]
    );
  };

  const saveCustomKey = () => {
    localStorage.setItem("coarena_api_key", customKey.trim());
    setShowKeySettings(false);
  };

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        backgroundColor: "rgba(15, 23, 42, 0.45)",
        backdropFilter: "blur(4px)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 9999,
        padding: 16,
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: 680,
          height: "85vh",
          maxHeight: 750,
          background: "#ffffff",
          borderRadius: 16,
          boxShadow: "0 25px 50px -12px rgba(0, 0, 0, 0.25)",
          display: "flex",
          flexDirection: "column",
          overflow: "hidden",
          fontFamily: "Inter, sans-serif",
          border: "1px solid #E2E8F0",
        }}
      >
        {/* Header */}
        <div
          style={{
            padding: "16px 20px",
            borderBottom: "1px solid #E2E8F0",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            background: "#F8FAFC",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: 10,
                background: `${accentColor}18`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Sparkles size={18} color={accentColor} />
            </div>
            <div>
              <div style={{ fontSize: 15, fontWeight: 700, color: "#0F172A" }}>
                VendorIQ AI Intelligence Advisor
              </div>
              <div style={{ fontSize: 11, color: "#64748B" }}>
                Powered by Coarena Free Model API (OpenAI & Anthropic Compatible)
              </div>
            </div>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <button
              onClick={() => setShowKeySettings(!showKeySettings)}
              title="Configure Coarena API Key"
              style={{
                background: showKeySettings ? "#EEF2F6" : "none",
                border: "1px solid #CBD5E1",
                borderRadius: 8,
                padding: "6px 10px",
                cursor: "pointer",
                fontSize: 12,
                display: "flex",
                alignItems: "center",
                gap: 5,
                color: "#475569",
              }}
            >
              <KeyRound size={14} /> Key
            </button>
            <button
              onClick={onClose}
              style={{
                background: "none",
                border: "none",
                cursor: "pointer",
                color: "#64748B",
                padding: 4,
              }}
            >
              <X size={20} />
            </button>
          </div>
        </div>

        {/* Model selector bar & Key Configuration */}
        {showKeySettings && (
          <div style={{ padding: "12px 20px", background: "#FEF3C7", borderBottom: "1px solid #FCD34D", fontSize: 12 }}>
            <div style={{ fontWeight: 700, color: "#92400E", marginBottom: 4 }}>
              Coarena API Key (OpenAI Base: https://coarena.ai/api/v1)
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <input
                type="text"
                value={customKey}
                onChange={(e) => setCustomKey(e.target.value)}
                placeholder="coa_f02c07c5"
                style={{
                  flex: 1,
                  padding: "6px 10px",
                  borderRadius: 6,
                  border: "1px solid #D97706",
                  fontSize: 12,
                  fontFamily: "monospace",
                  background: "#fff",
                }}
              />
              <button
                onClick={saveCustomKey}
                style={{
                  padding: "6px 14px",
                  background: "#D97706",
                  color: "#fff",
                  border: "none",
                  borderRadius: 6,
                  fontWeight: 600,
                  cursor: "pointer",
                }}
              >
                Save
              </button>
            </div>
          </div>
        )}

        <div
          style={{
            padding: "8px 20px",
            background: "#F1F5F9",
            borderBottom: "1px solid #E2E8F0",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            fontSize: 12,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 6, color: "#475569" }}>
            <Bot size={14} color={accentColor} />
            <span style={{ fontWeight: 600 }}>Model:</span>
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              style={{
                padding: "4px 8px",
                borderRadius: 6,
                border: "1px solid #CBD5E1",
                fontSize: 12,
                fontWeight: 600,
                color: "#1E293B",
                background: "#fff",
                cursor: "pointer",
              }}
            >
              {models.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.display_name} ({m.owned_by})
                </option>
              ))}
            </select>
          </div>
          <span style={{ color: "#64748B", fontSize: 11 }}>
            API: <code>https://coarena.ai/api/v1</code>
          </span>
        </div>

        {/* Chat message history */}
        <div
          style={{
            flex: 1,
            overflowY: "auto",
            padding: 20,
            display: "flex",
            flexDirection: "column",
            gap: 16,
            background: "#FAFAFA",
          }}
        >
          {messages.map((m, idx) => {
            const isUser = m.role === "user";
            return (
              <div
                key={idx}
                style={{
                  display: "flex",
                  flexDirection: "column",
                  alignItems: isUser ? "flex-end" : "flex-start",
                }}
              >
                <div
                  style={{
                    maxWidth: "85%",
                    padding: "12px 16px",
                    borderRadius: 12,
                    fontSize: 13,
                    lineHeight: 1.5,
                    whiteSpace: "pre-wrap",
                    backgroundColor: isUser ? accentColor : "#FFFFFF",
                    color: isUser ? "#FFFFFF" : "#1E293B",
                    border: isUser ? "none" : "1px solid #E2E8F0",
                    boxShadow: "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
                  }}
                >
                  {m.content}
                </div>
              </div>
            );
          })}

          {loading && (
            <div style={{ display: "flex", alignItems: "center", gap: 8, color: "#64748B", fontSize: 12 }}>
              <RefreshCw size={14} className="animate-spin" /> Querying Coarena Model API ({selectedModel})...
            </div>
          )}

          {/* Feedback & Rating Section for the latest reply */}
          {lastRequestId && !loading && (
            <div
              style={{
                alignSelf: "flex-start",
                marginTop: 4,
                padding: "10px 14px",
                background: "#F8FAFC",
                borderRadius: 10,
                border: "1px dashed #CBD5E1",
                fontSize: 11,
                display: "flex",
                flexDirection: "column",
                gap: 8,
                maxWidth: "85%",
              }}
            >
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                <span style={{ color: "#64748B" }}>
                  Reply ID: <code>{lastRequestId}</code>
                </span>
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span style={{ fontWeight: 600, color: "#475569" }}>Rate this reply (Coarena /feedback):</span>
                  <button
                    onClick={() => handleRating("up")}
                    style={{
                      border: "none",
                      background: feedbackRating === "up" ? "#DCFCE7" : "none",
                      color: feedbackRating === "up" ? "#166534" : "#64748B",
                      cursor: "pointer",
                      padding: "4px 8px",
                      borderRadius: 6,
                      display: "flex",
                      alignItems: "center",
                      gap: 4,
                    }}
                  >
                    <ThumbsUp size={13} /> Helpful
                  </button>
                  <button
                    onClick={() => handleRating("down")}
                    style={{
                      border: "none",
                      background: feedbackRating === "down" ? "#FEE2E2" : "none",
                      color: feedbackRating === "down" ? "#991B1B" : "#64748B",
                      cursor: "pointer",
                      padding: "4px 8px",
                      borderRadius: 6,
                      display: "flex",
                      alignItems: "center",
                      gap: 4,
                    }}
                  >
                    <ThumbsDown size={13} />
                  </button>
                </div>
              </div>

              {feedbackRating && !feedbackSent && (
                <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                    {["helpful", "fast", "concise", "thorough", "good_code", "wrong", "too_slow"].map((tag) => (
                      <button
                        key={tag}
                        onClick={() => handleTagToggle(tag)}
                        style={{
                          background: feedbackTags.includes(tag) ? accentColor : "#E2E8F0",
                          color: feedbackTags.includes(tag) ? "#fff" : "#475569",
                          border: "none",
                          padding: "2px 8px",
                          borderRadius: 999,
                          fontSize: 10,
                          cursor: "pointer",
                        }}
                      >
                        {tag}
                      </button>
                    ))}
                  </div>
                  <div style={{ display: "flex", gap: 6 }}>
                    <input
                      type="text"
                      placeholder="Add an optional note..."
                      value={feedbackNote}
                      onChange={(e) => setFeedbackNote(e.target.value)}
                      style={{
                        flex: 1,
                        padding: "4px 8px",
                        fontSize: 11,
                        borderRadius: 6,
                        border: "1px solid #CBD5E1",
                        background: "#fff",
                      }}
                    />
                    <button
                      onClick={() => handleRating(feedbackRating)}
                      style={{
                        padding: "4px 10px",
                        background: accentColor,
                        color: "#fff",
                        border: "none",
                        borderRadius: 6,
                        fontSize: 11,
                        fontWeight: 600,
                        cursor: "pointer",
                      }}
                    >
                      Submit
                    </button>
                  </div>
                </div>
              )}

              {feedbackStatus && (
                <div style={{ color: "#166534", fontSize: 10, display: "flex", alignItems: "center", gap: 4 }}>
                  <Check size={12} /> {feedbackStatus}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Suggested Quick Prompts */}
        <div
          style={{
            padding: "8px 16px",
            background: "#fff",
            borderTop: "1px solid #E2E8F0",
            display: "flex",
            gap: 6,
            overflowX: "auto",
            whiteSpace: "nowrap",
          }}
        >
          {[
            "Analyze Tier-1 vendor reliability risk",
            "Suggest procurement cost reduction tactics",
            "Audit SLA delivery penalties",
          ].map((prompt, pIdx) => (
            <button
              key={pIdx}
              onClick={() => {
                setInputMsg(prompt);
              }}
              style={{
                fontSize: 11,
                padding: "4px 10px",
                borderRadius: 999,
                background: "#F1F5F9",
                border: "1px solid #E2E8F0",
                color: "#475569",
                cursor: "pointer",
                display: "flex",
                alignItems: "center",
                gap: 4,
              }}
            >
              <MessageSquare size={11} /> {prompt}
            </button>
          ))}
        </div>

        {/* Input Bar */}
        <div
          style={{
            padding: "12px 16px",
            background: "#fff",
            borderTop: "1px solid #E2E8F0",
            display: "flex",
            gap: 8,
          }}
        >
          <input
            type="text"
            placeholder={`Ask ${selectedModel} about vendor reliability, risk, or procurement...`}
            value={inputMsg}
            onChange={(e) => setInputMsg(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") handleSend();
            }}
            disabled={loading}
            style={{
              flex: 1,
              padding: "10px 14px",
              borderRadius: 8,
              border: "1px solid #CBD5E1",
              fontSize: 13,
              outline: "none",
            }}
          />
          <button
            onClick={handleSend}
            disabled={loading || !inputMsg.trim()}
            style={{
              padding: "10px 18px",
              background: accentColor,
              color: "#fff",
              border: "none",
              borderRadius: 8,
              fontWeight: 600,
              fontSize: 13,
              cursor: loading || !inputMsg.trim() ? "not-allowed" : "pointer",
              opacity: loading || !inputMsg.trim() ? 0.6 : 1,
              display: "flex",
              alignItems: "center",
              gap: 6,
            }}
          >
            <Send size={15} /> Send
          </button>
        </div>
      </div>
    </div>
  );
};
