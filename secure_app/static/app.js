"use strict";
let csrf = document.querySelector('meta[name="csrf-token"]').content;
const byId = id => document.getElementById(id);
async function api(path, data) {
  const response = await fetch(path, {method: data === undefined ? "GET" : "POST", credentials: "same-origin",
    headers: {"Content-Type": "application/json", "X-CSRF-Token": csrf},
    body: data === undefined ? undefined : JSON.stringify(data)});
  const body = await response.json();
  if (!response.ok) throw new Error(`${response.status}: ${body.error} (request ${body.request_id})`);
  return body;
}
async function refresh() {
  const state = await api("/api/status");
  byId("identity").textContent = `Signed in as ${state.role} · ${state.mode} mode`;
  byId("controls").replaceChildren(...state.controls.map(text => {
    const li = document.createElement("li"); li.textContent = text; return li;
  }));
  const record = await api("/api/record");
  byId("record").textContent = `#${record.id} · ${record.title} · ${record.status}`;
}
function bind(form, target, action) {
  byId(form).addEventListener("submit", async event => {
    event.preventDefault();
    const button = event.submitter; button.disabled = true;
    try { await action(); } catch (error) { byId(target).textContent = error.message; }
    finally { button.disabled = false; }
  });
}
bind("login-form", "identity", async () => {
  const credentials = {username: byId("username").value, password: byId("password").value};
  byId("password").value = "";
  const result = await api("/api/login", credentials); csrf = result.csrf; await refresh();
});
bind("chat-form", "response", async () => {
  byId("sources").textContent = "";
  const result = await api("/api/chat", {topic: byId("topic").value, question: byId("question").value});
  byId("response").textContent = result.answer;
  byId("sources").textContent = `Mode: ${result.mode} · Sources: ${result.sources.join(", ") || "none"}. ${result.notice || ""}`;
});
bind("record-form", "record-result", async () => {
  const result = await api("/api/record/status", {status: byId("record-status").value, confirm: byId("confirm").checked});
  byId("record-result").textContent = `Confirmed: status changed to ${result.status}.`;
  byId("record").textContent = `#${result.id} · ${result.title} · ${result.status}`;
  byId("confirm").checked = false;
});
byId("logout").addEventListener("click", async () => {
  try { await api("/api/logout", {}); location.reload(); }
  catch (error) { byId("identity").textContent = error.message; }
});
