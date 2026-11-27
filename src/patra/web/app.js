/* Patra front end. No framework, no build, no inline code (strict CSP).
   Every string the person sees is set with textContent, never innerHTML. */
"use strict";

const STRINGS = {
  en: {
    tagline: "Show me the paper. I'll read it out to you.",
    showTitle: "Got a letter, bill or notice you can't read?",
    takePhoto: "Take a photo of the paper",
    fromGallery: "or choose a photo from the gallery",
    trySample: "Or try a sample paper",
    samplesFictional: "Sample papers are made up. They are not from real offices or people.",
    keyNotSet: "Key not set: reading papers needs GEMINI_API_KEY. Copy .env.example to .env, add the key, and restart Patra.",
    listenAgain: "Listen again",
    call1930: "Call 1930, the cyber fraud helpline",
    reportOnline: "Report it at cybercrime.gov.in",
    whatToDo: "What you need to do",
    checkNumbers: "Let's check the numbers",
    checkWhy: "Numbers are where mistakes happen. Hear each one and tell me if it is right.",
    replyTitle: "Want to reply?",
    replyHint: "Tap the button and tell me in your own words. Mixing languages is fine.",
    tapToSpeak: "Tap and speak",
    tapToStop: "Tap when you are done",
    youSaid: "What you said",
    writeLetter: "Write my letter",
    writeAgain: "Write it again",
    copy: "Copy",
    copied: "Copied.",
    sendFamily: "Send on WhatsApp",
    download: "Save as file",
    remindMe: "Remind me before the last date",
    anotherPaper: "Read another paper",
    privacy: "Nothing you show or say is stored. Photos and voice are sent only to read them, then forgotten.",
    builtBy: "Patra is a hackathon prototype. Always confirm important steps with the office itself.",
    reading: "Reading your paper…",
    stillReading: "Still reading. Long papers take a little longer…",
    listening: "Listening…",
    thinking: "Understanding what you said…",
    writing: "Writing your letter…",
    hear: "Hear",
    correct: "Right",
    fix: "Wrong, let me say it",
    sayCorrect: "Tap again when done",
    confirmed: "Checked",
    changed: "Corrected",
    unclear: "Didn't catch that",
    notOnPaper: "I could not find this printed on the paper. Check it carefully.",
    days: "days left",
    day: "day left",
    today: "Last date is today",
    overdue: "Last date has passed",
    stamp_likely_scam: "Fraud?",
    stamp_suspicious: "Check first",
    stamp_no_signs: "No fraud signs",
    micDenied: "I need the microphone to hear you. Please allow it in the browser.",
    errGeneric: "Something went wrong. Please try again.",
    notDocument: "That doesn't look like a paper. Try another photo.",
    untested: "beta",
    refsAdded: "I added these numbers to the letter so they are quoted exactly: ",
    uncheckedWarn: "Some numbers are not checked yet. I'll still write the letter.",
    nothingHeard: "I didn't hear anything. Please try again, a little closer to the phone.",
    remindTitle: "Patra: last date for",
  },
  ta: {
    tagline: "காகிதத்தைக் காட்டுங்கள். நான் படித்துச் சொல்கிறேன்.",
    showTitle: "படிக்க முடியாத கடிதம், பில், அறிவிப்பு ஏதாவது வந்ததா?",
    takePhoto: "காகிதத்தை போட்டோ எடுங்கள்",
    fromGallery: "அல்லது கேலரியில் இருந்து போட்டோ தேர்வு செய்யுங்கள்",
    trySample: "அல்லது ஒரு மாதிரி காகிதத்தை முயற்சி செய்யுங்கள்",
    samplesFictional: "மாதிரி காகிதங்கள் கற்பனையானவை. உண்மையான அலுவலகங்களிலிருந்து வந்தவை அல்ல.",
    listenAgain: "மீண்டும் கேளுங்கள்",
    call1930: "1930 ஐ அழையுங்கள் (சைபர் மோசடி உதவி எண்)",
    reportOnline: "cybercrime.gov.in இல் புகார் செய்யுங்கள்",
    whatToDo: "நீங்கள் செய்ய வேண்டியது",
    checkNumbers: "எண்களைச் சரிபார்ப்போம்",
    checkWhy: "தவறுகள் எண்களில்தான் நடக்கும். ஒவ்வொன்றையும் கேட்டு, சரியா என்று சொல்லுங்கள்.",
    replyTitle: "பதில் அனுப்ப வேண்டுமா?",
    replyHint: "பட்டனைத் தொட்டு, உங்கள் வார்த்தைகளில் சொல்லுங்கள். தமிழும் ஆங்கிலமும் கலந்து பேசலாம்.",
    tapToSpeak: "தொட்டுப் பேசுங்கள்",
    tapToStop: "முடிந்ததும் மீண்டும் தொடுங்கள்",
    youSaid: "நீங்கள் சொன்னது",
    writeLetter: "என் கடிதத்தை எழுது",
    writeAgain: "மீண்டும் எழுது",
    copy: "நகலெடு",
    copied: "நகலெடுக்கப்பட்டது.",
    sendFamily: "WhatsApp இல் அனுப்பு",
    download: "கோப்பாகச் சேமி",
    remindMe: "கடைசி தேதிக்கு முன் நினைவூட்டு",
    anotherPaper: "வேறு காகிதம் படிக்க",
    privacy: "நீங்கள் காட்டுவதும் சொல்வதும் சேமிக்கப்படுவதில்லை. படிக்க மட்டும் அனுப்பப்பட்டு, பிறகு மறக்கப்படும்.",
    builtBy: "Patra ஒரு ஹேக்கத்தான் முன்மாதிரி. முக்கியமான விஷயங்களை அலுவலகத்திடமே உறுதி செய்யுங்கள்.",
    reading: "உங்கள் காகிதத்தைப் படிக்கிறேன்…",
    stillReading: "இன்னும் படிக்கிறேன். நீளமான காகிதம் கொஞ்சம் நேரம் எடுக்கும்…",
    listening: "கேட்கிறேன்…",
    thinking: "நீங்கள் சொன்னதைப் புரிந்துகொள்கிறேன்…",
    writing: "உங்கள் கடிதத்தை எழுதுகிறேன்…",
    hear: "கேள்",
    correct: "சரி",
    fix: "தவறு, நான் சொல்கிறேன்",
    sayCorrect: "முடிந்ததும் தொடுங்கள்",
    confirmed: "சரிபார்த்தது",
    changed: "திருத்தியது",
    unclear: "புரியவில்லை",
    notOnPaper: "இது காகிதத்தில் அச்சிடப்பட்டிருப்பதை என்னால் காண முடியவில்லை. கவனமாகச் சரிபாருங்கள்.",
    days: "நாட்கள் உள்ளன",
    day: "நாள் உள்ளது",
    today: "கடைசி தேதி இன்று",
    overdue: "கடைசி தேதி கடந்துவிட்டது",
    stamp_likely_scam: "மோசடி?",
    stamp_suspicious: "முதலில் சரிபாருங்கள்",
    stamp_no_signs: "மோசடி அறிகுறி இல்லை",
    micDenied: "உங்களைக் கேட்க மைக்ரோஃபோன் வேண்டும். பிரவுசரில் அனுமதி கொடுங்கள்.",
    errGeneric: "ஏதோ தவறு நடந்தது. மீண்டும் முயற்சி செய்யுங்கள்.",
    notDocument: "இது காகிதம் போலத் தெரியவில்லை. வேறு போட்டோ எடுங்கள்.",
    untested: "beta",
    refsAdded: "இந்த எண்கள் சரியாக இருக்க, அவற்றைக் கடிதத்தில் சேர்த்தேன்: ",
    uncheckedWarn: "சில எண்கள் இன்னும் சரிபார்க்கப்படவில்லை. இருந்தாலும் கடிதம் எழுதுகிறேன்.",
    nothingHeard: "எதுவும் கேட்கவில்லை. போனுக்குக் கொஞ்சம் அருகில் பேசி மீண்டும் முயற்சி செய்யுங்கள்.",
    remindTitle: "Patra: கடைசி தேதி",
  },
  hi: {
    tagline: "काग़ज़ दिखाइए। मैं पढ़कर सुनाऊँगा।",
    showTitle: "कोई चिट्ठी, बिल या नोटिस आया है जो पढ़ नहीं पा रहे?",
    takePhoto: "काग़ज़ की फ़ोटो लें",
    fromGallery: "या गैलरी से फ़ोटो चुनें",
    trySample: "या कोई नमूना काग़ज़ आज़माएँ",
    samplesFictional: "नमूना काग़ज़ काल्पनिक हैं। ये किसी असली दफ़्तर या व्यक्ति के नहीं हैं।",
    listenAgain: "फिर से सुनें",
    call1930: "1930 पर फ़ोन करें (साइबर फ़्रॉड हेल्पलाइन)",
    reportOnline: "cybercrime.gov.in पर शिकायत करें",
    whatToDo: "आपको क्या करना है",
    checkNumbers: "चलिए नंबर जाँच लें",
    checkWhy: "ग़लतियाँ नंबरों में ही होती हैं। हर नंबर सुनें और बताएँ कि सही है या नहीं।",
    replyTitle: "जवाब देना है?",
    replyHint: "बटन दबाइए और अपने शब्दों में बताइए। हिंदी-अंग्रेज़ी मिलाकर बोल सकते हैं।",
    tapToSpeak: "दबाइए और बोलिए",
    tapToStop: "बोल चुके हों तो फिर दबाइए",
    youSaid: "आपने क्या कहा",
    writeLetter: "मेरी चिट्ठी लिखो",
    writeAgain: "फिर से लिखो",
    copy: "कॉपी करें",
    copied: "कॉपी हो गया।",
    sendFamily: "WhatsApp पर भेजें",
    download: "फ़ाइल में सेव करें",
    remindMe: "आख़िरी तारीख़ से पहले याद दिलाएँ",
    anotherPaper: "दूसरा काग़ज़ पढ़ें",
    privacy: "आप जो दिखाते या बोलते हैं, वह सेव नहीं होता। सिर्फ़ पढ़ने के लिए भेजा जाता है, फिर भुला दिया जाता है।",
    builtBy: "Patra एक हैकाथॉन प्रोटोटाइप है। ज़रूरी बातें दफ़्तर से ही पक्की करें।",
    reading: "आपका काग़ज़ पढ़ रहा हूँ…",
    stillReading: "अभी पढ़ रहा हूँ। लंबे काग़ज़ में थोड़ा समय लगता है…",
    listening: "सुन रहा हूँ…",
    thinking: "आपकी बात समझ रहा हूँ…",
    writing: "आपकी चिट्ठी लिख रहा हूँ…",
    hear: "सुनें",
    correct: "सही है",
    fix: "ग़लत है, मैं बोलता हूँ",
    sayCorrect: "बोल चुके हों तो दबाइए",
    confirmed: "जाँचा गया",
    changed: "सुधारा गया",
    unclear: "समझ नहीं आया",
    notOnPaper: "यह मुझे काग़ज़ पर छपा नहीं मिला। ध्यान से जाँचें।",
    days: "दिन बचे",
    day: "दिन बचा",
    today: "आख़िरी तारीख़ आज है",
    overdue: "आख़िरी तारीख़ निकल गई",
    stamp_likely_scam: "धोखा?",
    stamp_suspicious: "पहले जाँचें",
    stamp_no_signs: "धोखे के निशान नहीं",
    micDenied: "आपको सुनने के लिए माइक चाहिए। ब्राउज़र में अनुमति दें।",
    errGeneric: "कुछ गड़बड़ हो गई। फिर से कोशिश करें।",
    notDocument: "यह काग़ज़ जैसा नहीं लगता। दूसरी फ़ोटो लें।",
    untested: "beta",
    refsAdded: "ये नंबर सही-सही रहें, इसलिए मैंने इन्हें चिट्ठी में जोड़ा: ",
    uncheckedWarn: "कुछ नंबर अभी जाँचे नहीं गए। फिर भी चिट्ठी लिख रहा हूँ।",
    nothingHeard: "कुछ सुनाई नहीं दिया। फ़ोन के थोड़ा पास बोलकर फिर कोशिश करें।",
    remindTitle: "Patra: आख़िरी तारीख़",
  },
};

