"""
app.py — Flask Backend for English → Indonesian Translation Web App
Integrates UnifiedTranslationSystem (NLP pipeline + 3 translation engines).
Model is loaded ONCE at startup and reused across all requests.
"""

from flask import Flask, request, jsonify, render_template
import logging
import traceback
import time

# ── Configure logging ────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

app = Flask(__name__)

# ── Import & boot the translation system ONCE ────────────────────────────────
# This block runs at server startup, not per-request, keeping latency low.

log.info("⏳ Booting UnifiedTranslationSystem …")

try:
    # ------------------------------------------------------------------ #
    #  ↓↓  PASTE / IMPORT YOUR UnifiedTranslationSystem HERE  ↓↓         #
    # ------------------------------------------------------------------ #
    #  If your code lives in translation.py:
    #      from translation import UnifiedTranslationSystem
    #  Otherwise inline it below.
    # ------------------------------------------------------------------ #

    import warnings, re, time as _time
    warnings.filterwarnings("ignore")

    import nltk
    nltk.download("punkt",     quiet=True)
    nltk.download("punkt_tab", quiet=True)
    nltk.download("stopwords", quiet=True)

    from nltk.tokenize import word_tokenize, sent_tokenize

    # ── NLPPreprocessor ──────────────────────────────────────────────────
    class NLPPreprocessor:
        def __init__(self):
            self.abbreviations = {
                "don't":"do not","can't":"cannot","won't":"will not",
                "isn't":"is not","aren't":"are not","wasn't":"was not",
                "weren't":"were not","haven't":"have not","hasn't":"has not",
                "hadn't":"had not","wouldn't":"would not","couldn't":"could not",
                "shouldn't":"should not","I'm":"I am","you're":"you are",
                "he's":"he is","she's":"she is","it's":"it is",
                "we're":"we are","they're":"they are","I've":"I have",
                "you've":"you have","we've":"we have","they've":"they have",
                "I'll":"I will","you'll":"you will","he'll":"he will",
                "she'll":"she will","we'll":"we will","they'll":"they will",
                "I'd":"I would","you'd":"you would","he'd":"he would",
            }

        def expand_contractions(self, text):
            for c, e in self.abbreviations.items():
                text = re.sub(re.escape(c), e, text, flags=re.IGNORECASE)
            return text

        def tokenize(self, text):      return word_tokenize(text)
        def sentence_split(self, text): return sent_tokenize(text)

        def clean_text(self, text):
            text = re.sub(r"\s+", " ", text).strip()
            text = re.sub(r"\s([?.!,\"])", r"\1", text)
            return text

        def preprocess(self, text):
            text = self.clean_text(text)
            text = self.expand_contractions(text)
            tokens    = self.tokenize(text)
            sentences = self.sentence_split(text)
            return {
                "original":       text,
                "cleaned":        text,
                "tokens":         tokens,
                "word_count":     len(tokens),
                "sentence_count": len(sentences),
            }

    # ── DictionaryTranslator ─────────────────────────────────────────────
    class DictionaryTranslator:
        def __init__(self):
            self.dictionary = {
                "hello":"halo","hi":"hai","good":"baik","morning":"pagi",
                "afternoon":"siang","evening":"malam","night":"malam",
                "goodbye":"selamat tinggal","bye":"sampai jumpa",
                "welcome":"selamat datang","thank":"terima","you":"kamu",
                "thanks":"terima kasih","please":"tolong","sorry":"maaf",
                "i":"saya","me":"saya","my":"saya","we":"kami","our":"kami",
                "us":"kami","he":"dia","she":"dia","his":"miliknya",
                "her":"miliknya","they":"mereka","their":"mereka","it":"itu",
                "is":"adalah","are":"adalah","am":"adalah","was":"adalah",
                "be":"menjadi","have":"memiliki","has":"memiliki",
                "do":"melakukan","does":"melakukan","did":"melakukan",
                "go":"pergi","goes":"pergi","went":"pergi",
                "come":"datang","came":"datang","eat":"makan","drink":"minum",
                "sleep":"tidur","work":"bekerja","study":"belajar",
                "read":"membaca","write":"menulis","speak":"berbicara",
                "talk":"bicara","listen":"mendengarkan","see":"melihat",
                "look":"melihat","know":"tahu","think":"berpikir",
                "want":"ingin","like":"suka","love":"cinta","need":"perlu",
                "make":"membuat","take":"mengambil","give":"memberikan",
                "get":"mendapatkan","run":"berlari","walk":"berjalan",
                "play":"bermain","help":"membantu","understand":"mengerti",
                "learn":"belajar","teach":"mengajar","buy":"membeli",
                "sell":"menjual","pay":"membayar","open":"membuka",
                "close":"menutup","start":"memulai","stop":"berhenti",
                "find":"menemukan","use":"menggunakan","say":"berkata",
                "house":"rumah","home":"rumah","school":"sekolah",
                "university":"universitas","office":"kantor",
                "hospital":"rumah sakit","store":"toko","market":"pasar",
                "restaurant":"restoran","hotel":"hotel","airport":"bandara",
                "car":"mobil","bus":"bus","train":"kereta","plane":"pesawat",
                "book":"buku","pen":"pena","paper":"kertas",
                "computer":"komputer","phone":"telepon","money":"uang",
                "food":"makanan","water":"air","coffee":"kopi","tea":"teh",
                "rice":"nasi","bread":"roti","fruit":"buah",
                "city":"kota","country":"negara","road":"jalan",
                "door":"pintu","window":"jendela","room":"ruangan",
                "table":"meja","chair":"kursi","bed":"tempat tidur",
                "dog":"anjing","cat":"kucing","bird":"burung",
                "name":"nama","time":"waktu","day":"hari","week":"minggu",
                "month":"bulan","year":"tahun","today":"hari ini",
                "tomorrow":"besok","yesterday":"kemarin",
                "friend":"teman","family":"keluarga","mother":"ibu",
                "father":"ayah","brother":"saudara laki-laki",
                "sister":"saudara perempuan","child":"anak",
                "man":"pria","woman":"wanita","people":"orang-orang",
                "language":"bahasa","word":"kata","sentence":"kalimat",
                "big":"besar","small":"kecil","large":"besar","long":"panjang",
                "short":"pendek","tall":"tinggi","new":"baru","old":"lama",
                "young":"muda","hot":"panas","cold":"dingin","warm":"hangat",
                "fast":"cepat","slow":"lambat","easy":"mudah",
                "difficult":"sulit","hard":"keras","soft":"lembut",
                "happy":"bahagia","sad":"sedih","angry":"marah",
                "beautiful":"cantik","nice":"bagus","great":"luar biasa",
                "important":"penting","interesting":"menarik",
                "right":"benar","wrong":"salah","true":"benar",
                "same":"sama","different":"berbeda","many":"banyak",
                "few":"sedikit","some":"beberapa","all":"semua",
                "very":"sangat","really":"benar-benar","always":"selalu",
                "never":"tidak pernah","sometimes":"kadang-kadang",
                "often":"sering","now":"sekarang","soon":"segera",
                "already":"sudah","still":"masih","again":"lagi",
                "here":"di sini","there":"di sana","where":"di mana",
                "when":"ketika","why":"mengapa","how":"bagaimana",
                "what":"apa","who":"siapa","which":"yang mana",
                "in":"di","on":"pada","at":"di","to":"ke","from":"dari",
                "with":"dengan","for":"untuk","about":"tentang","of":"dari",
                "by":"oleh","and":"dan","or":"atau","but":"tapi","if":"jika",
                "because":"karena","so":"jadi","then":"kemudian","also":"juga",
                "not":"tidak","no":"tidak","yes":"ya","can":"bisa",
                "will":"akan","would":"akan","should":"harus","must":"harus",
                "may":"boleh","might":"mungkin","could":"bisa",
                "one":"satu","two":"dua","three":"tiga","four":"empat",
                "five":"lima","six":"enam","seven":"tujuh","eight":"delapan",
                "nine":"sembilan","ten":"sepuluh",
                "red":"merah","blue":"biru","green":"hijau","yellow":"kuning",
                "white":"putih","black":"hitam","orange":"oranye",
                "purple":"ungu","pink":"merah muda",
            }
            self.phrases = {
                "how are you":"apa kabar","i am fine":"saya baik-baik saja",
                "thank you":"terima kasih","you are welcome":"sama-sama",
                "good morning":"selamat pagi","good afternoon":"selamat siang",
                "good evening":"selamat malam","good night":"selamat malam",
                "i love you":"saya cinta kamu","nice to meet you":"senang bertemu kamu",
                "excuse me":"permisi","i do not know":"saya tidak tahu",
                "i understand":"saya mengerti",
                "i do not understand":"saya tidak mengerti",
                "please help me":"tolong bantu saya",
                "see you later":"sampai nanti","take care":"jaga diri baik-baik",
                "i am hungry":"saya lapar","i am tired":"saya lelah",
                "i am happy":"saya bahagia","i am sad":"saya sedih",
            }
            self.preprocessor = NLPPreprocessor()

        def translate(self, text):
            processed = self.preprocessor.preprocess(text)
            cleaned = processed["cleaned"].lower().strip()
            for phrase, tr in self.phrases.items():
                if phrase in cleaned:
                    cleaned = cleaned.replace(phrase, tr)
            words = cleaned.split()
            out = []
            for w in words:
                punct = ""
                cw = w
                if w and w[-1] in ".,!?;:":
                    punct = w[-1]; cw = w[:-1]
                out.append(self.dictionary.get(cw, cw) + punct)
            result = " ".join(out)
            return result[0].upper() + result[1:] if result else result

    # ── NeuralTranslator ─────────────────────────────────────────────────
    class NeuralTranslator:
        def __init__(self):
            self.model_name = "Helsinki-NLP/opus-mt-en-id"
            self.tokenizer  = None
            self.model      = None
            self._loaded    = False
            self.preprocessor = NLPPreprocessor()
            self._ensure_loaded()

        def _ensure_loaded(self):
            if self._loaded:
                return
            import torch
            from transformers import MarianMTModel, MarianTokenizer
            self.device    = "cuda" if torch.cuda.is_available() else "cpu"
            self.tokenizer = MarianTokenizer.from_pretrained(self.model_name)
            self.model     = MarianMTModel.from_pretrained(self.model_name).to(self.device)
            self.model.eval()
            self._loaded   = True
            log.info("✅ MarianMT model loaded on %s", self.device.upper())

        def translate(self, text):
            import torch
            self._ensure_loaded()
            cleaned = self.preprocessor.preprocess(text)["cleaned"]
            inputs  = self.tokenizer(
                cleaned, return_tensors="pt", padding=True,
                truncation=True, max_length=512
            ).to(self.device)
            with torch.no_grad():
                ids = self.model.generate(**inputs, num_beams=4,
                                          max_length=512, early_stopping=True)
            return self.tokenizer.decode(ids[0], skip_special_tokens=True)

    # ── GoogleAPITranslator ──────────────────────────────────────────────
    class GoogleAPITranslator:
        def __init__(self):
            from deep_translator import GoogleTranslator as GT
            self._gt = GT(source="en", target="id")
            self.preprocessor = NLPPreprocessor()

        def translate(self, text):
            cleaned = self.preprocessor.preprocess(text)["cleaned"]
            return self._gt.translate(cleaned)

    # ── UnifiedTranslationSystem ─────────────────────────────────────────
    class UnifiedTranslationSystem:
        def __init__(self):
            self.preprocessor  = NLPPreprocessor()
            self.dict_engine   = DictionaryTranslator()
            self.neural_engine = NeuralTranslator()
            self._google_ok    = False
            try:
                self.google_engine = GoogleAPITranslator()
                self._google_ok = True
                log.info("✅ Google Translate engine ready")
            except Exception as e:
                log.warning("⚠️  Google Translate unavailable: %s", e)
                self.google_engine = None

        def analyze(self, text: str) -> dict:
            """Full NLP analysis + all three translations."""
            proc         = self.preprocessor.preprocess(text)
            translations = {}

            # 1. Dictionary
            try:
                translations["Dictionary"] = self.dict_engine.translate(text)
            except Exception as e:
                translations["Dictionary"] = f"[Error: {e}]"

            # 2. Neural
            try:
                translations["Neural"] = self.neural_engine.translate(text)
            except Exception as e:
                translations["Neural"] = f"[Error: {e}]"

            # 3. Google
            if self._google_ok and self.google_engine:
                try:
                    translations["Google"] = self.google_engine.translate(text)
                except Exception as e:
                    translations["Google"] = f"[Unavailable: {e}]"
            else:
                translations["Google"] = "[Google Translate offline/unavailable]"

            return {
                "input":          text,
                "cleaned":        proc["cleaned"],
                "word_count":     proc["word_count"],
                "sentence_count": proc["sentence_count"],
                "tokens":         proc["tokens"],
                "translations":   translations,
            }

    # ── Boot the system ──────────────────────────────────────────────────
    translator = UnifiedTranslationSystem()
    log.info("✅ UnifiedTranslationSystem ready")

