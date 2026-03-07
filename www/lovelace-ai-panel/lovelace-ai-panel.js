/**
 * Lovelace AI Generator Panel
 * Custom panel for Home Assistant that uses Claude AI to generate Lovelace dashboards
 */

const STYLES = `
  :host {
    display: block;
    height: 100%;
    background: var(--primary-background-color, #111827);
    font-family: var(--paper-font-body1_-_font-family, 'Roboto', sans-serif);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }

  .container {
    display: grid;
    grid-template-columns: 340px 1fr;
    height: 100vh;
    overflow: hidden;
  }

  /* ---- SIDEBAR ---- */
  .sidebar {
    background: #0f172a;
    border-right: 1px solid #1e293b;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .sidebar-header {
    padding: 20px;
    border-bottom: 1px solid #1e293b;
    background: linear-gradient(135deg, #0f172a, #1e1b4b);
  }

  .sidebar-header h1 {
    font-size: 18px;
    font-weight: 700;
    color: #e2e8f0;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .sidebar-header h1 .icon {
    width: 32px; height: 32px;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px;
    box-shadow: 0 0 12px #6366f155;
  }

  .sidebar-header p {
    font-size: 12px;
    color: #64748b;
    margin-top: 6px;
    line-height: 1.4;
  }

  /* Chat history */
  .chat-history {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    scrollbar-width: thin;
    scrollbar-color: #1e293b transparent;
  }

  .chat-history::-webkit-scrollbar { width: 4px; }
  .chat-history::-webkit-scrollbar-track { background: transparent; }
  .chat-history::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 4px; }

  .message {
    display: flex;
    flex-direction: column;
    gap: 4px;
    animation: slideIn 0.2s ease;
  }

  @keyframes slideIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .message.user { align-items: flex-end; }
  .message.assistant { align-items: flex-start; }

  .message-bubble {
    max-width: 90%;
    padding: 10px 14px;
    border-radius: 12px;
    font-size: 13px;
    line-height: 1.5;
  }

  .message.user .message-bubble {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white;
    border-bottom-right-radius: 4px;
  }

  .message.assistant .message-bubble {
    background: #1e293b;
    color: #e2e8f0;
    border-bottom-left-radius: 4px;
  }

  .message-label {
    font-size: 10px;
    color: #475569;
    padding: 0 4px;
  }

  /* Input area */
  .input-area {
    padding: 16px;
    border-top: 1px solid #1e293b;
    background: #0f172a;
  }

  .input-wrapper {
    display: flex;
    gap: 8px;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 8px 12px;
    transition: border-color 0.2s;
  }

  .input-wrapper:focus-within {
    border-color: #6366f1;
    box-shadow: 0 0 0 2px #6366f122;
  }

  .chat-input {
    flex: 1;
    background: none;
    border: none;
    outline: none;
    color: #e2e8f0;
    font-size: 13px;
    resize: none;
    font-family: inherit;
    min-height: 20px;
    max-height: 80px;
  }

  .chat-input::placeholder { color: #475569; }

  .send-btn {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    border: none;
    border-radius: 8px;
    width: 32px; height: 32px;
    cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    font-size: 14px;
    transition: opacity 0.2s, transform 0.1s;
    flex-shrink: 0;
    align-self: flex-end;
  }

  .send-btn:hover { opacity: 0.9; transform: scale(1.05); }
  .send-btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }

  .quick-prompts {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 10px;
  }

  .quick-prompt {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 20px;
    color: #94a3b8;
    font-size: 11px;
    padding: 4px 10px;
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
  }

  .quick-prompt:hover {
    background: #334155;
    color: #e2e8f0;
    border-color: #6366f1;
  }

  .reset-btn {
    width: 100%;
    background: none;
    border: 1px solid #1e293b;
    border-radius: 8px;
    color: #475569;
    font-size: 11px;
    padding: 6px;
    cursor: pointer;
    margin-top: 8px;
    transition: all 0.2s;
  }
  .reset-btn:hover { border-color: #334155; color: #94a3b8; }

  /* ---- MAIN AREA ---- */
  .main {
    display: flex;
    flex-direction: column;
    background: #111827;
    overflow: hidden;
  }

  .main-header {
    padding: 16px 24px;
    background: #0f172a;
    border-bottom: 1px solid #1e293b;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .main-header h2 {
    font-size: 15px;
    font-weight: 600;
    color: #e2e8f0;
  }

  .main-header .meta {
    font-size: 11px;
    color: #475569;
    margin-top: 2px;
  }

  .toolbar {
    display: flex;
    gap: 8px;
  }

  .btn {
    border: none;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    padding: 8px 16px;
    cursor: pointer;
    transition: all 0.2s;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .btn-primary {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white;
    box-shadow: 0 2px 8px #6366f133;
  }

  .btn-primary:hover { opacity: 0.9; transform: translateY(-1px); }
  .btn-primary:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }

  .btn-secondary {
    background: #1e293b;
    color: #94a3b8;
    border: 1px solid #334155;
  }

  .btn-secondary:hover { background: #334155; color: #e2e8f0; }

  .btn-success {
    background: linear-gradient(135deg, #10b981, #059669);
    color: white;
  }

  .btn-success:hover { opacity: 0.9; }

  /* Content area */
  .content {
    flex: 1;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }

  .tabs {
    display: flex;
    gap: 2px;
    padding: 12px 24px 0;
    background: #0f172a;
  }

  .tab {
    padding: 8px 16px;
    font-size: 12px;
    font-weight: 600;
    color: #475569;
    cursor: pointer;
    border-radius: 8px 8px 0 0;
    border: 1px solid transparent;
    border-bottom: none;
    transition: all 0.2s;
  }

  .tab.active {
    background: #111827;
    color: #e2e8f0;
    border-color: #1e293b;
  }

  .tab:hover:not(.active) { color: #94a3b8; }

  .tab-content {
    flex: 1;
    overflow: auto;
    padding: 20px 24px;
  }

  /* YAML Editor */
  .yaml-editor-wrapper {
    height: 100%;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .yaml-editor {
    flex: 1;
    background: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 12px;
    color: #a5f3fc;
    font-family: 'JetBrains Mono', 'Fira Code', 'Courier New', monospace;
    font-size: 13px;
    padding: 16px;
    resize: none;
    outline: none;
    line-height: 1.6;
    width: 100%;
    min-height: 400px;
    tab-size: 2;
    transition: border-color 0.2s;
  }

  .yaml-editor:focus { border-color: #6366f155; }

  /* Preview */
  .preview-area {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 20px;
    min-height: 300px;
  }

  .preview-card {
    background: #1e293b;
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 10px;
    border-left: 3px solid #6366f1;
  }

  .preview-card-title {
    font-size: 13px;
    font-weight: 600;
    color: #e2e8f0;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .preview-entity {
    font-size: 12px;
    color: #94a3b8;
    padding: 3px 0;
    padding-left: 12px;
    border-left: 1px solid #334155;
    margin: 2px 0;
  }

  /* Empty state */
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    min-height: 300px;
    text-align: center;
    color: #334155;
  }

  .empty-state .emoji { font-size: 48px; margin-bottom: 16px; }
  .empty-state h3 { font-size: 16px; color: #475569; margin-bottom: 8px; }
  .empty-state p { font-size: 13px; color: #334155; max-width: 300px; line-height: 1.5; }

  /* Notification */
  .notification {
    position: fixed;
    bottom: 24px;
    right: 24px;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 12px 18px;
    font-size: 13px;
    color: #e2e8f0;
    box-shadow: 0 8px 24px #00000066;
    z-index: 1000;
    animation: slideIn 0.3s ease;
    max-width: 320px;
  }

  .notification.success { border-color: #10b981; }
  .notification.error { border-color: #ef4444; }

  /* Loading spinner */
  .spinner {
    width: 16px; height: 16px;
    border: 2px solid #ffffff33;
    border-top-color: white;
    border-radius: 50%;
    animation: spin 0.6s linear infinite;
    display: inline-block;
  }

  @keyframes spin { to { transform: rotate(360deg); } }

  /* Explanation box */
  .explanation-box {
    background: #1e293b;
    border: 1px solid #334155;
    border-left: 3px solid #6366f1;
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 13px;
    color: #94a3b8;
    line-height: 1.5;
    margin-bottom: 12px;
  }

  .explanation-box strong { color: #e2e8f0; }

  /* Copy button */
  .copy-btn {
    position: absolute;
    top: 8px;
    right: 8px;
    background: #334155;
    border: none;
    border-radius: 6px;
    color: #94a3b8;
    font-size: 11px;
    padding: 4px 10px;
    cursor: pointer;
  }
  .copy-btn:hover { background: #475569; color: #e2e8f0; }

  .yaml-wrapper { position: relative; flex: 1; display: flex; flex-direction: column; }
`;