const MAX_IMAGE_SIDE = 1800;
const MAX_RECORD_MS = 30000;
const MAX_FIELDS_SENT = 12;  // the server accepts at most 12 fields per reply
const SLOW_MS = 15000;
const $ = (id) => document.getElementById(id);

const state = {
  lang: "ta",
  config: null,
  reading: null,
  fields: [],
  draft: null,
  draftTab: "local",
  busy: false,
};

function t(key) {
  return (STRINGS[state.lang] && STRINGS[state.lang][key]) || STRINGS.en[key] || key;
}

function langInfo(code = state.lang) {
  return (state.config?.languages || []).find((l) => l.code === code) || { code, bcp47: "en-IN", native: code };
}

/* ---------- network ---------- */

async function api(path, body) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    let detail = t("errGeneric");
    try {
      const body = await response.json();
      if (typeof body.detail === "string" && body.detail) detail = body.detail;  // 422 details are arrays
    } catch { /* keep the generic message */ }
    throw new Error(detail);
  }
  return response;
}

function blobToDataUrl(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(blob);
  });
}

/* ---------- speaking ---------- */

const player = { audio: null, button: null, token: 0 };

function stopSpeaking() {
  player.token += 1;
  if (player.audio) { player.audio.pause(); URL.revokeObjectURL(player.audio.src); player.audio = null; }
  if (window.speechSynthesis) window.speechSynthesis.cancel();
  if (player.button) player.button.classList.remove("playing", "loading");
  player.button = null;
}

