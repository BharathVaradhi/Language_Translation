#  LinguaAI — English → Indonesian Translation Web App

A full-stack NLP translation system powered by Flask + HuggingFace MarianMT.


## 📁 Folder Structure

```
project/
├── app.py                  ← Flask backend (translation system + API)
├── requirements.txt        ← Python dependencies
├── templates/
│   └── index.html          ← Frontend HTML
└── static/
    ├── style.css           ← Styling (dark NLP-lab theme)
    └── script.js           ← Frontend JS (fetch API, DOM rendering)
```

---

##  Quick Start

### 1. Create a virtual environment (recommended)

```bash
python -m venv venv

# Activate:
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the server

```bash
python app.py
```

On **first run**, the MarianMT model (~300 MB) downloads automatically.
Subsequent runs load it from cache instantly.

### 4. Open the app

Visit: **http://localhost:5000**

---

## 🔌 API Reference

### `POST /translate`

**Request:**
```json
{
  "text": "Hello, how are you today?"
}
```

**Response:**
```json
{
  "input":          "Hello, how are you today?",
  "cleaned":        "Hello, how are you today?",
  "word_count":     6,
  "sentence_count": 1,
  "tokens":         ["Hello", ",", "how", "are", "you", "today", "?"],
  "elapsed_ms":     312,
  "translations": {
    "Dictionary": "Halo, apa kabar hari ini?",
    "Neural":     "Halo, bagaimana kabarmu hari ini?",
    "Google":     "Halo, apa kabar hari ini?"
  }
}
```

### `GET /health`
Returns `{ "status": "ok", "system_ready": true }`.

---

## 📦 Dependencies (`requirements.txt`)

```
flask>=3.0
transformers>=4.40
torch>=2.2
sentencepiece
deep-translator>=1.11
nltk>=3.8
sacrebleu
```

---

## 🛠 Notes

- The **MarianMT neural model** loads once at startup — no per-request reload.
- **Google Translate** requires an internet connection (free tier via deep-translator).
- **Dictionary engine** works 100% offline.
- Input is capped at **2000 characters** per request.
- Use **Ctrl+Enter** (or Cmd+Enter) to translate without clicking the button.