const QUICK_PROMPTS = [
  "🏠 Dashboard moderna casa completa",
  "💡 Pannello luci con mushroom cards",
  "🌡️ Vista clima con grafici temperatura",
  "🔒 Dashboard sicurezza e presenza",
  "⚡ Monitor energia con mini-graph",
  "🎬 Media player moderno",
  "🌤️ Meteo e sensori ambientali",
  "📊 Overview con chip e tile card",
];

class LovelaceAIPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._messages = [];
    this._currentYaml = "";
    this._currentTitle = "";
    this._currentExplanation = "";
    this._loading = false;
    this._activeTab = "yaml";
    this._hass = null;
  }

  set hass(hass) {
    this._hass = hass;
  }

  set narrow(narrow) {
    this._narrow = narrow;
  }

  set panel(panel) {
    this._panel = panel;
  }

  connectedCallback() {
    this._render();
  }

  _render() {
    this.shadowRoot.innerHTML = `
      <style>${STYLES}</style>
      <div class="container">
        ${this._renderSidebar()}
        ${this._renderMain()}
      </div>
    `;
    this._attachEvents();
  }

  _renderSidebar() {
    return `
      <div class="sidebar">
        <div class="sidebar-header">
          <h1>
            <div class="icon">✨</div>
            Lovelace AI
          </h1>
          <p>Descrivi la dashboard che vuoi creare e l'AI la genererà automaticamente con card moderne.</p>
          <div style="margin-top:8px;background:#1e293b;border:1px solid #334155;border-left:3px solid #f59e0b;border-radius:6px;padding:8px 10px;font-size:11px;color:#94a3b8;line-height:1.5;">
            💡 <strong style="color:#fbbf24">Per le card più belle</strong> installa via HACS:<br>
            <span style="color:#6366f1">Mushroom Cards · Mini Graph Card · Button Card</span>
          </div>
        </div>

        <div class="chat-history" id="chat-history">
          ${this._messages.length === 0 ? `
            <div class="empty-state" style="min-height:200px">
              <div class="emoji">💬</div>
              <p>Inizia descrivendo la dashboard che vuoi creare</p>
            </div>
          ` : this._messages.map(m => this._renderMessage(m)).join("")}
        </div>

        <div class="input-area">
          <div class="quick-prompts">
            ${QUICK_PROMPTS.map(p => `
              <button class="quick-prompt" data-prompt="${p.substring(2)}">${p}</button>
            `).join("")}
          </div>

          <div class="input-wrapper">
            <textarea
              id="chat-input"
              class="chat-input"
              placeholder="Es: Crea una dashboard per il soggiorno con luci, temperatura e TV..."
              rows="1"
            ></textarea>
            <button class="send-btn" id="send-btn" ${this._loading ? "disabled" : ""}>
              ${this._loading ? '<div class="spinner"></div>' : "➤"}
            </button>
          </div>

          <button class="reset-btn" id="reset-btn">🔄 Nuova conversazione</button>
        </div>
      </div>
    `;
  }

  _renderMessage(msg) {
    return `
      <div class="message ${msg.role}">
        <div class="message-label">${msg.role === "user" ? "Tu" : "🤖 AI"}</div>
        <div class="message-bubble">${msg.content}</div>
      </div>
    `;
  }

  _renderMain() {
    return `
      <div class="main">
        <div class="main-header">
          <div>
            <h2>${this._currentTitle || "Nessuna dashboard generata"}</h2>
            <div class="meta">${this._currentTitle ? "Dashboard pronta · Revisiona e applica" : "Usa la chat per generare una dashboard"}</div>
          </div>
          <div class="toolbar">
            ${this._currentYaml ? `
              <button class="btn btn-secondary" id="copy-btn">📋 Copia YAML</button>
              <button class="btn btn-success" id="apply-btn">🚀 Applica Dashboard</button>
            ` : ""}
          </div>
        </div>

        <div class="content">
          ${this._currentYaml ? `
            <div class="tabs">
              <div class="tab ${this._activeTab === "yaml" ? "active" : ""}" data-tab="yaml">YAML</div>
              <div class="tab ${this._activeTab === "preview" ? "active" : ""}" data-tab="preview">Anteprima</div>
            </div>
          ` : ""}

          <div class="tab-content">
            ${!this._currentYaml ? `
              <div class="empty-state">
                <div class="emoji">🏗️</div>
                <h3>Nessuna dashboard ancora</h3>
                <p>Descrivi nella chat cosa vuoi vedere nella tua dashboard di Home Assistant</p>
              </div>
            ` : this._activeTab === "yaml" ? this._renderYamlTab() : this._renderPreviewTab()}
          </div>
        </div>
      </div>
    `;
  }

  _renderYamlTab() {
    return `
      <div class="yaml-editor-wrapper">
        ${this._currentExplanation ? `
          <div class="explanation-box">
            <strong>💡 AI:</strong> ${this._currentExplanation}
          </div>
        ` : ""}
        <div class="yaml-wrapper">
          <textarea class="yaml-editor" id="yaml-editor" spellcheck="false">${this._currentYaml}</textarea>
        </div>
      </div>
    `;
  }

  _renderPreviewTab() {
    try {
      const parsed = this._parseYamlPreview(this._currentYaml);
      return `
        <div class="preview-area">
          <div style="font-size:12px;color:#475569;margin-bottom:16px;">
            📋 Anteprima struttura · ${parsed.viewCount} vista/e · ${parsed.cardCount} card
          </div>
          ${parsed.views.map(view => `
            <div style="margin-bottom:20px;">
              <div style="font-size:13px;font-weight:700;color:#6366f1;margin-bottom:8px;text-transform:uppercase;letter-spacing:1px;">
                📄 Vista: ${view.title || "Principale"}
              </div>
              ${view.cards.map(card => `
                <div class="preview-card">
                  <div class="preview-card-title">
                    ${this._cardIcon(card.type)} <span>${card.title || card.type || "Card"}</span>
                    <span style="font-size:10px;color:#475569;margin-left:auto;">${card.type || "unknown"}</span>
                  </div>
                  ${(card.entities || []).slice(0, 5).map(e => `
                    <div class="preview-entity">${typeof e === "string" ? e : e.entity || JSON.stringify(e)}</div>
                  `).join("")}
                  ${card.entity ? `<div class="preview-entity">${card.entity}</div>` : ""}
                  ${(card.entities || []).length > 5 ? `<div class="preview-entity" style="color:#6366f1">+${card.entities.length - 5} altri...</div>` : ""}
                </div>
              `).join("")}
            </div>
          `).join("")}
        </div>
      `;
    } catch (e) {
      return `<div class="preview-area" style="color:#ef4444">Errore nel parsing del YAML: ${e.message}</div>`;
    }
  }

  _cardIcon(type) {
    const icons = {
      entities: "📋", light: "💡", thermostat: "🌡️", media: "🎬",
      weather: "🌤️", sensor: "📊", button: "🔘", gauge: "⏱️",
      "glance": "👁️", "history-graph": "📈", tile: "⬜", camera: "📷",
    };
    return icons[type] || "🃏";
  }

  _parseYamlPreview(yamlStr) {
    // Simple regex-based YAML parser for preview (no external deps)
    const lines = yamlStr.split("\n");
    const views = [];
    let currentView = null;
    let currentCard = null;
    let inEntities = false;

    for (const line of lines) {
      const trimmed = line.trim();
      if (trimmed.startsWith("- title:") && line.startsWith("  - ")) {
        currentView = { title: trimmed.replace("- title:", "").trim().replace(/['"]/g, ""), cards: [] };
        views.push(currentView);
        currentCard = null;
        inEntities = false;
      } else if (trimmed.startsWith("- type:") && currentView) {
        currentCard = { type: trimmed.replace("- type:", "").trim(), entities: [] };
        currentView.cards.push(currentCard);
        inEntities = false;
      } else if (trimmed.startsWith("title:") && currentCard && !trimmed.includes("views:")) {
        currentCard.title = trimmed.replace("title:", "").trim().replace(/['"]/g, "");
      } else if (trimmed === "entities:" && currentCard) {
        inEntities = true;
      } else if (inEntities && trimmed.startsWith("- ") && currentCard) {
        const entity = trimmed.replace(/^- /, "").replace(/^entity:\s*/, "");
        if (entity && !entity.includes(":") || entity.includes(".")) {
          currentCard.entities.push(entity.replace(/['"]/g, ""));
        }
      } else if (!trimmed.startsWith("-") && !trimmed.startsWith(" ") && trimmed !== "") {
        inEntities = false;
      }
    }

    if (views.length === 0 && yamlStr.length > 0) {
      views.push({ title: "Vista", cards: [{ type: "generato", title: "Dashboard AI", entities: [] }] });
    }

    return {
      views,
      viewCount: views.length,
      cardCount: views.reduce((acc, v) => acc + v.cards.length, 0)
    };
  }

  _attachEvents() {
    // Send button
    const sendBtn = this.shadowRoot.getElementById("send-btn");
    const chatInput = this.shadowRoot.getElementById("chat-input");

    if (sendBtn) sendBtn.addEventListener("click", () => this._sendMessage());

    if (chatInput) {
      chatInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          this._sendMessage();
        }
      });
      chatInput.addEventListener("input", () => {
        chatInput.style.height = "auto";
        chatInput.style.height = Math.min(chatInput.scrollHeight, 80) + "px";
      });
    }

    // Quick prompts
    this.shadowRoot.querySelectorAll(".quick-prompt").forEach(btn => {
      btn.addEventListener("click", () => {
        if (chatInput) {
          chatInput.value = btn.dataset.prompt;
          this._sendMessage();
        }
      });
    });

    // Reset
    const resetBtn = this.shadowRoot.getElementById("reset-btn");
    if (resetBtn) resetBtn.addEventListener("click", () => {
      this._messages = [];
      this._currentYaml = "";
      this._currentTitle = "";
      this._currentExplanation = "";
      this._render();
    });

    // Tabs
    this.shadowRoot.querySelectorAll(".tab").forEach(tab => {
      tab.addEventListener("click", () => {
        this._activeTab = tab.dataset.tab;
        const yamlEditor = this.shadowRoot.getElementById("yaml-editor");
        if (yamlEditor) this._currentYaml = yamlEditor.value;
        this._render();
      });
    });

    // Copy YAML
    const copyBtn = this.shadowRoot.getElementById("copy-btn");
    if (copyBtn) copyBtn.addEventListener("click", () => {
      const yamlEditor = this.shadowRoot.getElementById("yaml-editor");
      const yaml = yamlEditor ? yamlEditor.value : this._currentYaml;
      navigator.clipboard.writeText(yaml);
      this._showNotification("YAML copiato negli appunti! 📋", "success");
    });

    // Apply dashboard
    const applyBtn = this.shadowRoot.getElementById("apply-btn");
    if (applyBtn) applyBtn.addEventListener("click", () => this._applyDashboard());

    // Save yaml changes
    const yamlEditor = this.shadowRoot.getElementById("yaml-editor");
    if (yamlEditor) {
      yamlEditor.addEventListener("input", () => {
        this._currentYaml = yamlEditor.value;
      });
    }
  }

  async _sendMessage() {
    const chatInput = this.shadowRoot.getElementById("chat-input");
    if (!chatInput) return;

    const message = chatInput.value.trim();
    if (!message || this._loading) return;

    chatInput.value = "";
    chatInput.style.height = "auto";

    this._messages.push({ role: "user", content: message });
    this._loading = true;
    this._render();

    try {
      // Use hass.callApi - the native HA method, handles auth automatically
      const data = await this._hass.callApi("POST", "lovelace_ai/chat", {
        message,
        reset_context: this._messages.length <= 1,
      });

      if (data && data.error) {
        this._messages.push({ role: "assistant", content: `❌ Errore: ${data.error}` });
      } else if (data) {
        const explanation = data.explanation || "Dashboard generata!";
        this._currentYaml = data.yaml || "";
        this._currentTitle = data.dashboard_title || "Dashboard AI";
        this._currentExplanation = explanation;
        this._messages.push({ role: "assistant", content: `✅ ${explanation}` });
        this._activeTab = "yaml";
      }
    } catch (err) {
      // hass.callApi throws an object {body, status} on HTTP errors
      const detail = err?.body?.message || err?.body || err?.message || String(err);
      this._messages.push({ role: "assistant", content: `❌ Errore API: ${detail}` });
    }

    this._loading = false;
    this._render();

    // Scroll to bottom of chat
    setTimeout(() => {
      const history = this.shadowRoot.getElementById("chat-history");
      if (history) history.scrollTop = history.scrollHeight;
    }, 50);
  }

  async _applyDashboard() {
    const yamlEditor = this.shadowRoot.getElementById("yaml-editor");
    const yaml = yamlEditor ? yamlEditor.value : this._currentYaml;

    if (!yaml) return;

    try {
      const data = await this._hass.callApi("POST", "lovelace_ai/apply", {
        yaml,
        title: this._currentTitle,
      });

      if (data && data.success) {
        this._showNotification(`🚀 Dashboard "${this._currentTitle}" applicata! Vai su Impostazioni → Dashboard per vederla.`, "success");
        this._messages.push({ role: "assistant", content: `✅ Dashboard applicata! Trovala in Impostazioni → Dashboard → "${this._currentTitle}"` });
        this._render();
      } else {
        this._showNotification(`❌ Errore: ${data?.error || "sconosciuto"}`, "error");
      }
    } catch (err) {
      const detail = err?.body?.message || err?.body || err?.message || String(err);
      this._showNotification(`❌ Errore: ${detail}`, "error");
    }
  }

  _showNotification(message, type = "info") {
    const existing = this.shadowRoot.querySelector(".notification");
    if (existing) existing.remove();

    const notif = document.createElement("div");
    notif.className = `notification ${type}`;
    notif.textContent = message;
    this.shadowRoot.appendChild(notif);

    setTimeout(() => notif.remove(), 5000);
  }
}

customElements.define("lovelace-ai-panel", LovelaceAIPanel);