async function speak(text, button) {
  if (!text) return;
  stopSpeaking();
  const token = player.token;
  player.button = button || null;
  if (button) button.classList.add("loading");
  const done = () => { if (button) button.classList.remove("playing", "loading"); };
  try {
    const response = await api("/api/speak", { text: text.slice(0, 1500), lang: state.lang });
    const blob = await response.blob();
    if (token !== player.token) return;
    const audio = new Audio(URL.createObjectURL(blob));
    player.audio = audio;
    audio.onended = done;
    if (button) { button.classList.remove("loading"); button.classList.add("playing"); }
    await audio.play();
  } catch {
    if (token !== player.token) return;
    speakInBrowser(text, done, button);
  }
}

function speakInBrowser(text, done, button) {
  if (!window.speechSynthesis) { done(); return; }
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = langInfo().bcp47;
  utterance.rate = 0.9;
  utterance.onend = done;
  utterance.onerror = done;
  if (button) { button.classList.remove("loading"); button.classList.add("playing"); }
  window.speechSynthesis.speak(utterance);
}

/* ---------- listening ---------- */

class Recorder {
  constructor(meter) { this.meter = meter; this.chunks = []; }

  /** onLimit runs when the recording reaches MAX_RECORD_MS, so the caller finishes as if tapped. */
  async start(onLimit) {
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
    try {
      const type = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/mp4"].find((m) => window.MediaRecorder?.isTypeSupported?.(m)) || "";
      this.recorder = new MediaRecorder(this.stream, type ? { mimeType: type } : undefined);
      this.recorder.ondataavailable = (e) => { if (e.data.size) this.chunks.push(e.data); };
      this.stopped = new Promise((resolve) => { this.recorder.onstop = resolve; });
      this.recorder.start(250);
    } catch (error) {
      this.stream.getTracks().forEach((track) => track.stop());  // never leave the mic on
      throw error;
    }
    this.watchLevel();
    this.timer = setTimeout(() => (onLimit ? onLimit() : this.stop()), MAX_RECORD_MS);
  }

