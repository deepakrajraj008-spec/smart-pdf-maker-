import os
import requests

def generate_information(topic: str, language: str, detail: str) -> str:
    """
    Uses the Google Gemini API (generateContent).
    Keep GEMINI_API_KEY in .env; never put it in frontend JavaScript.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add your API key to the .env file, "
            "or use Manual Content mode and paste your own notes."
        )

    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
    prompt = f"""
Create clear, accurate, student-friendly study notes about: {topic}

Language: {language}
Detail level: {detail}

Write in a well-organized format with:
- Title and short introduction
- Detailed explanation from beginner level
- How it works / step-by-step flow
- One practical example
- Important terms or commands (if relevant)
- Advantages and limitations (where relevant)
- Short summary / conclusion
- 3 quick revision questions with answers

Use headings beginning with #, ##, or ###.
Use simple language. If language is Hindi + English, explain in Hindi and retain
important technical terms in English. Do not invent facts, citations, or URLs.
For topics where code is relevant, include short, safe, correct code examples.
Avoid claiming that a diagram is included; describe the flow textually.
"""

    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json",
            },
            json={
                "systemInstruction": {
                    "parts": [{"text": "You are a careful educational tutor who creates structured study notes."}]
                },
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.4},
            },
            timeout=120,
        )
    except requests.exceptions.Timeout:
        raise RuntimeError("The AI request timed out. Please try again.")
    except requests.exceptions.RequestException:
        raise RuntimeError("Could not reach the AI service. Check your internet connection.")

    if not response.ok:
        try:
            detail_msg = response.json().get("error", {}).get("message", response.text)
        except Exception:
            detail_msg = response.text
        raise RuntimeError(f"Gemini API error ({response.status_code}): {detail_msg}")

    try:
        data = response.json()
    except ValueError:
        raise RuntimeError("The AI service returned an unexpected response.")

    candidates = data.get("candidates") or []
    if not candidates:
        reason = (data.get("promptFeedback") or {}).get("blockReason", "no result")
        raise RuntimeError(f"Gemini returned no content ({reason}). Try rewording the topic.")

    parts = (candidates[0].get("content") or {}).get("parts") or []
    # Skip any "thought" parts that some Gemini models include.
    text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    if not text:
        raise RuntimeError("Gemini returned empty content. Please try again.")
    return text
