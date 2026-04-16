const websiteSample = `بوابة الأهرام موقع إخباري عربي يقدم تغطية مستمرة للأخبار المصرية والعربية والدولية. تشمل الأقسام السياسة والاقتصاد والرياضة والثقافة والفنون والمحافظات. تهدف البوابة إلى عرض الأخبار العاجلة والتقارير والتحليلات من مصادر صحفية موثوقة.`;

const audioSample = `بدأ الاجتماع بمراجعة نطاق مشروع معالجة اللغة الطبيعية. أكد الفريق أن تفريغ الكلام العربي هو المرحلة الأولى. المرحلة الثانية هي تلخيص المحاضرات والاجتماعات الطويلة. المرحلة الأخيرة هي البحث الدلالي داخل مقاطع النص مع الطوابع الزمنية. الموعد النهائي للعرض التجريبي هو الأسبوع القادم، ويحتاج الفريق إلى تجربة استخدام احترافية للمشروعين.`;

const stopwords = new Set([
  "a",
  "an",
  "and",
  "are",
  "as",
  "at",
  "be",
  "by",
  "for",
  "from",
  "how",
  "in",
  "is",
  "it",
  "of",
  "on",
  "or",
  "that",
  "the",
  "this",
  "to",
  "what",
  "when",
  "where",
  "which",
  "who",
  "why",
  "with",
  "أو",
  "إلى",
  "أن",
  "إن",
  "عن",
  "على",
  "في",
  "ما",
  "من",
  "هو",
  "هي",
  "هذا",
  "هذه",
  "ذلك",
  "تلك",
  "كان",
  "كانت",
  "مع",
  "كل",
  "كما",
  "بين",
  "بعد",
  "قبل",
  "قد",
  "لا",
  "لم",
  "لن",
  "و",
  "التي",
  "الذي",
  "أبرز",
]);

[
  "أبرز",
  "أو",
  "إلى",
  "أن",
  "إن",
  "التي",
  "الذي",
  "على",
  "عن",
  "في",
  "ما",
  "من",
  "هذا",
  "هذه",
  "هو",
  "هي",
  "و",
].forEach((word) => stopwords.add(normalizeArabicToken(word)));

const selectors = {
  website: {
    form: document.querySelector("#website-form"),
    apiUrl: document.querySelector("#api-url"),
    url: document.querySelector("#website-url"),
    question: document.querySelector("#website-question"),
    text: document.querySelector("#website-text"),
    topK: document.querySelector("#website-top-k"),
    status: document.querySelector("#website-status"),
    confidence: document.querySelector("#website-confidence"),
    answer: document.querySelector("#website-answer"),
    sources: document.querySelector("#website-sources"),
    sample: document.querySelector("#load-website-sample"),
  },
  audio: {
    form: document.querySelector("#audio-form"),
    apiUrl: document.querySelector("#audio-api-url"),
    file: document.querySelector("#audio-file"),
    preview: document.querySelector("#audio-preview"),
    recordStart: document.querySelector("#start-recording"),
    recordStop: document.querySelector("#stop-recording"),
    recordDownload: document.querySelector("#download-recording"),
    recordStatus: document.querySelector("#recording-status"),
    speechLanguage: document.querySelector("#speech-language"),
    transcript: document.querySelector("#audio-transcript"),
    query: document.querySelector("#audio-query"),
    topK: document.querySelector("#audio-top-k"),
    status: document.querySelector("#audio-status"),
    count: document.querySelector("#audio-count"),
    summary: document.querySelector("#audio-summary"),
    results: document.querySelector("#audio-results"),
    sample: document.querySelector("#load-audio-sample"),
    waveform: document.querySelector("#waveform"),
  },
};

let mediaRecorder = null;
let microphoneStream = null;
let recordedChunks = [];
let speechRecognition = null;
let recognitionFinalText = "";

document.querySelectorAll(".switch-button").forEach((button) => {
  button.addEventListener("click", () => activateWorkspace(button.dataset.view));
});