  watchLevel() {
    try {
      this.ctx = new AudioContext();
      const analyser = this.ctx.createAnalyser();
      analyser.fftSize = 512;
      this.ctx.createMediaStreamSource(this.stream).connect(analyser);
      const data = new Uint8Array(analyser.fftSize);
      const bar = this.meter.firstElementChild;
      const tick = () => {
        if (!this.ctx) return;
        analyser.getByteTimeDomainData(data);
        let peak = 0;
        for (const v of data) peak = Math.max(peak, Math.abs(v - 128));
        bar.style.transform = `scaleX(${Math.min(1, peak / 64).toFixed(2)})`;
        requestAnimationFrame(tick);
      };
      tick();
    } catch { /* the meter is a nicety */ }
  }

  async stop() {
    clearTimeout(this.timer);
    if (this.recorder && this.recorder.state !== "inactive") this.recorder.stop();
    await this.stopped;
    this.stream.getTracks().forEach((track) => track.stop());
    if (this.ctx) { this.ctx.close(); this.ctx = null; }
    return new Blob(this.chunks, { type: this.recorder.mimeType || "audio/webm" });
  }
}

/** Decode whatever the browser recorded and re-encode as 16 kHz mono WAV, which every model accepts. */
async function toWav(blob) {
  const ctx = new AudioContext();
  try {
    const decoded = await ctx.decodeAudioData(await blob.arrayBuffer());
    const rate = 16000;
    const offline = new OfflineAudioContext(1, Math.max(1, Math.ceil(decoded.duration * rate)), rate);
    const source = offline.createBufferSource();
    source.buffer = decoded;
    source.connect(offline.destination);
    source.start();
    const samples = (await offline.startRendering()).getChannelData(0);
    const view = new DataView(new ArrayBuffer(44 + samples.length * 2));
    const text = (offset, s) => { for (let i = 0; i < s.length; i++) view.setUint8(offset + i, s.charCodeAt(i)); };
    text(0, "RIFF"); view.setUint32(4, 36 + samples.length * 2, true); text(8, "WAVEfmt ");
    view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
    view.setUint32(24, rate, true); view.setUint32(28, rate * 2, true); view.setUint16(32, 2, true); view.setUint16(34, 16, true);
    text(36, "data"); view.setUint32(40, samples.length * 2, true);
    let peak = 0;
    for (let i = 0; i < samples.length; i++) {
      const s = Math.max(-1, Math.min(1, samples[i]));
      peak = Math.max(peak, Math.abs(s));
      view.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    }
    return { blob: new Blob([view], { type: "audio/wav" }), mime: "audio/wav", silent: peak < 0.01, seconds: decoded.duration };
  } catch {
    return { blob, mime: blob.type.split(";")[0] || "audio/webm", silent: false, seconds: null };
  } finally {
    ctx.close();
  }
}

