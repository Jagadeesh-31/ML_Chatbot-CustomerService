class ChatbotUI {
  constructor() {
    this.sessionId = null;
    this.messages = document.getElementById("messages");
    this.form = document.getElementById("chatForm");
    this.input = document.getElementById("messageInput");
    this.sendButton = document.getElementById("sendButton");
    this.sessionIdLabel = document.getElementById("sessionId");
    this.typingIndicator = document.getElementById("typingIndicator");
    this.debugPanel = document.getElementById("debugPanel");
    this.debugToggle = document.getElementById("debugToggle");
    this.initEventListeners();
    this.createNewSession();
  }

  initEventListeners() {
    this.form.addEventListener("submit", (event) => this.handleSendMessage(event));
    this.debugToggle.addEventListener("click", () => this.toggleDebugPanel());
  }

  async createNewSession() {
    try {
      const response = await fetch("/chat/new-session", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({})
      });
      const data = await response.json();
      this.sessionId = data.session_id;
      this.sessionIdLabel.textContent = this.sessionId;
      this.addSystemMessage("Connected to support.");
      this.input.focus();
    } catch (error) {
      this.sessionIdLabel.textContent = "Unavailable";
      this.addSystemMessage("Could not start a session. Please refresh the page.");
    }
  }

  async handleSendMessage(event) {
    event.preventDefault();
    const message = this.input.value.trim();
    if (!message || !this.sessionId) {
      return;
    }

    this.addMessage("user", message);
    this.input.value = "";
    this.setLoading(true);

    try {
      const response = await fetch("/chat/message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: this.sessionId, message })
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Message failed");
      }
      this.addMessage("bot", data.response);
      this.updateDebugInfo(data);
    } catch (error) {
      this.addSystemMessage(error.message || "Something went wrong.");
    } finally {
      this.setLoading(false);
      this.input.focus();
    }
  }

  addMessage(role, content) {
    const row = document.createElement("article");
    row.className = `message-row ${role}`;

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = content;

    const meta = document.createElement("span");
    meta.className = "message-meta";
    meta.textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

    bubble.appendChild(meta);
    row.appendChild(bubble);
    this.messages.appendChild(row);
    this.scrollToBottom();
  }

  addSystemMessage(content) {
    const row = document.createElement("article");
    row.className = "message-row";
    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    bubble.textContent = content;
    row.appendChild(bubble);
    this.messages.appendChild(row);
    this.scrollToBottom();
  }

  setLoading(isLoading) {
    this.sendButton.disabled = isLoading;
    this.input.disabled = isLoading;
    this.typingIndicator.classList.toggle("hidden", !isLoading);
  }

  toggleDebugPanel() {
    const isHidden = this.debugPanel.classList.toggle("hidden");
    this.debugToggle.setAttribute("aria-pressed", String(!isHidden));
  }

  updateDebugInfo(data) {
    document.getElementById("debugIntent").textContent = data.intent || "-";
    document.getElementById("debugConfidence").textContent = String(data.confidence ?? "-");
    document.getElementById("debugSentiment").textContent = data.sentiment?.label || "-";
    const entities = data.entities?.entities || [];
    document.getElementById("debugEntities").textContent = entities.length
      ? entities.map((entity) => `${entity.type}: ${entity.text}`).join(", ")
      : "-";
  }

  scrollToBottom() {
    this.messages.scrollTop = this.messages.scrollHeight;
  }
}

window.addEventListener("DOMContentLoaded", () => new ChatbotUI());
