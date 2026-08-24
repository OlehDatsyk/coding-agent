/**
 * App shell logic: view routing, dashboard, editor run flow, history, and
 * prompt library interactions. Plain vanilla JS, no framework/build step.
 */

const state = {
  sessionId: null,
  history: [],
  prompts: [],
};

const ACTION_LABELS = {
  explain: "Explain",
  review: "Review",
  refactor: "Refactor",
  generate: "Generate",
  debug: "Debug",
  write_tests: "Write Tests",
  generate_docs: "Generate Docs",
};

function formatTime(iso) {
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return iso;
  }
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

// --- View routing -----------------------------------------------------

function switchView(viewName) {
  document
    .querySelectorAll(".view")
    .forEach((el) => el.classList.remove("active"));
  document
    .querySelectorAll(".nav-item")
    .forEach((el) => el.classList.remove("active"));
  document.getElementById(`view-${viewName}`).classList.add("active");
  document
    .querySelector(`.nav-item[data-view="${viewName}"]`)
    .classList.add("active");

  if (viewName === "dashboard") refreshDashboard();
  if (viewName === "history") refreshHistory();
  if (viewName === "prompts") refreshPrompts();
}

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});

// --- Health indicator ---------------------------------------------------

async function checkHealth() {
  const el = document.getElementById("health-indicator");
  try {
    const data = await API.health();
    el.textContent = data.openai_configured
      ? "API connected"
      : "API key missing";
    el.className = `health-indicator ${data.openai_configured ? "ok" : "down"}`;
  } catch {
    el.textContent = "Server unreachable";
    el.className = "health-indicator down";
  }
}

// --- Dashboard ------------------------------------------------------------

async function refreshDashboard() {
  try {
    const [history, prompts] = await Promise.all([
      API.listHistory(10),
      API.listPrompts(),
    ]);
    state.history = history;
    state.prompts = prompts;

    document.getElementById("stat-total-runs").textContent = history.length;
    document.getElementById("stat-total-tools").textContent = history.reduce(
      (sum, h) => sum + (h.tool_calls?.length || 0),
      0,
    );
    document.getElementById("stat-total-prompts").textContent = prompts.length;

    const container = document.getElementById("dashboard-recent");
    if (history.length === 0) {
      container.innerHTML =
        '<div class="empty-state">No runs yet. Head to the Editor to get started.</div>';
      return;
    }
    container.innerHTML = history
      .slice(0, 5)
      .map(
        (h) => `
        <div class="list-item">
          <div class="list-item-top">
            <span class="badge">${ACTION_LABELS[h.action] || h.action} · ${h.language}</span>
            <span class="timestamp">${formatTime(h.created_at)}</span>
          </div>
          <div class="list-item-body">${escapeHtml(h.output.slice(0, 240))}${h.output.length > 240 ? "..." : ""}</div>
        </div>`,
      )
      .join("");
  } catch (err) {
    document.getElementById("dashboard-recent").innerHTML =
      `<div class="empty-state">${escapeHtml(err.message)}</div>`;
  }
}

// --- Editor -----------------------------------------------------------

const runBtn = document.getElementById("run-agent-btn");
const codeInput = document.getElementById("code-input");
const instructionsInput = document.getElementById("instructions-input");
const outputArea = document.getElementById("output-area");
const runStatus = document.getElementById("run-status");
const planPanel = document.getElementById("plan-panel");
const planList = document.getElementById("plan-list");
const toolsPanel = document.getElementById("tools-panel");
const toolsList = document.getElementById("tools-list");

document.getElementById("clear-code-btn").addEventListener("click", () => {
  codeInput.value = "";
});

document
  .getElementById("copy-output-btn")
  .addEventListener("click", async () => {
    await navigator.clipboard.writeText(outputArea.textContent);
    const btn = document.getElementById("copy-output-btn");
    const original = btn.textContent;
    btn.textContent = "Copied!";
    setTimeout(() => (btn.textContent = original), 1200);
  });