except Exception:
    log.error("❌ Failed to initialise translation system:\n%s", traceback.format_exc())
    translator = None


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main page."""
    return render_template("index.html")


@app.route("/translate", methods=["POST"])
def translate():
    """
    POST /translate
    Body : { "text": "<English sentence>" }
    Returns full NLP analysis + all three translations as JSON.
    """
    if translator is None:
        return jsonify({"error": "Translation system failed to initialise. Check server logs."}), 503

    # ── Parse request ────────────────────────────────────────────────────
    data = request.get_json(silent=True)
    if not data or "text" not in data:
        return jsonify({"error": "Request body must be JSON with a 'text' field."}), 400

    text = data["text"].strip()
    if not text:
        return jsonify({"error": "The 'text' field must not be empty."}), 400
    if len(text) > 2000:
        return jsonify({"error": "Input exceeds 2000 characters."}), 400

    # ── Translate ────────────────────────────────────────────────────────
    try:
        t0     = _time.perf_counter()
        result = translator.analyze(text)
        result["elapsed_ms"] = round((_time.perf_counter() - t0) * 1000)
        log.info("Translated %d chars in %d ms", len(text), result["elapsed_ms"])
        return jsonify(result)
    except Exception:
        log.error("Translation error:\n%s", traceback.format_exc())
        return jsonify({"error": "An internal error occurred during translation."}), 500


@app.route("/health")
def health():
    """Quick health-check endpoint."""
    return jsonify({"status": "ok", "system_ready": translator is not None})


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False,host="0.0.0.0", port=5000)