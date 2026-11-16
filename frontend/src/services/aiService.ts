/**
 * Coarena AI Model Service for VendorIQ
 * Provides access to free Coarena models (Claude Haiku 5.5, Claude Fable, MiniMax, Qwen, etc.)
 * with live reply rating via POST https://coarena.ai/api/v1/feedback
 */

export interface AIModel {
  id: string;
  display_name: string;
  owned_by: string;
  description?: string;
  max_tokens?: number;
}

export interface AIChatMessage {
  role: "system" | "user" | "assistant";
  content: string;
}

export interface AIChatResponse {
  success: boolean;
  request_id: string;
  model: string;
  content: string;
  usage?: Record<string, any>;
  is_fallback?: boolean;
}

export interface AIFeedbackPayload {
  request_id: string;
  rating: "up" | "down" | null;
  tags?: string[];
  note?: string;
}

const API_BASE = "http://127.0.0.1:8000/api/v1/ai";

export const aiService = {
  async getModels(): Promise<AIModel[]> {
    try {
      const res = await fetch(`${API_BASE}/models`);
      if (!res.ok) throw new Error("Failed to load models");
      return await res.json();
    } catch (err) {
      console.warn("Using default models list:", err);
      return [
        { id: "claude-haiku-5-5", display_name: "Claude Haiku 5.5 (Fast)", owned_by: "anthropic" },
        { id: "claude-fable-5-2", display_name: "Claude Fable 5.2 (Flagship)", owned_by: "anthropic" },
        { id: "minimax-m3-1-flash", display_name: "MiniMax M3.1 Flash (Low Latency)", owned_by: "minimax" },
        { id: "qwen3-8-2-4t-a95b", display_name: "Qwen3.8-2.4T-A95B (Reasoning)", owned_by: "qwen" },
      ];
    }
  },

  async sendChat(
    messages: AIChatMessage[],
    model: string = "claude-haiku-5-5",
    apiKey?: string
  ): Promise<AIChatResponse> {
    const res = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        messages,
        model,
        api_key: apiKey || undefined,
      }),
    });
    if (!res.ok) {
      throw new Error(`Chat API error (${res.status})`);
    }
    return await res.json();
  },

  async submitFeedback(payload: AIFeedbackPayload, apiKey?: string): Promise<{ success: boolean; message: string }> {
    const res = await fetch(`${API_BASE}/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...payload,
        api_key: apiKey || undefined,
      }),
    });
    return await res.json();
  },

  async getVendorAssessment(
    vendorId: number,
    model: string = "claude-haiku-5-5",
    customQuestion?: string
  ): Promise<{
    vendor_id: number;
    vendor_name: string;
    assessment: string;
    request_id: string;
    model: string;
    is_fallback?: boolean;
  }> {
    const res = await fetch(`${API_BASE}/vendor-assessment`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        vendor_id: vendorId,
        model,
        custom_question: customQuestion,
      }),
    });
    if (!res.ok) {
      throw new Error("Failed to generate vendor assessment");
    }
    return await res.json();
  },
};