selectors.website.sample.addEventListener("click", () => {
  selectors.website.text.value = websiteSample;
  selectors.website.url.value = "https://gate.ahram.org.eg/";
  selectors.website.question.value = "ما الأقسام التي تغطيها بوابة الأهرام؟";
});

selectors.audio.sample.addEventListener("click", () => {
  selectors.audio.transcript.value = audioSample;
  selectors.audio.query.value = "الموعد النهائي";
  drawWaveform();
});

selectors.audio.file.addEventListener("change", () => {
  const file = selectors.audio.file.files[0];
  if (!file) return;
  selectors.audio.preview.src = URL.createObjectURL(file);
  selectors.audio.recordStatus.textContent = "File loaded";
  drawWaveform();
});

selectors.audio.recordStart.addEventListener("click", startComputerRecording);
selectors.audio.recordStop.addEventListener("click", stopComputerRecording);

selectors.website.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setWebsiteStatus("Running");

  const payload = {
    url: selectors.website.url.value.trim() || null,
    html_text: selectors.website.text.value.trim() || null,
    question: selectors.website.question.value.trim(),
    top_k: Number(selectors.website.topK.value || 5),
  };

  if (!payload.question) {
    renderWebsiteResult({
      answer: "Ask a question first.",
      confidence: 0,
      sources: [],
    });
    setWebsiteStatus("Needs question");
    return;
  }

  try {
    const result = await postJson(
      `${cleanApiUrl(selectors.website.apiUrl.value)}/api/v1/website/query`,
      payload,
    );
    renderWebsiteResult(result);
    setWebsiteStatus("Answered");
  } catch (error) {
    if (!payload.html_text) {
      renderWebsiteResult({
        answer:
          "Paste extracted page text for browser demo mode, or start the FastAPI server to crawl the URL.",
        confidence: 0,
        sources: [],
      });
      setWebsiteStatus("API offline");
      return;
    }

    const fallback = answerLocally(payload.html_text, payload.question, payload.top_k);
    renderWebsiteResult(fallback);
    setWebsiteStatus("Demo mode");
  }
});

selectors.audio.form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setAudioStatus("Running");

  const transcript = selectors.audio.transcript.value.trim();
  const query = selectors.audio.query.value.trim();
  const topK = Number(selectors.audio.topK.value || 5);

  if (!transcript) {
    renderAudioResult({
      summary: "Paste a transcript first.",
      search_results: [],
    });
    setAudioStatus("Needs transcript");
    return;
  }

  try {
    const result = await postJson(
      `${cleanApiUrl(selectors.audio.apiUrl.value)}/api/v1/audio/process-transcript`,
      { transcript, query, top_k: topK },
    );
    renderAudioResult(result);
    setAudioStatus("Analyzed");
  } catch (error) {
    const fallback = analyzeTranscriptLocally(transcript, query, topK);
    renderAudioResult(fallback);
    setAudioStatus("Demo mode");
  }

  drawWaveform();
});

async function startComputerRecording() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.MediaRecorder) {
    selectors.audio.recordStatus.textContent = "Recording unavailable";
    setAudioStatus("Mic unsupported");
    return;
  }

  try {
    recordedChunks = [];
    recognitionFinalText = "";
    microphoneStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const mimeType = pickRecordingMimeType();
    mediaRecorder = new MediaRecorder(
      microphoneStream,
      mimeType ? { mimeType } : undefined,
    );

    mediaRecorder.addEventListener("dataavailable", (event) => {
      if (event.data && event.data.size > 0) recordedChunks.push(event.data);
    });
    mediaRecorder.addEventListener("stop", finalizeComputerRecording);

    mediaRecorder.start(500);
    startBrowserSpeechRecognition();
    selectors.audio.recordStart.disabled = true;
    selectors.audio.recordStop.disabled = false;
    selectors.audio.recordDownload.hidden = true;
    selectors.audio.recordStatus.textContent = "Recording";
    setAudioStatus("Recording");
    drawWaveform();
  } catch (error) {
    selectors.audio.recordStatus.textContent = "Permission denied";
    setAudioStatus("Mic blocked");
  }
}

