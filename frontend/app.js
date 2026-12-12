const API_BASE = window.location.port === "3000" ? "" : "http://127.0.0.1:8000";

const statusBadge = document.getElementById("statusBadge");
const sessionsList = document.getElementById("sessionsList");
const newSessionBtn = document.getElementById("newSessionBtn");
const agentSelect = document.getElementById("agentSelect");
const modelInput = document.getElementById("modelInput");
const sessionInput = document.getElementById("sessionInput");
const chatFeed = document.getElementById("chatFeed");
const chatForm = document.getElementById("chatForm");
const promptInput = document.getElementById("promptInput");
const sendBtn = document.getElementById("sendBtn");

function appendMessage(role, content, meta = "") {
  const box = document.createElement("div");
  box.className = `message ${role}`;
  if (meta) {
    const header = document.createElement("div");
    header.className = "message-meta";
    header.textContent = meta;
    box.appendChild(header);
  }
  const body = document.createElement("div");
  body.textContent = content;
  box.appendChild(body);
  chatFeed.appendChild(box);
  chatFeed.scrollTop = chatFeed.scrollHeight;
  return box;
}

async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (!res.ok) throw new Error("API indisponible");
    const data = await res.json();
    statusBadge.textContent = data.ollama_reachable ? "API + Ollama OK" : "API OK (Ollama off)";
    statusBadge.classList.add("online");
    if (!modelInput.value && data.default_model) {
      modelInput.placeholder = data.default_model;
    }
  } catch {
    statusBadge.textContent = "Hors ligne";
    statusBadge.classList.remove("online");
  }
}

async function loadSessions() {
  try {
    const res = await fetch(`${API_BASE}/api/chat/sessions`);
    if (!res.ok) return;
    const sessions = await res.json();
    sessionsList.innerHTML = "";
    const currentId = sessionInput.value.trim();

    sessions.forEach((s) => {
      const row = document.createElement("div");
      row.className = `session-item ${s.id === currentId ? "active" : ""}`;

      const title = document.createElement("span");
      title.className = "session-title";
      title.textContent = s.title || s.id;
      title.onclick = () => selectSession(s.id);

      const del = document.createElement("button");
      del.className = "delete-session";
      del.type = "button";
      del.textContent = "✕";
      del.title = "Supprimer la session";
      del.onclick = async (e) => {
        e.stopPropagation();
        await fetch(`${API_BASE}/api/chat/sessions/${encodeURIComponent(s.id)}`, { method: "DELETE" });
        if (sessionInput.value === s.id) {
          sessionInput.value = `session-${Date.now()}`;
          chatFeed.innerHTML = "";
        }
        loadSessions();
      };

      row.appendChild(title);
      row.appendChild(del);
      sessionsList.appendChild(row);
    });
  } catch (err) {
    console.error("Erreur chargement sessions:", err);
  }
}

async function selectSession(sessionId) {
  sessionInput.value = sessionId;
  chatFeed.innerHTML = "";
  try {
    const res = await fetch(`${API_BASE}/api/chat/sessions/${encodeURIComponent(sessionId)}/history`);
    if (!res.ok) return;
    const messages = await res.json();
    messages.forEach((m) => {
      const meta = m.role === "assistant"
        ? `AGENT: ${(m.agent || "chat").toUpperCase()} • MODÈLE: ${m.model || ""}`
        : "VOUS";
      appendMessage(m.role, m.content, meta);
    });
    loadSessions();
  } catch (err) {
    console.error("Erreur historique:", err);
  }
}

newSessionBtn.addEventListener("click", () => {
  const newId = `session-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}`;
  sessionInput.value = newId;
  chatFeed.innerHTML = "";
  appendMessage("assistant", `Nouvelle session démarrée (${newId}).`, "SYSTÈME");
  loadSessions();
});

promptInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    chatForm.requestSubmit();
  }
});

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = promptInput.value.trim();
  if (!message) return;

  const session_id = sessionInput.value.trim() || "session-principale";
  const agent = agentSelect.value || null;
  const model = modelInput.value.trim() || null;

  appendMessage("user", message, "VOUS");
  promptInput.value = "";
  sendBtn.disabled = true;

  const thinkingBox = appendMessage("assistant", "Génération de la réponse en cours...", "TRAITEMENT");

  try {
    const res = await fetch(`${API_BASE}/api/chat/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id, agent, model }),
    });
    const data = await res.json();
    thinkingBox.remove();

    if (res.ok) {
      appendMessage(
        "assistant",
        data.response,
        `AGENT: ${data.agent.toUpperCase()} • MODÈLE: ${data.model}`
      );
      loadSessions();
    } else {
      appendMessage("assistant", `Erreur (${res.status}) : ${data.detail || JSON.stringify(data)}`, "ERREUR");
    }
  } catch (err) {
    thinkingBox.remove();
    appendMessage("assistant", `Impossible de joindre le backend : ${err.message}`, "ERREUR RÉSEAU");
  } finally {
    sendBtn.disabled = false;
    promptInput.focus();
  }
});

checkHealth();
loadSessions();
selectSession(sessionInput.value);
