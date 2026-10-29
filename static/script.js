/**
 * Teams AI Reply Assistant - Frontend Behavior
 * --------------------------------------------
 * Handles user input, sends requests to the /api/suggest endpoint on demand,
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

// Flag to prevent duplicate concurrent requests
let isGenerating = false;

/**
 * Sets status message and visual styling.
 */
function setStatus(message, type = "normal") {
  statusEl.textContent = message;
  statusEl.className = `status ${type}`.trim();
}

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

  // Validate response format
  if (!data || !Array.isArray(data.suggestions) || data.suggestions.length !== 3) {
    setStatus("Unable to generate replies right now. Invalid response from server.", "error");
    return;
  }

  intentEl.textContent = `Intent: ${data.detected_intent || "Detected"} · Draft status: ${data.detected_draft_status || "Standard"}`;

  data.suggestions.forEach((item, i) => {
    // Skip empty or malformed replies
    if (!item || !item.reply || typeof item.reply !== "string" || !item.reply.trim()) {
      return;
    }

    const card = document.createElement("article");
    card.className = "option";

    const head = document.createElement("div");
    head.className = "optionhead";

    const title = makeText("h3", `Option ${i + 1} · ${item.label}`);
    const copy = makeText("button", "Copy reply");
    copy.className = "secondary";
    copy.type = "button";

    // Clipboard copy interaction
    copy.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(item.reply);
        copy.textContent = "Copied";
        copy.classList.add("copied");
        setStatus(`Copied ${item.label} reply to clipboard.`, "success");
        setTimeout(() => {
          copy.textContent = "Copy reply";
          copy.classList.remove("copied");
        }, 1500);
      } catch {
        statusEl.textContent = "Clipboard unavailable; select and copy the reply manually.";
        statusEl.className = "status error";
      }
    });

    head.append(title, copy);
    card.append(head, makeText("p", item.reply));
    optionsEl.append(card);
  });
}

/**
 * Sends request to backend to generate suggestions on explicit user click.
 */
async function generate() {
  // Prevent duplicate concurrent requests
  if (isGenerating) return;

  const incoming = incomingEl.value.trim();
  const draft = draftEl.value.trim();

  // Validate user inputs before sending network request
  if (!incoming) {
    setStatus("Please enter the incoming message.", "error");
    incomingEl.focus();
    return;
  }
  if (!draft) {
    setStatus("Please enter your draft reply.", "error");
    draftEl.focus();
    return;
  }

  // Update UI to loading state
  isGenerating = true;
  button.disabled = true;
  button.textContent = "Generating replies…";
  setStatus("Generating 3 replies with Gemini AI…", "loading");

  try {
    const headers = { "Content-Type": "application/json" };
    const savedKey = localStorage.getItem("teams_assistant_access_key");
    if (savedKey) {
      headers["X-Access-Key"] = savedKey;
    }

    const res = await fetch("/api/suggest", {
      method: "POST",
      headers,
      body: JSON.stringify({
        incoming_message: incoming,
        draft_message: draft,
        context: contextEl.value.trim(),
        tone: toneEl.value,
      }),
    });

    const data = await res.json().catch(() => null);

    if (!res.ok) {
      if (res.status === 401) {
        localStorage.removeItem("teams_assistant_access_key");
        const enteredKey = prompt("This instance is protected. Please enter the Access Key:");
        if (enteredKey && enteredKey.trim()) {
          localStorage.setItem("teams_assistant_access_key", enteredKey.trim());
          setStatus("Access key saved. Please click 'Generate replies' again.", "normal");
          return;
        }
        throw new Error("Unauthorized: Invalid or missing access key.");
      }

      let friendlyError = "Unable to generate replies right now. Please try again.";
      if (res.status === 429) {
        friendlyError = "The AI service is busy. Please wait before trying again.";
      } else if (res.status === 504) {
        friendlyError = "The AI request took too long. Please try again.";
      } else if (data && typeof data.detail === "string" && data.detail.trim()) {
        friendlyError = data.detail;
      }
      throw new Error(friendlyError);
    }

    render(data);
    setStatus("Suggestions ready! Review and copy your favorite reply.", "success");
  } catch (e) {
    let message = e.message;
    if (e.name === "TypeError" || message === "Failed to fetch") {
      message = "Unable to connect to the server. Please try again.";
    }
    statusEl.textContent = e.message;
    statusEl.className = "status error";
  } finally {
    // Restore button state
    isGenerating = false;
    button.disabled = false;
    button.textContent = "Generate replies";
  }
}

// Generate ONLY when the user explicitly clicks the button
button.addEventListener("click", generate);