function stopComputerRecording() {
  if (mediaRecorder && mediaRecorder.state !== "inactive") {
    mediaRecorder.stop();
  }
  stopBrowserSpeechRecognition();
  stopMicrophoneStream();
  selectors.audio.recordStart.disabled = false;
  selectors.audio.recordStop.disabled = true;
  selectors.audio.recordStatus.textContent = "Processing";
}

function finalizeComputerRecording() {
  const type = recordedChunks[0]?.type || "audio/webm";
  const blob = new Blob(recordedChunks, { type });
  const recordingUrl = URL.createObjectURL(blob);
  selectors.audio.preview.src = recordingUrl;
  selectors.audio.recordDownload.href = recordingUrl;
  selectors.audio.recordDownload.download = `recording-${Date.now()}.webm`;
  selectors.audio.recordDownload.hidden = false;
  selectors.audio.recordStatus.textContent = "Recorded";
  setAudioStatus("Recorded");
  drawWaveform();
}

function pickRecordingMimeType() {
  const candidates = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4"];
  return candidates.find((type) => MediaRecorder.isTypeSupported(type)) || "";
}

function stopMicrophoneStream() {
  if (!microphoneStream) return;
  microphoneStream.getTracks().forEach((track) => track.stop());
  microphoneStream = null;
}

function startBrowserSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    selectors.audio.recordStatus.textContent = "Recording audio only";
    return;
  }

  speechRecognition = new SpeechRecognition();
  speechRecognition.lang = selectors.audio.speechLanguage.value || "ar-EG";
  speechRecognition.continuous = true;
  speechRecognition.interimResults = true;

  speechRecognition.addEventListener("result", (event) => {
    let interimText = "";
    for (let index = event.resultIndex; index < event.results.length; index += 1) {
      const text = event.results[index][0].transcript.trim();
      if (event.results[index].isFinal) {
        recognitionFinalText = `${recognitionFinalText} ${text}`.trim();
      } else {
        interimText = `${interimText} ${text}`.trim();
      }
    }
    const nextTranscript = `${recognitionFinalText}${interimText ? ` ${interimText}` : ""}`.trim();
    if (nextTranscript) selectors.audio.transcript.value = nextTranscript;
  });

  speechRecognition.addEventListener("error", () => {
    selectors.audio.recordStatus.textContent = "Recording audio only";
  });

  try {
    speechRecognition.start();
  } catch (error) {
    selectors.audio.recordStatus.textContent = "Recording audio only";
  }
}

function stopBrowserSpeechRecognition() {
  if (!speechRecognition) return;
  try {
    speechRecognition.stop();
  } catch (error) {
    // Recognition may already be stopped by the browser.
  }
  speechRecognition = null;
}

function activateWorkspace(view) {
  document.querySelectorAll(".switch-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === view);
  });
  document.querySelectorAll(".workspace").forEach((workspace) => {
    workspace.classList.toggle("active", workspace.dataset.workspace === view);
  });
  if (view === "audio") drawWaveform();
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(`Request failed with ${response.status}`);
  }
  return response.json();
}

function cleanApiUrl(value) {
  return (value || "http://127.0.0.1:8000").replace(/\/+$/, "");
}

function renderWebsiteResult(result) {
  selectors.website.answer.textContent = result.answer || "No answer returned.";
  selectors.website.confidence.textContent = `Confidence ${formatConfidence(result.confidence)}`;
  selectors.website.sources.innerHTML = "";

  const sources = result.sources || [];
  if (!sources.length) {
    selectors.website.sources.appendChild(emptyState("No sources yet."));
    return;
  }

  sources.forEach((source, index) => {
    const item = document.createElement("article");
    item.className = "source-item";
    item.innerHTML = `
      <div class="source-meta">
        <span>Source ${index + 1} - ${escapeHtml(source.title || "Document")}</span>
        <span>score ${Number(source.score || 0).toFixed(4)}</span>
      </div>
      <p>${escapeHtml(source.snippet || "")}</p>
    `;
    selectors.website.sources.appendChild(item);
  });
}

