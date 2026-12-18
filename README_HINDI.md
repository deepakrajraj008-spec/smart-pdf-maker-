# Smart PDF Maker — VS Code Project

यह Flask आधारित web application है। इसमें:
- Topic डालकर AI से जानकारी बनवा सकते हैं।
- Hindi + English, Hindi या English चुन सकते हैं।
- Generated content को PDF बनाने से पहले edit कर सकते हैं।
- Manual mode में अपनी जानकारी paste करके PDF बना सकते हैं।
- PDF में title, headings, code blocks और page numbers आते हैं।
- Animated background के साथ light/dark mode और blue, violet, green या rose color themes चुन सकते हैं।

## 1. जरूरी चीजें
- Python 3.10 या नया
- VS Code
- Internet connection (AI generation के लिए)
- Google Gemini API key (AI generation के लिए; Google AI Studio से मिलती है, free tier की limits लागू हो सकती हैं)

Manual PDF बनाने के लिए API key जरूरी नहीं है।

## 2. Project खोलना
ZIP extract करें। VS Code में `Smart-PDF-Maker` folder खोलें।

## 3. Virtual environment बनाएं (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
अगर PowerShell activation रोकता है, तो VS Code terminal में Command Prompt चुनकर चलाएं:
```bat
.venv\Scripts\activate.bat
```

## 4. Packages install करें
```bash
python -m pip install -r requirements.txt
```

## 5. API key set करें (AI feature के लिए)
`.env.example` की copy बनाकर उसका नाम `.env` रखें। `.env` में अपनी API key डालें:
```env
GEMINI_API_KEY=your_real_api_key
GEMINI_MODEL=gemini-3.8-flash
```
API key https://aistudio.google.com/apikey से बनाएं। Free tier की rate limits होती हैं; ज्यादा use के लिए paid tier चाहिए।
**अपनी API key किसी को न भेजें, frontend code में न डालें और GitHub पर upload न करें।**

## 6. App चलाएं
```bash
python app.py
```
Browser में खोलें:
`http://127.0.0.1:5000`

## 7. इस्तेमाल कैसे करें
1. Topic लिखें।
2. Language और explanation level चुनें।
3. `Generate with AI` दबाएं।
4. तैयार जानकारी को edit/review करें।
5. `Create & Download PDF` दबाएं।

API key नहीं है? `Write manually` दबाकर अपना text paste करें और PDF बना लें।

## 8. जरूरी नोट
- AI content को इस्तेमाल करने से पहले verify करें।
- यह starter/learning project है; public hosting से पहले authentication, request limits, CSRF protection और production server जोड़ें।
- Generated PDFs `generated_pdfs` folder में save होते हैं।
- Hindi/English fonts (Noto Sans और Noto Sans Devanagari) `static/fonts` folder में पहले से शामिल हैं; इन्हें delete न करें। `uharfbuzz` package Hindi अक्षरों (जैसे क्या, श्र) को सही आकार में दिखाने के लिए जरूरी है।
- अगर port 5000 पहले से use हो रहा है (Mac पर आम है), तो `PORT=5001 python app.py` चलाएं (Windows PowerShell: `$env:PORT=5001; python app.py`)।
