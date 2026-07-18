const API_BASE = "http://127.0.0.1:8000";

const chatEl = document.getElementById("chat");
const statusEl = document.getElementById("status");
const formEl = document.getElementById("composer");
const inputEl = document.getElementById("input");

function addMessage(role, text) {
  const el = document.createElement("div");
  el.className = `msg msg--${role}`;
  el.textContent = text;
  chatEl.appendChild(el);
  chatEl.scrollTop = chatEl.scrollHeight;
  return el;
}

function addAssistantMessage(answer, sources, latencyMs, tokens) {
  const el = document.createElement("div");
  el.className = "msg msg--assistant";

  const textEl = document.createElement("div");
  textEl.textContent = answer;
  el.appendChild(textEl);

  if (sources && sources.length > 0) {
    const sourcesEl = document.createElement("div");
    sourcesEl.className = "msg__sources";
    sourcesEl.textContent =
      "sources: " + sources.map((s) => s.source_doc).join(", ");
    el.appendChild(sourcesEl);
  }

  const metaEl = document.createElement("div");
  metaEl.className = "msg__meta";
  metaEl.textContent = `${latencyMs.toFixed(0)}ms · ${tokens} tokens`;
  el.appendChild(metaEl);

  chatEl.appendChild(el);
  chatEl.scrollTop = chatEl.scrollHeight;
}

async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    const data = await res.json();
    statusEl.textContent = `online · ${data.knowledge_base_size} chunks indexed`;
  } catch (err) {
    statusEl.textContent = "backend unreachable";
  }
}

async function sendQuery(question) {
  const res = await fetch(`${API_BASE}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "request failed" }));
    throw new Error(err.detail || "request failed");
  }

  return res.json();
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = inputEl.value.trim();
  if (!question) return;

  addMessage("user", question);
  inputEl.value = "";
  inputEl.disabled = true;

  const pendingEl = addMessage("assistant", "thinking…");

  try {
    const data = await sendQuery(question);
    pendingEl.remove();
    addAssistantMessage(data.answer, data.sources, data.latency_ms, data.tokens_generated);
  } catch (err) {
    pendingEl.textContent = `error: ${err.message}`;
  } finally {
    inputEl.disabled = false;
    inputEl.focus();
  }
});

checkHealth();