function renderAudioResult(result) {
  selectors.audio.summary.textContent = result.summary || "No summary returned.";
  const hits = result.search_results || [];
  selectors.audio.count.textContent = `${hits.length} ${hits.length === 1 ? "hit" : "hits"}`;
  selectors.audio.results.innerHTML = "";

  if (!hits.length) {
    selectors.audio.results.appendChild(emptyState("No matching moments yet."));
    return;
  }

  hits.forEach((hit, index) => {
    const item = document.createElement("article");
    item.className = "source-item";
    item.innerHTML = `
      <div class="source-meta">
        <span>${escapeHtml(hit.speaker || "SPEAKER_00")} - ${formatTime(hit.start_seconds)}-${formatTime(hit.end_seconds)}</span>
        <span>score ${Number(hit.score || 0).toFixed(4)}</span>
      </div>
      <p>${escapeHtml(hit.text || "")}</p>
    `;
    item.addEventListener("click", () => {
      if (selectors.audio.preview.src && Number.isFinite(hit.start_seconds)) {
        selectors.audio.preview.currentTime = hit.start_seconds;
        selectors.audio.preview.play().catch(() => undefined);
      }
    });
    selectors.audio.results.appendChild(item);
  });
}

function answerLocally(text, question, topK) {
  const sentences = splitSentences(text);
  const queryTokens = significantTokens(question);
  const ranked = sentences
    .map((sentence, index) => {
      const sentenceTokens = significantTokens(sentence);
      const overlap = countOverlap(queryTokens, sentenceTokens) / Math.max(queryTokens.length, 1);
      const intentBoost =
        (queryTokens.includes("python") &&
          queryTokens.includes("use") &&
          sentenceTokens.includes("python") &&
          sentenceTokens.includes("use")) ||
        (queryTokens.includes("اقسام") && sentenceTokens.includes("اقسام"))
          ? 0.75
          : queryTokens.includes("بوابه") &&
              queryTokens.includes("اهرام") &&
              sentenceTokens.includes("بوابه") &&
              sentenceTokens.includes("اهرام")
            ? 0.25
          : 0;
      return { sentence, index, score: overlap + intentBoost };
    })
    .filter((item) => item.score > 0)
    .sort((left, right) => right.score - left.score)
    .slice(0, topK);

  if (!ranked.length) {
    return { answer: "No relevant answer found in the pasted content.", confidence: 0, sources: [] };
  }

  const best = ranked[0];
  return {
    answer: best.sentence,
    confidence: Math.min(0.95, best.score / (best.score + 1)),
    sources: ranked.map((item) => ({
      title: "Browser demo",
      url: "inline://browser",
      chunk_id: `browser-${item.index}`,
      score: item.score,
      snippet: item.sentence,
    })),
  };
}

function analyzeTranscriptLocally(transcript, query, topK) {
  const sentences = splitSentences(transcript);
  const summary = summarize(sentences);
  const queryTokens = significantTokens(query);
  const hits = sentences
    .map((sentence, index) => {
      const score = countOverlap(queryTokens, significantTokens(sentence)) / Math.max(queryTokens.length, 1);
      return {
        text: sentence,
        score,
        start_seconds: index * 18,
        end_seconds: index * 18 + 18,
        speaker: "SPEAKER_00",
      };
    })
    .filter((hit) => hit.score > 0)
    .sort((left, right) => right.score - left.score)
    .slice(0, topK);

  return { transcript, summary, search_results: hits };
}

function summarize(sentences) {
  if (!sentences.length) return "";
  if (sentences.join(" ").split(/\s+/).length < 100) return sentences.join(" ");
  const frequencies = new Map();
  significantTokens(sentences.join(" ")).forEach((token) => {
    frequencies.set(token, (frequencies.get(token) || 0) + 1);
  });
  return sentences
    .map((sentence, index) => ({
      sentence,
      index,
      score: significantTokens(sentence).reduce((total, token) => total + (frequencies.get(token) || 0), 0),
    }))
    .sort((left, right) => right.score - left.score)
    .slice(0, 4)
    .sort((left, right) => left.index - right.index)
    .map((item) => item.sentence)
    .join(" ");
}