runBtn.addEventListener("click", async () => {
  const action = document.getElementById("action-select").value;
  const language = document.getElementById("language-select").value;
  const code = codeInput.value;
  const instructions = instructionsInput.value;

  if (!code.trim() && !instructions.trim()) {
    runStatus.textContent = "Add some code or instructions first.";
    return;
  }

  runBtn.disabled = true;
  runStatus.textContent =
    "Running agent (planning -> tool calls -> response)...";
  outputArea.textContent = "";
  planPanel.classList.add("hidden");
  toolsPanel.classList.add("hidden");

  try {
    const result = await API.runAgent({
      action,
      language,
      code,
      instructions,
      sessionId: state.sessionId,
    });
    state.sessionId = result.session_id;

    outputArea.textContent = result.output;
    runStatus.textContent = `Done · session ${result.session_id.slice(0, 8)}`;

    if (result.plan?.length) {
      planList.innerHTML = result.plan
        .map((s) => `<li>${escapeHtml(s.description)}</li>`)
        .join("");
      planPanel.classList.remove("hidden");
    }

    if (result.tool_calls?.length) {
      toolsList.innerHTML = result.tool_calls
        .map(
          (t) => `
          <div class="tool-call-item">
            <div class="tool-call-name">${escapeHtml(t.tool_name)}(${escapeHtml(JSON.stringify(t.arguments))})</div>
            <div class="tool-call-result">${escapeHtml(t.result)}</div>
          </div>`,
        )
        .join("");
      toolsPanel.classList.remove("hidden");
    }
  } catch (err) {
    outputArea.textContent = `Error: ${err.message}`;
    runStatus.textContent = "Failed";
  } finally {
    runBtn.disabled = false;
  }
});

// --- History ------------------------------------------------------------

async function refreshHistory() {
  const container = document.getElementById("history-list");
  try {
    const entries = await API.listHistory(100);
    if (entries.length === 0) {
      container.innerHTML = '<div class="empty-state">No history yet.</div>';
      return;
    }
    container.innerHTML = entries
      .map(
        (h) => `
        <div class="list-item" data-id="${h.entry_id}">
          <div class="list-item-top">
            <span class="badge">${ACTION_LABELS[h.action] || h.action} · ${h.language}</span>
            <span>
              <span class="timestamp">${formatTime(h.created_at)}</span>
              <button class="btn-ghost delete-history-btn" data-id="${h.entry_id}">Delete</button>
            </span>
          </div>
          <div class="list-item-body">${escapeHtml(h.output.slice(0, 500))}${h.output.length > 500 ? "..." : ""}</div>
        </div>`,
      )
      .join("");

    container.querySelectorAll(".delete-history-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await API.deleteHistoryEntry(btn.dataset.id);
        refreshHistory();
      });
    });
  } catch (err) {
    container.innerHTML = `<div class="empty-state">${escapeHtml(err.message)}</div>`;
  }
}

// --- Prompt library -----------------------------------------------------

const promptForm = document.getElementById("prompt-form");

promptForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = document.getElementById("prompt-title").value.trim();
  const action = document.getElementById("prompt-action").value;
  const language = document.getElementById("prompt-language").value;
  const template = document.getElementById("prompt-template").value.trim();

  if (!title || !template) return;

  try {
    await API.createPrompt({ title, action, language, template, tags: [] });
    promptForm.reset();
    refreshPrompts();
  } catch (err) {
    alert(err.message);
  }
});

async function refreshPrompts() {
  const container = document.getElementById("prompts-list");
  try {
    const prompts = await API.listPrompts();
    if (prompts.length === 0) {
      container.innerHTML =
        '<div class="empty-state">No saved prompts yet.</div>';
      return;
    }
    container.innerHTML = prompts
      .map(
        (p) => `
        <div class="list-item" data-id="${p.prompt_id}">
          <div class="list-item-top">
            <strong>${escapeHtml(p.title)}</strong>
            <span>
              <button class="btn-ghost use-prompt-btn" data-id="${p.prompt_id}">Use</button>
              <button class="btn-ghost delete-prompt-btn" data-id="${p.prompt_id}">Delete</button>
            </span>
          </div>
          <div class="list-item-body">
            <span class="badge">${ACTION_LABELS[p.action] || p.action} · ${p.language}</span><br/>
            ${escapeHtml(p.template)}
          </div>
        </div>`,
      )
      .join("");

    container.querySelectorAll(".delete-prompt-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        await API.deletePrompt(btn.dataset.id);
        refreshPrompts();
      });
    });

    container.querySelectorAll(".use-prompt-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const prompt = prompts.find((p) => p.prompt_id === btn.dataset.id);
        if (!prompt) return;
        document.getElementById("action-select").value = prompt.action;
        document.getElementById("language-select").value = prompt.language;
        document.getElementById("instructions-input").value = prompt.template;
        switchView("editor");
      });
    });
  } catch (err) {
    container.innerHTML = `<div class="empty-state">${escapeHtml(err.message)}</div>`;
  }
}

// --- Init -----------------------------------------------------------

checkHealth();
refreshDashboard();
setInterval(checkHealth, 30_000);