let activeRecorder = null;
let recorderStarting = false;

/** Toggle recording on a button. Resolves with the transcript, or null if cancelled or silent. */
async function listenOn(button, labelEl, restingLabel, meter) {
  if (activeRecorder) { activeRecorder.finish(); return null; }
  if (recorderStarting) return null;  // a second tap while the browser asks for the mic
  stopSpeaking();
  const recorder = new Recorder(meter);
  let finish = () => {};
  const recorded = new Promise((resolve) => {
    let done = false;
    finish = async () => {
      if (done) return;
      done = true;
      activeRecorder = null;
      resolve(await recorder.stop());
    };
  });
  recorderStarting = true;
  try {
    await recorder.start(finish);
  } catch (error) {
    toast(t(error && error.name === "NotAllowedError" ? "micDenied" : "errGeneric"), true);
    return null;
  } finally {
    recorderStarting = false;
  }
  activeRecorder = { finish };
  button.setAttribute("aria-pressed", "true");
  if (labelEl) labelEl.textContent = t(button.id === "micReply" ? "tapToStop" : "sayCorrect");
  meter.hidden = false;
  const blob = await recorded;
  button.setAttribute("aria-pressed", "false");
  if (labelEl) labelEl.textContent = restingLabel;
  meter.hidden = true;
  const wav = await toWav(blob);
  if (wav.silent || blob.size < 1200) { toast(t("nothingHeard"), true); return null; }
  const response = await api("/api/listen", { audio: await blobToDataUrl(wav.blob), mime: wav.mime, lang: state.lang });
  const { transcript } = await response.json();
  if (!transcript) { toast(t("nothingHeard"), true); return null; }
  return transcript;
}

/* ---------- reading a paper ---------- */

