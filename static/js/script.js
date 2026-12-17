const topicEl = document.getElementById("topic");
const languageEl = document.getElementById("language");
const detailEl = document.getElementById("detail");
const contentEl = document.getElementById("content");
const statusEl = document.getElementById("status");
const editorSection = document.getElementById("editorSection");
const generateBtn = document.getElementById("generateBtn");
const manualBtn = document.getElementById("manualBtn");
const pdfBtn = document.getElementById("pdfBtn");

function setStatus(message, isError=false) {
  statusEl.textContent = message;
  statusEl.className = isError ? "status error" : "status";
}

manualBtn.addEventListener("click", () => {
  editorSection.classList.remove("hidden");
  contentEl.focus();
  setStatus("Manual editor is ready. Paste or write your information.");
});

generateBtn.addEventListener("click", async () => {
  const topic = topicEl.value.trim();
  if (!topic) return setStatus("Please enter a topic first.", true);
  generateBtn.disabled = true;
  setStatus("Generating information... Please wait.");
  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        topic,
        language: languageEl.value,
        detail: detailEl.value
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not generate information.");
    contentEl.value = data.content;
    editorSection.classList.remove("hidden");
    setStatus("Information generated. Review or edit it, then create your PDF.");
    editorSection.scrollIntoView({behavior:"smooth", block:"start"});
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    generateBtn.disabled = false;
  }
});

pdfBtn.addEventListener("click", async () => {
  const topic = topicEl.value.trim();
  const content = contentEl.value.trim();
  if (!topic || !content) return setStatus("Enter a topic and some content first.", true);
  pdfBtn.disabled = true;
  setStatus("Creating your PDF...");
  try {
    const response = await fetch("/api/pdf", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({topic, content, language:languageEl.value})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "PDF creation failed.");
    setStatus("PDF created. Your download should start now.");
    window.location.href = data.download_url;
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    pdfBtn.disabled = false;
  }
});
