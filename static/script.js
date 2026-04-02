/**
 * script.js — LinguaAI Frontend Logic
 * Handles user input, API calls to Flask /translate, and result rendering.
 * No external dependencies — pure vanilla JS.
 */

/* ── DOM references ──────────────────────────────────────────────────────── */
const inputText      = document.getElementById("inputText");
const charCount      = document.getElementById("charCount");
const translateBtn   = document.getElementById("translateBtn");
const clearBtn       = document.getElementById("clearBtn");
const resultsSection = document.getElementById("results");
const errorBanner    = document.getElementById("errorBanner");
const errorMessage   = document.getElementById("errorMessage");
const dismissError   = document.getElementById("dismissError");
const pills          = document.querySelectorAll(".pill");

// NLP stats
const cleanedTextEl    = document.getElementById("cleanedText");
const wordCountEl      = document.getElementById("wordCount");
const sentenceCountEl  = document.getElementById("sentenceCount");
const elapsedMsEl      = document.getElementById("elapsedMs");
const tokensWrap       = document.getElementById("tokensWrap");

// Translation outputs
const transDictEl      = document.getElementById("trans-dict");
const transNeuralEl    = document.getElementById("trans-neural");
const transGoogleEl    = document.getElementById("trans-google");

/* ── Character counter ───────────────────────────────────────────────────── */
inputText.addEventListener("input", () => {
  charCount.textContent = inputText.value.length;
});

/* ── Example pills ───────────────────────────────────────────────────────── */
pills.forEach(pill => {
  pill.addEventListener("click", () => {
    inputText.value = pill.dataset.text;
    charCount.textContent = inputText.value.length;
    inputText.focus();
  });
});

/* ── Clear button ────────────────────────────────────────────────────────── */
clearBtn.addEventListener("click", () => {
  inputText.value = "";
  charCount.textContent = 0;
  hideResults();
  hideError();
  inputText.focus();
});

/* ── Dismiss error ───────────────────────────────────────────────────────── */
dismissError.addEventListener("click", hideError);

/* ── Translate on Enter (Ctrl/Cmd + Enter) ───────────────────────────────── */
inputText.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    e.preventDefault();
    handleTranslate();
  }
});

/* ── Translate button ────────────────────────────────────────────────────── */
translateBtn.addEventListener("click", handleTranslate);

/* ── Copy buttons ────────────────────────────────────────────────────────── */
document.querySelectorAll(".copy-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    const targetId   = btn.dataset.target;
    const targetEl   = document.getElementById(targetId);
    const textToCopy = targetEl?.textContent?.trim();

    if (!textToCopy || textToCopy === "—") return;

    navigator.clipboard.writeText(textToCopy)
      .then(() => {
        btn.textContent = "✓";
        btn.classList.add("copied");
        setTimeout(() => {
          btn.textContent = "⎘";
          btn.classList.remove("copied");
        }, 1800);
      })
      .catch(() => {
        // Fallback for older browsers
        const ta = document.createElement("textarea");
        ta.value = textToCopy;
        ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      });
  });
});

/* ── Main translate handler ──────────────────────────────────────────────── */
async function handleTranslate() {
  const text = inputText.value.trim();

  // ── Validate ──────────────────────────────────────────────────────────
  if (!text) {
    showError("Please enter some English text before translating.");
    inputText.focus();
    return;
  }
  if (text.length > 2000) {
    showError("Input is too long. Please keep it under 2000 characters.");
    return;
  }

  hideError();
  setLoading(true);

  try {
    // ── API call ───────────────────────────────────────────────────────
    const response = await fetch("/translate", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ text }),
    });

    const data = await response.json();

    if (!response.ok) {
      // Flask returned a 4xx / 5xx with an error field
      throw new Error(data.error || `Server error: ${response.status}`);
    }

    // ── Render results ─────────────────────────────────────────────────
    renderResults(data);

  } catch (err) {
    if (err.name === "TypeError") {
      // Network / CORS / server-down error
      showError("Could not reach the server. Make sure Flask is running on port 5000.");
    } else {
      showError(err.message);
    }
    console.error("[LinguaAI] Translation error:", err);
  } finally {
    setLoading(false);
  }
}

/* ── Render results into the DOM ─────────────────────────────────────────── */
function renderResults(data) {
  // NLP stats
  hideError();
  cleanedTextEl.textContent   = data.cleaned   || "—";
  wordCountEl.textContent     = data.word_count ?? "—";
  sentenceCountEl.textContent = data.sentence_count ?? "—";
  elapsedMsEl.textContent     = data.elapsed_ms != null ? `${data.elapsed_ms} ms` : "—";

  // Tokens
  tokensWrap.innerHTML = "";
  if (Array.isArray(data.tokens) && data.tokens.length > 0) {
    data.tokens.forEach(tok => {
      const span = document.createElement("span");
      span.className   = "token";
      span.textContent = tok;
      tokensWrap.appendChild(span);
    });
  } else {
    tokensWrap.innerHTML = '<span style="color:var(--muted);font-size:.8rem">No tokens</span>';
  }

  // Translations
  const t = data.translations || {};
  setTranslation(transDictEl,   t["Dictionary"]);
  setTranslation(transNeuralEl, t["Neural"]);
  setTranslation(transGoogleEl, t["Google"]);

  // Show the results section with animation
  showResults();
}

/**
 * Set translation text; applies error / empty styles as needed.
 */
function setTranslation(el, text) {
  if (!text || text === "—") {
    el.textContent = "—";
    el.className = "trans-output empty";
    return;
  }
  if (text.startsWith("[Error") || text.startsWith("[Unavailable")) {
    el.textContent = text;
    el.className = "trans-output error-text";
    return;
  }
  el.textContent = text;
  el.className = "trans-output";
}

/* ── UI state helpers ────────────────────────────────────────────────────── */
function setLoading(isLoading) {
  const btnText    = translateBtn.querySelector(".btn-text");
  const btnSpinner = translateBtn.querySelector(".btn-spinner");

  translateBtn.disabled = isLoading;

  if (isLoading) {
    btnText.hidden    = true;
    btnSpinner.hidden = false;
  } else {
    btnText.hidden    = false;
    btnSpinner.hidden = true;
  }
}

function showResults() {
  resultsSection.hidden = false;
  // Re-trigger animation
  resultsSection.classList.remove("results");
  void resultsSection.offsetWidth;          // reflow
  resultsSection.classList.add("results");
  resultsSection.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function hideResults() {
  resultsSection.hidden = true;
}

function showError(msg) {
  errorMessage.textContent = msg;
  errorBanner.style.display = "block";
}

function hideError() {
  errorBanner.style.display = "none";
}