async function shrink(file) {
  let bitmap;
  try { bitmap = await createImageBitmap(file, { imageOrientation: "from-image" }); } catch { bitmap = await createImageBitmap(file); }
  const scale = Math.min(1, MAX_IMAGE_SIDE / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", 0.86);
}

function show(stage) {
  for (const id of ["stageShow", "stageBusy", "stageRead"]) $(id).hidden = id !== stage;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

async function readFile(file) {
  if (!file || state.busy) return;
  state.busy = true;
  stopSpeaking();
  $("busyText").textContent = t("reading");
  show("stageBusy");
  const slow = setTimeout(() => { $("busyText").textContent = t("stillReading"); }, SLOW_MS);
  try {
    const image = await shrink(file);
    const response = await api("/api/read", { image, mime: "image/jpeg", lang: state.lang });
    const reading = await response.json();
    if (!reading.is_document) {
      show("stageShow");
      toast(reading.summary_local || t("notDocument"), true);
      speak(reading.summary_local || t("notDocument"));
      return;
    }
    state.reading = reading;
    state.fields = reading.fields;
    state.draft = null;
    renderReading();
    show("stageRead");
    speak(reading.speak, $("replay"));
  } catch (error) {
    show("stageShow");
    toast(error.message || t("errGeneric"), true);
  } finally {
    clearTimeout(slow);
    state.busy = false;
    $("photo").value = "";
    $("gallery").value = "";
  }
}

function renderReading() {
  const r = state.reading;
  $("docKind").textContent = r.title_en || "";
  $("sender").textContent = r.sender || "";
  $("summary").textContent = r.summary_local;
  $("consequence").textContent = r.scam.level === "likely_scam" ? "" : r.consequence_local;

  const stamp = $("stamp");
  stamp.className = `stamp ${r.scam.level}`;
  stamp.textContent = t(`stamp_${r.scam.level}`);
  stamp.hidden = false;

  const box = $("scamBox");
  box.hidden = r.scam.level === "no_signs";
  box.className = `scam-box ${r.scam.level}`;
  $("callHelpline").hidden = r.scam.level !== "likely_scam";
  $("scamReasons").replaceChildren(...r.scam.reasons.map((reason) => el("li", reason.text)));

  const due = $("due");
  const scam = r.scam.level === "likely_scam";
  due.hidden = scam || r.days_left === null || r.days_left === undefined;
  if (!due.hidden) {
    const n = r.days_left;
    due.classList.toggle("urgent", n <= 3);
    $("dueDays").textContent = n > 0 ? String(n) : "!";
    $("dueLabel").textContent = n > 1 ? t("days") : n === 1 ? t("day") : n === 0 ? t("today") : t("overdue");
  }

  $("actionsH").hidden = scam || !r.actions.length;
  $("actions").replaceChildren(...(scam ? [] : r.actions.map((a) => {
    const li = el("li", a.text_local);
    if (a.by_date) li.append(" ", el("span", fmtDate(a.by_date), "when"));
    return li;
  })));

  $("unclear").hidden = !r.unclear_local.length;
  $("unclear").textContent = r.unclear_local.join(" · ");

  $("checks").hidden = scam || !state.fields.length;
  renderFields();

  $("replyBox").hidden = scam;
  $("utterance").hidden = true;
  $("writeLetter").hidden = true;
  $("draft").hidden = true;
  $("remind").hidden = scam || !r.deadline;
}

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function fmtDate(iso) {
  const d = new Date(`${iso}T00:00:00`);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleDateString(langInfo().bcp47, { day: "numeric", month: "short", year: "numeric" });
}

/* ---------- read-back of numbers ---------- */

function renderFields() {
  $("fields").replaceChildren(...state.fields.map((field, index) => fieldRow(field, index)));
}

function fieldRow(field, index) {
  const li = el("li", undefined, `field ${field.status}`);
  if (field.status !== "unchecked") li.append(el("span", t(field.status), "badge"));
  li.append(el("span", field.label_local, "lbl"));
  li.append(el("span", field.display, "val"));
  if (field.on_paper === false) li.append(el("span", t("notOnPaper"), "warn"));

  const row = el("div", undefined, "row");
  const hear = el("button", `🔊 ${t("hear")}`);
  hear.type = "button";
  hear.addEventListener("click", () => speak(field.readback, hear));
  const ok = el("button", `✓ ${t("correct")}`, "ok");
  ok.type = "button";
  ok.addEventListener("click", () => setField(index, { ...field, status: "confirmed" }));
  const fix = el("button", `🎤 ${t("fix")}`);
  fix.type = "button";
  fix.setAttribute("aria-pressed", "false");
  fix.addEventListener("click", () => correctField(index, fix));
  row.append(hear, ok, fix);
  li.append(row, meterEl());
  return li;
}

function meterEl() {
  const meter = el("div", undefined, "level");
  meter.append(el("i"));
  meter.hidden = true;
  return meter;
}

function setField(index, field) {
  if (activeRecorder) return;  // re-rendering would detach the button that is recording
  state.fields = state.fields.map((f, i) => (i === index ? field : f));
  renderFields();
}

async function correctField(index, button) {
  const field = state.fields[index];
  const meter = button.closest(".field").querySelector(".level");
  try {
    const transcript = await listenOn(button, null, "", meter);
    if (!transcript) return;
    const response = await api("/api/correct", { field, utterance: transcript, lang: state.lang });
    const updated = await response.json();
    setField(index, updated);
    if (updated.status === "changed") speak(updated.readback);
    else if (updated.status === "unclear") toast(t("unclear"), true);
  } catch (error) {
    toast(error.message || t("errGeneric"), true);
  }
}

/* ---------- replying ---------- */

async function replyByVoice() {
  const button = $("micReply");
  const label = button.querySelector("span");
  try {
    const transcript = await listenOn(button, label, t("tapToSpeak"), $("level"));
    if (!transcript) return;
    $("utterance").value = transcript;
    $("utterance").hidden = false;
    $("writeLetter").hidden = false;
    $("writeLetter").textContent = t("writeAgain");
    await writeLetter();
  } catch (error) {
    toast(error.message || t("errGeneric"), true);
  }
}

async function writeLetter() {
  const utterance = $("utterance").value.trim();
  if (!utterance || state.busy) return;
  const fields = state.fields.filter((f) => f.status !== "unclear").slice(0, MAX_FIELDS_SENT);
  if (fields.some((f) => f.status === "unchecked")) toast(t("uncheckedWarn"));
  state.busy = true;
  const button = $("writeLetter");
  button.disabled = true;
  const old = button.textContent;
  button.textContent = t("writing");
  try {
    const r = state.reading;
    const reading = {
      doc_type: r.doc_type, title_en: r.title_en, sender: r.sender, summary_en: r.summary_en, deadline: r.deadline,
      official_contact: r.official_contact, full_text: r.full_text, scam: { level: r.scam.level },
    };
    const response = await api("/api/reply", { reading, utterance, fields, lang: state.lang });
    state.draft = await response.json();
    addNewFields(state.draft.new_fields || []);
    renderDraft();
    const say = [state.draft.understood_local, ...(state.draft.missing_local || []), state.draft.next_step_local].filter(Boolean).join(" ");
    speak(say);
  } catch (error) {
    toast(error.message || t("errGeneric"), true);
  } finally {
    state.busy = false;
    button.disabled = false;
    button.textContent = old;
  }
}

function addNewFields(newFields) {
  const known = new Set(state.fields.map((f) => `${f.kind}|${f.value}`));
  const fresh = newFields.filter((f) => !known.has(`${f.kind}|${f.value}`));
  if (!fresh.length) return;
  state.fields = [...state.fields, ...fresh].slice(0, MAX_FIELDS_SENT);
  $("checks").hidden = false;
  renderFields();
}

function renderDraft() {
  const d = state.draft;
  $("draft").hidden = false;
  $("understood").textContent = d.understood_local;
  $("missing").replaceChildren(...(d.missing_local || []).map((m) => el("li", m)));
  $("nextStep").textContent = d.next_step_local;
  const hasLetter = Boolean(d.reply_needed && (d.letter_local || d.letter_en));
  for (const id of ["draftText", "copyLetter", "waShare", "downloadLetter"]) $(id).hidden = !hasLetter;
  document.querySelector(".tabs").hidden = !hasLetter;
  $("refsAdded").hidden = !d.refs_added?.length;
  $("refsAdded").textContent = t("refsAdded") + (d.refs_added || []).join(", ");
  $("tabLocal").textContent = langInfo().native;
  selectTab(state.lang === "en" ? "en" : state.draftTab);
}

function selectTab(which) {
  state.draftTab = which;
  $("tabLocal").setAttribute("aria-selected", String(which === "local"));
  $("tabEn").setAttribute("aria-selected", String(which === "en"));
  $("tabLocal").hidden = state.lang === "en";
  const text = currentLetter();
  $("draftText").textContent = text;
  $("waShare").href = `https://wa.me/?text=${encodeURIComponent(text)}`;
}

function currentLetter() {
  const d = state.draft;
  if (!d) return "";
  const body = state.draftTab === "en" || !d.letter_local ? d.letter_en : d.letter_local;
  const head = state.draftTab === "en" && d.subject_en ? `To: ${d.to_en}\nSubject: ${d.subject_en}\n\n` : "";
  return head + body;
}

function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = el("a");
  a.href = url;
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}

function reminder() {
  const r = state.reading;
  if (!r?.deadline) return;
  const day = r.deadline.replaceAll("-", "");
  const next = new Date(`${r.deadline}T00:00:00Z`);
  next.setUTCDate(next.getUTCDate() + 1);
  const end = next.toISOString().slice(0, 10).replaceAll("-", "");
  const esc = (s) => String(s).replace(/[\\;,]/g, (c) => `\\${c}`).replace(/\n/g, "\\n");
  const ics = [
    "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Patra//EN", "BEGIN:VEVENT",
    `UID:${crypto.randomUUID()}@patra`, `DTSTAMP:${new Date().toISOString().replace(/[-:]/g, "").slice(0, 15)}Z`,
    `DTSTART;VALUE=DATE:${day}`, `DTEND;VALUE=DATE:${end}`,
    `SUMMARY:${esc(`${t("remindTitle")} ${r.sender || r.title_en}`)}`,
    `DESCRIPTION:${esc(r.summary_local)}`,
    "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:-P2D", `DESCRIPTION:${esc(r.title_en)}`, "END:VALARM",
    "END:VEVENT", "END:VCALENDAR",
  ].join("\r\n");
  download("patra-reminder.ics", ics, "text/calendar");
}

/* ---------- chrome ---------- */

let toastTimer;
function toast(message, bad = false) {
  const node = $("toast");
  node.textContent = message;
  node.classList.toggle("bad", bad);
  node.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { node.hidden = true; }, 5200);
}