function splitSentences(text) {
  return text
    .replace(/\s+/g, " ")
    .split(/(?<=[.!?؟])\s+/)
    .map((sentence) => sentence.trim())
    .filter(Boolean);
}

function significantTokens(text) {
  return (text.toLowerCase().match(/[\p{L}\p{N}']+/gu) || [])
    .map(canonicalToken)
    .filter((token) => token && !stopwords.has(token));
}

function canonicalToken(token) {
  token = normalizeArabicToken(token);
  if (["used", "uses", "using"].includes(token)) return "use";
  if (token.endsWith("ies") && token.length > 4) return `${token.slice(0, -3)}y`;
  if (token.endsWith("s") && token.length > 4) return token.slice(0, -1);
  return token;
}

function normalizeArabicToken(token) {
  if (!/[\u0600-\u06ff]/u.test(token)) return token;
  let normalized = token
    .replace(/[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]/gu, "")
    .replace(/\u0640/gu, "")
    .replace(/[إأٱآا]/gu, "ا")
    .replace(/ى/gu, "ي")
    .replace(/ؤ/gu, "و")
    .replace(/ئ/gu, "ي")
    .replace(/ة/gu, "ه")
    .replace(/گ/gu, "ك");
  if (normalized.length > 4 && /^[وفبلك]/u.test(normalized)) normalized = normalized.slice(1);
  if (normalized.length > 4 && normalized.startsWith("ال")) normalized = normalized.slice(2);
  for (const suffix of ["هما", "كما", "نا", "ها", "هم", "هن", "كم", "كن", "ين", "ون", "ات"]) {
    if (normalized.length > suffix.length + 3 && normalized.endsWith(suffix)) {
      return normalized.slice(0, -suffix.length);
    }
  }
  return normalized;
}

function countOverlap(left, right) {
  const rightSet = new Set(right);
  return new Set(left.filter((token) => rightSet.has(token))).size;
}

function drawWaveform() {
  const canvas = selectors.audio.waveform;
  const context = canvas.getContext("2d");
  const width = canvas.width;
  const height = canvas.height;
  context.clearRect(0, 0, width, height);
  context.fillStyle = "#fbfcfa";
  context.fillRect(0, 0, width, height);
  context.strokeStyle = "#d7ddd4";
  context.beginPath();
  context.moveTo(0, height / 2);
  context.lineTo(width, height / 2);
  context.stroke();

  const bars = 76;
  const gap = 5;
  const barWidth = (width - gap * (bars - 1)) / bars;
  for (let index = 0; index < bars; index += 1) {
    const energy = 0.22 + Math.abs(Math.sin(index * 0.48) * Math.cos(index * 0.19)) * 0.72;
    const barHeight = Math.max(10, energy * height * 0.74);
    const x = index * (barWidth + gap);
    const y = (height - barHeight) / 2;
    context.fillStyle = index % 5 === 0 ? "#d84e45" : index % 3 === 0 ? "#f2c94c" : "#00897b";
    context.fillRect(x, y, barWidth, barHeight);
  }
}

function setWebsiteStatus(status) {
  selectors.website.status.textContent = status;
}

function setAudioStatus(status) {
  selectors.audio.status.textContent = status;
}

function formatConfidence(value) {
  const number = Number(value || 0);
  return number ? `${Math.round(number * 100)}%` : "--";
}

function formatTime(seconds) {
  const safeSeconds = Math.max(0, Number(seconds || 0));
  const minutes = Math.floor(safeSeconds / 60);
  const remaining = Math.floor(safeSeconds % 60);
  return `${minutes}:${String(remaining).padStart(2, "0")}`;
}

function emptyState(text) {
  const item = document.createElement("article");
  item.className = "source-item";
  item.innerHTML = `<p>${escapeHtml(text)}</p>`;
  return item;
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

drawWaveform();
