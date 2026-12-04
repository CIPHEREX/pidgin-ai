const $ = (id) => document.getElementById(id);
const form = $("chatForm"), input = $("messageInput"), messagesEl = $("messages");
const welcome = $("welcome"), sendButton = $("sendButton"), toast = $("toast");
const STORAGE_KEY = "pidgin-ai-chat-v1";
let messages = [];
let busy = false;

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 2300);
}
function save() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(messages.slice(-20))); }
  catch { showToast("Could not save chat in this browser."); }
}
function load() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    if (Array.isArray(saved)) messages = saved.filter(m => m && ["user","assistant"].includes(m.role) && typeof m.content === "string").slice(-20);
  } catch { messages = []; }
}
function render() {
  welcome.hidden = messages.length > 0;
  messagesEl.replaceChildren();
  for (const message of messages) {
    const article = document.createElement("article");
    article.className = `message ${message.role}`;
    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = message.role === "user" ? "Y" : "P";
    const body = document.createElement("div");
    body.className = "message-body";
    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = message.role === "user" ? "You" : "PIDGIN AI";
    const content = document.createElement("div");
    content.className = "message-text";
    content.textContent = message.content;
    body.append(label, content);
    if (message.role === "assistant") {
      const actions = document.createElement("div");
      actions.className = "message-actions";
      const copy = document.createElement("button");
      copy.className = "copy-button";
      copy.textContent = "Copy response";
      copy.addEventListener("click", async () => {
        try { await navigator.clipboard.writeText(message.content); showToast("Copied."); }
        catch { showToast("Copy is unavailable in this browser."); }
      });
      actions.append(copy); body.append(actions);
    }
    article.append(avatar, body);
    messagesEl.append(article);
  }
  messagesEl.scrollIntoView({block:"end", behavior:"smooth"});
}
function setBusy(value) {
  busy = value;
  sendButton.disabled = value;
  input.disabled = value;
  sendButton.textContent = value ? "…" : "↑";
}
async function sendMessage(text) {
  const content = text.trim();
  if (!content || busy) return;
  messages.push({role:"user", content});
  messages = messages.slice(-20);
  save(); render(); input.value = ""; input.style.height = "auto"; setBusy(true);
  const typing = document.createElement("div");
  typing.className = "typing"; typing.textContent = "PIDGIN AI dey think...";
  messagesEl.append(typing);
  try {
    const response = await fetch("/api/chat", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({messages})
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || `Request failed (${response.status}).`);
    if (typeof data.reply !== "string" || !data.reply.trim()) throw new Error("The server returned an invalid response.");
    messages.push({role:"assistant", content:data.reply.trim()});
    messages = messages.slice(-20); save();
  } catch (error) {
    messages.push({role:"assistant", content:`I couldn't complete that request: ${error.message}`});
  } finally {
    setBusy(false); render(); input.focus();
  }
}
form.addEventListener("submit", event => { event.preventDefault(); sendMessage(input.value); });
input.addEventListener("input", () => { input.style.height = "auto"; input.style.height = `${Math.min(input.scrollHeight,180)}px`; });
input.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); form.requestSubmit(); }
});
$("newChat").addEventListener("click", () => { messages=[]; save(); render(); input.focus(); $("sidebar").classList.remove("open"); });
$("clearChat").addEventListener("click", () => {
  if (confirm("Clear this conversation from this browser?")) { messages=[]; save(); render(); showToast("Conversation cleared."); }
});
$("themeToggle").addEventListener("click", () => {
  document.body.classList.toggle("light");
  localStorage.setItem("pidgin-ai-theme", document.body.classList.contains("light") ? "light" : "dark");
});
$("menuToggle").addEventListener("click", () => $("sidebar").classList.toggle("open"));
document.querySelectorAll(".suggestion").forEach(button => button.addEventListener("click", () => sendMessage(button.textContent)));
if (localStorage.getItem("pidgin-ai-theme") === "light") document.body.classList.add("light");
load(); render();
