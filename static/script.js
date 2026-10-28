/**
 * Teams AI Reply Assistant - Frontend Behavior
 * --------------------------------------------
 * Handles user input, sends requests to the /api/suggest endpoint,
 * renders reply cards, and supports copying replies to the clipboard.
 */

// DOM Elements
const incomingEl = document.getElementById("incoming");
const draftEl = document.getElementById("draft");
const contextEl = document.getElementById("context");
const toneEl = document.getElementById("tone");
const statusEl = document.getElementById("status");
const optionsEl = document.getElementById("options");
const intentEl = document.getElementById("intent");
const button = document.getElementById("generate");

let timer = null;
let requestId = 0;

/**
 * Helper to create an element with text content.
 */
function makeText(tag, text) {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
}

/**
 * Renders the reply suggestions returned by the API.
 */
function render(data) {
  optionsEl.replaceChildren();
  intentEl.textContent = `Intent: ${data.detected_intent} · Draft classification: ${data.detected_draft_status}`;

  data.suggestions.forEach((item, i) => {
    const card = document.createElement("article");
    card.className = "option";

    const head = document.createElement("div");
    head.className = "optionhead";

    const title = makeText("h3", `Option ${i + 1} · ${item.label}`);
    const copy = makeText("button", "Copy reply");
    copy.className = "secondary";

    // Clipboard copy interaction
    copy.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(item.reply);
        copy.textContent = "Copied";
        setTimeout(() => (copy.textContent = "Copy reply"), 1200);
      } catch {
        statusEl.textContent = "Clipboard unavailable; select and copy the reply manually.";
      }
    });

    head.append(title, copy);
    card.append(head, makeText("p", item.reply));
    optionsEl.append(card);
  });
}

/**
 * Sends request to backend to generate suggestions.
 */
async function generate() {
  const incoming = incomingEl.value.trim();
  const draft = draftEl.value.trim();
  const id = ++requestId;

  if (!incoming || !draft) {
    statusEl.textContent = "Please enter both the incoming message and your draft.";
    return;
  }

  button.disabled = true;
  statusEl.textContent = "Analyzing both messages…";

  try {
    const res = await fetch("/api/suggest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        incoming_message: incoming,
        draft_message: draft,
        context: contextEl.value.trim(),
        tone: toneEl.value,
      }),
    });

    const data = await res.json();
    if (id !== requestId) return;

    if (!res.ok) {
      throw new Error(data.detail || "Request failed");
    }

    render(data);
    statusEl.textContent = "Suggestions updated. Review before sending.";
  } catch (e) {
    if (id === requestId) {
      statusEl.textContent = e.message;
    }
  } finally {
    if (id === requestId) {
      button.disabled = false;
    }
  }
}

/**
 * Debounce auto-generation on typing pauses (450ms).
 */
function schedule() {
  clearTimeout(timer);
  timer = setTimeout(generate, 450);
}

// Event Listeners
incomingEl.addEventListener("input", schedule);
draftEl.addEventListener("input", schedule);
contextEl.addEventListener("input", schedule);
toneEl.addEventListener("change", schedule);
button.addEventListener("click", generate);

// Initial run on page load
generate();
