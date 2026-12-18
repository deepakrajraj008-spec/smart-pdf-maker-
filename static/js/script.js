const topicEl = document.getElementById("topic");
const languageEl = document.getElementById("language");
const detailEl = document.getElementById("detail");
const contentEl = document.getElementById("content");
const statusEl = document.getElementById("status");
const editorSection = document.getElementById("editorSection");
const generateBtn = document.getElementById("generateBtn");
const manualBtn = document.getElementById("manualBtn");
const pdfBtn = document.getElementById("pdfBtn");
const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const themeLabel = document.getElementById("themeLabel");
const colorButtons = document.querySelectorAll(".theme-color");
const colorModes = ["blue", "violet", "green", "rose"];

function setTheme(theme) {
  const isDark = theme === "dark";
  document.documentElement.dataset.theme = isDark ? "dark" : "light";
  themeIcon.textContent = isDark ? "☀" : "☾";
  themeLabel.textContent = isDark ? "Light mode" : "Dark mode";
  themeToggle.setAttribute("aria-label", `Switch to ${isDark ? "light" : "dark"} mode`);
  themeToggle.setAttribute("aria-pressed", String(isDark));
  localStorage.setItem("smart-pdf-theme", isDark ? "dark" : "light");
}

setTheme(document.documentElement.dataset.theme || "light");
themeToggle.addEventListener("click", () => {
  setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
});

function setColorMode(color) {
  const selectedColor = colorModes.includes(color) ? color : "blue";
  document.documentElement.dataset.color = selectedColor;
  colorButtons.forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.color === selectedColor));
  });
  localStorage.setItem("smart-pdf-color", selectedColor);
}

setColorMode(document.documentElement.dataset.color || "blue");
colorButtons.forEach((button) => {
  button.addEventListener("click", () => setColorMode(button.dataset.color));
});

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