function applyStrings() {
  document.documentElement.lang = state.lang;
  for (const node of document.querySelectorAll("[data-t]")) node.textContent = t(node.dataset.t);
  $("micReply").querySelector("span").textContent = t("tapToSpeak");
  for (const button of $("langs").children) button.setAttribute("aria-pressed", String(button.dataset.code === state.lang));
}

function renderLanguages() {
  $("langs").replaceChildren(...state.config.languages.map((lang) => {
    const button = el("button", lang.native);
    button.type = "button";
    button.dataset.code = lang.code;
    if (!lang.tested) button.append(el("small", t("untested")));
    button.addEventListener("click", () => {
      state.lang = lang.code;
      localStorage.setItem("patra-lang", lang.code);
      applyStrings();
      if (state.reading) toast(t("anotherPaper"));
    });
    return button;
  }));
}

function renderSamples() {
  $("samples").replaceChildren(...state.config.samples.map((sample) => {
    const button = el("button", undefined, "sample");
    button.type = "button";
    const img = el("img");
    img.src = `/samples/${sample.file}`;
    img.alt = "";
    img.width = 300;
    img.height = 400;
    img.loading = "lazy";
    button.append(img, el("span", sample.label_en));
    button.addEventListener("click", async () => {
      try {
        const blob = await (await fetch(`/samples/${sample.file}`)).blob();
        readFile(new File([blob], sample.file, { type: blob.type }));
      } catch {
        toast(t("errGeneric"), true);
      }
    });
    return button;
  }));
}

