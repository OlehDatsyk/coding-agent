/**
 * Minimal fetch-based API client for the Coding Agent backend.
 * No build step, no dependencies - plain ES modules loaded via <script>.
 */
const API = {
  async health() {
    const res = await fetch("/health");
    if (!res.ok) throw new Error("Health check failed");
    return res.json();
  },

  async runAgent({ action, language, code, instructions, sessionId }) {
    const res = await fetch("/api/agent/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        action,
        language,
        code,
        instructions,
        session_id: sessionId || null,
      }),
    });
    if (!res.ok) {
      const body = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(body.detail || "Agent run failed");
    }
    return res.json();
  },

  async listHistory(limit = 50) {
    const res = await fetch(`/api/history?limit=${limit}`);
    if (!res.ok) throw new Error("Failed to load history");
    return res.json();
  },

  async deleteHistoryEntry(entryId) {
    const res = await fetch(`/api/history/${entryId}`, { method: "DELETE" });
    if (!res.ok && res.status !== 204)
      throw new Error("Failed to delete history entry");
  },

  async listPrompts() {
    const res = await fetch("/api/prompts");
    if (!res.ok) throw new Error("Failed to load prompts");
    return res.json();
  },

  async createPrompt({ title, action, language, template, tags }) {
    const res = await fetch("/api/prompts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, action, language, template, tags }),
    });
    if (!res.ok) {
      const body = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(body.detail || "Failed to save prompt");
    }
    return res.json();
  },

  async deletePrompt(promptId) {
    const res = await fetch(`/api/prompts/${promptId}`, { method: "DELETE" });
    if (!res.ok && res.status !== 204)
      throw new Error("Failed to delete prompt");
  },
};