async function init() {
  try {
    state.config = await (await fetch("/api/config")).json();
  } catch {
    state.config = { languages: [{ code: "en", native: "English", bcp47: "en-IN", tested: true }], samples: [] };
  }
  const saved = localStorage.getItem("patra-lang");
  const codes = state.config.languages.map((l) => l.code);
  state.lang = codes.includes(saved) ? saved : "ta";
  renderLanguages();
  renderSamples();
  applyStrings();
  $("keyNote").hidden = state.config.model_ready !== false;

  $("photo").addEventListener("change", (e) => readFile(e.target.files[0]));
  $("gallery").addEventListener("change", (e) => readFile(e.target.files[0]));
  $("replay").addEventListener("click", () => speak(state.reading?.speak, $("replay")));
  $("micReply").addEventListener("click", replyByVoice);
  $("writeLetter").addEventListener("click", writeLetter);
  $("tabLocal").addEventListener("click", () => selectTab("local"));
  $("tabEn").addEventListener("click", () => selectTab("en"));
  $("copyLetter").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(currentLetter()); toast(t("copied")); } catch { toast(t("errGeneric"), true); }
  });
  $("downloadLetter").addEventListener("click", () => download("patra-letter.txt", currentLetter(), "text/plain;charset=utf-8"));
  $("remind").addEventListener("click", reminder);
  $("again").addEventListener("click", () => { stopSpeaking(); state.reading = null; show("stageShow"); });
}

document.addEventListener("DOMContentLoaded", init);
