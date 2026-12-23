import os
import sqlite3
from datetime import datetime
from functools import wraps
from flask import (
    Flask, request, redirect, url_for, session,
    send_from_directory, render_template_string, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-in-production")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "my audio")
DB_PATH = os.path.join(BASE_DIR, "users.db")
ALLOWED_EXTENSIONS = {".mp3", ".wav", ".ogg", ".m4a", ".webm"}

os.makedirs(AUDIO_DIR, exist_ok=True)


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            flash("Please login first to upload audio.")
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return decorated


def get_audio_files():
    if not os.path.exists(AUDIO_DIR):
        return []
    files = []
    for name in sorted(os.listdir(AUDIO_DIR)):
        full_path = os.path.join(AUDIO_DIR, name)
        if os.path.isfile(full_path):
            ext = os.path.splitext(name)[1].lower()
            if ext in ALLOWED_EXTENSIONS:
                files.append(name)
    return files


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Fanny Mim Free Download</title>
   <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5727672126572675"
       crossorigin="anonymous"></script>
  <style>
    :root {
      --bg1: #ff4ecd;
      --bg2: #7b2cbf;
      --bg3: #00bbf9;
      --card: rgba(255, 255, 255, 0.14);
      --text: #ffffff;
    }
    * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
    body {
      margin: 0;
      min-height: 100vh;
      color: var(--text);
      background: linear-gradient(-45deg, var(--bg1), var(--bg2), var(--bg3), #fee440);
      background-size: 400% 400%;
      animation: bgMove 10s ease infinite;
      display: flex;
      flex-direction: column;
    }
    @keyframes bgMove {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }
    header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 22px;
      background: rgba(15, 10, 35, 0.55);
      backdrop-filter: blur(10px);
      position: sticky;
      top: 0;
      z-index: 50;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 800;
      font-size: 1.2rem;
      text-decoration: none;
      color: #fff;
    }
    .brand svg {
      width: 38px;
      height: 38px;
      animation: wobble 2.4s infinite ease-in-out;
    }
    @keyframes wobble {
      0%, 100% { transform: rotate(-6deg) scale(1); }
      50% { transform: rotate(6deg) scale(1.08); }
    }
    .controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }
    select, button, .btn, input {
      border: none;
      border-radius: 10px;
      padding: 9px 14px;
      font-weight: 600;
      cursor: pointer;
    }
    select, input {
      background: rgba(255,255,255,0.92);
      color: #111;
    }
    button, .btn {
      background: #fee440;
      color: #111;
      text-decoration: none;
      transition: transform 0.15s ease;
    }
    button:hover, .btn:hover { transform: translateY(-2px) scale(1.03); }
    .btn-secondary { background: #00f5d4; color: #111; }
    .btn-danger { background: #ff595e; color: #fff; }

    main { flex: 1; padding: 24px; max-width: 1100px; width: 100%; margin: 0 auto; }
    .flash {
      background: rgba(0,0,0,0.65);
      border-left: 5px solid #fee440;
      padding: 12px 16px;
      border-radius: 8px;
      margin-bottom: 16px;
    }
    .upload-box {
      background: rgba(15, 10, 35, 0.5);
      padding: 16px;
      border-radius: 16px;
      margin-bottom: 22px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
      gap: 18px;
    }
    .card {
      position: relative;
      background: var(--card);
      backdrop-filter: blur(12px);
      border: 2px solid rgba(255,255,255,0.28);
      border-radius: 18px;
      padding: 16px;
      animation: cardPop 3.2s ease-in-out infinite;
    }
    .card:nth-child(odd) { animation-delay: 0.4s; }
    @keyframes cardPop {
      0%, 100% { transform: translateY(0px); box-shadow: 0 8px 20px rgba(0,0,0,0.2); }
      50% { transform: translateY(-6px); box-shadow: 0 14px 26px rgba(254,228,64,0.28); }
    }
    .card-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
      margin-bottom: 10px;
    }
    .title { font-weight: 700; word-break: break-word; }
    .menu-wrap { position: relative; }
    .dots-btn {
      background: rgba(255,255,255,0.2);
      color: #fff;
      padding: 6px 10px;
      border-radius: 8px;
      font-size: 1.1rem;
      line-height: 1;
    }
    .menu-dropdown {
      display: none;
      position: absolute;
      right: 0;
      top: 36px;
      background: #1b1438;
      border: 1px solid rgba(255,255,255,0.25);
      border-radius: 10px;
      min-width: 150px;
      z-index: 20;
      overflow: hidden;
    }
    .menu-dropdown.open { display: block; }
    .menu-dropdown a {
      display: block;
      padding: 10px 14px;
      color: #fff;
      text-decoration: none;
      font-size: 0.92rem;
    }
    .menu-dropdown a:hover { background: #ff4ecd; }
    audio { width: 100%; margin-top: 6px; }

    .auth-box {
      max-width: 400px;
      margin: 30px auto;
      background: rgba(15, 10, 35, 0.72);
      padding: 24px;
      border-radius: 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    footer {
      text-align: center;
      padding: 16px;
      background: rgba(15, 10, 35, 0.65);
      font-size: 0.95rem;
    }
  </style>
</head>
<body>
  <header>
    <a class="brand" href="{{ url_for('home') }}">
      <svg viewBox="0 0 64 64" fill="none" aria-hidden="true">
        <circle cx="32" cy="32" r="30" fill="#fee440"/>
        <circle cx="22" cy="26" r="5" fill="#111"/>
        <circle cx="42" cy="26" r="5" fill="#111"/>
        <path d="M18 40c5 11 23 11 28 0" stroke="#ff006e" stroke-width="5" stroke-linecap="round"/>
      </svg>
      <span>Fanny Mim Free Download</span>
    </a>

    <div class="controls">
      <select id="langSelect" onchange="applyLang(this.value)" aria-label="Language">
        <option value="en">English</option>
        <option value="bn">বাংলা</option>
        <option value="hi">हिन्दी</option>
        <option value="es">Español</option>
        <option value="fr">Français</option>
        <option value="ar">العربية</option>
        <option value="ja">日本語</option>
      </select>

      {% if session.get("user") %}
        <span style="font-weight:700;">Hi, {{ session.get("user") }}</span>
        <a class="btn btn-danger" href="{{ url_for('logout') }}" data-i18n="logout">Logout</a>
      {% else %}
        <a class="btn" href="{{ url_for('login_page') }}" data-i18n="login">Login</a>
        <a class="btn btn-secondary" href="{{ url_for('signup_page') }}" data-i18n="signup">Signup</a>
      {% endif %}
    </div>
  </header>

  <main>
    {% for msg in get_flashed_messages() %}
      <div class="flash">{{ msg }}</div>
    {% endfor %}

    {% if mode == "home" %}
      {% if session.get("user") %}
        <form class="upload-box" action="{{ url_for('upload_audio') }}" method="POST" enctype="multipart/form-data">
          <input type="file" name="audio_file" accept=".mp3,.wav,.ogg,.m4a,.webm" required />
          <button type="submit" data-i18n="upload">Upload to my audio</button>
        </form>
      {% endif %}

      <div class="grid">
        {% for fname in files %}
          <div class="card">
            <div class="card-top">
              <div class="title">{{ fname }}</div>
              <div class="menu-wrap">
                <button type="button" class="dots-btn" onclick="toggleMenu(this)" aria-label="More options">⋮</button>
                <div class="menu-dropdown">
                  <a href="{{ url_for('download_audio', filename=fname) }}" download data-i18n="download">Download</a>
                </div>
              </div>
            </div>
            <audio controls preload="none">
              <source src="{{ url_for('stream_audio', filename=fname) }}" />
            </audio>
          </div>
        {% else %}
          <p data-i18n="empty">No audio files found in "my audio" folder yet.</p>
        {% endfor %}
      </div>

    {% elif mode == "login" %}
      <form class="auth-box" method="POST">
        <h2 data-i18n="login">Login</h2>
        <input type="text" name="username" placeholder="Username" required />
        <input type="password" name="password" placeholder="Password" required />
        <button type="submit" data-i18n="login">Login</button>
      </form>

    {% elif mode == "signup" %}
      <form class="auth-box" method="POST">
        <h2 data-i18n="signup">Signup</h2>
        <input type="text" name="username" placeholder="Username" required />
        <input type="password" name="password" placeholder="Password" required />
        <button type="submit" data-i18n="signup">Signup</button>
      </form>
    {% endif %}
  </main>

  <footer>
    © {{ year }} Fanny Mim Free Download — Developed by <strong>{{ developer_name }}</strong>
  </footer>

  <script>
    const I18N = {
      en: { login: "Login", signup: "Signup", logout: "Logout", download: "Download", upload: "Upload to my audio", empty: 'No audio files found in "my audio" folder yet.' },
      bn: { login: "লগইন", signup: "সাইনআপ", logout: "লগআউট", download: "ডাউনলোড", upload: "my audio ফোল্ডারে আপলোড", empty: '"my audio" ফোল্ডারে এখনো কোনো অডিও নেই।' },
      hi: { login: "लॉगिन", signup: "साइनअप", logout: "लॉगआउट", download: "डाउनलोड", upload: "my audio में अपलोड करें", empty: '"my audio" फ़ोल्डर में अभी कोई ऑडियो नहीं है।' },
      es: { login: "Iniciar sesión", signup: "Registrarse", logout: "Cerrar sesión", download: "Descargar", upload: "Subir a my audio", empty: 'Aún no hay archivos en "my audio".' },
      fr: { login: "Connexion", signup: "Inscription", logout: "Déconnexion", download: "Télécharger", upload: "Envoyer vers my audio", empty: 'Aucun fichier dans "my audio".' },
      ar: { login: "تسجيل الدخول", signup: "إنشاء حساب", logout: "تسجيل الخروج", download: "تحميل", upload: "رفع إلى my audio", empty: 'لا توجد ملفات صوتية في مجلد "my audio".' },
      ja: { login: "ログイン", signup: "サインアップ", logout: "ログアウト", download: "ダウンロード", upload: "my audio にアップロード", empty: '"my audio" フォルダに音声がありません。' }
    };

    function applyLang(lang) {
      localStorage.setItem("site_lang", lang);
      document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
      const dict = I18N[lang] || I18N.en;
      document.querySelectorAll("[data-i18n]").forEach(el => {
        const key = el.getAttribute("data-i18n");
        if (dict[key]) el.textContent = dict[key];
      });
    }

    function toggleMenu(btn) {
      const menu = btn.nextElementSibling;
      document.querySelectorAll(".menu-dropdown.open").forEach(m => {
        if (m !== menu) m.classList.remove("open");
      });
      menu.classList.toggle("open");
    }

    document.addEventListener("click", (e) => {
      if (!e.target.closest(".menu-wrap")) {
        document.querySelectorAll(".menu-dropdown.open").forEach(m => m.classList.remove("open"));
      }
    });

    const savedLang = localStorage.getItem("site_lang") || "en";
    document.getElementById("langSelect").value = savedLang;
    applyLang(savedLang);
  </script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(
        HTML_TEMPLATE,
        mode="home",
        files=get_audio_files(),
        year=datetime.now().year,
        developer_name="Your Name",  # এখানে আপনার নাম লিখুন
    )


@app.route("/stream/<path:filename>")
def stream_audio(filename):
    return send_from_directory(AUDIO_DIR, filename, as_attachment=False)


@app.route("/download/<path:filename>")
def download_audio(filename):
    return send_from_directory(AUDIO_DIR, filename, as_attachment=True)


@app.route("/upload", methods=["POST"])
@login_required
def upload_audio():
    file = request.files.get("audio_file")
    if not file or not file.filename:
        flash("No file selected.")
        return redirect(url_for("home"))
    safe_name = secure_filename(file.filename)
    ext = os.path.splitext(safe_name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        flash("Unsupported audio format.")
        return redirect(url_for("home"))
    file.save(os.path.join(AUDIO_DIR, safe_name))
    flash(f"Uploaded {safe_name} to 'my audio'.")
    return redirect(url_for("home"))


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        row = c.fetchone()
        conn.close()
        if row and check_password_hash(row[0], password):
            session["user"] = username
            flash("Logged in successfully.")
            return redirect(url_for("home"))
        flash("Invalid username or password.")
    return render_template_string(
        HTML_TEMPLATE,
        mode="login",
        files=[],
        year=datetime.now().year,
        developer_name="Your Name",
    )


@app.route("/signup", methods=["GET", "POST"])
def signup_page():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or len(password) < 4:
            flash("Username required and password must be at least 4 characters.")
            return redirect(url_for("signup_page"))
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        try:
            c.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            conn.commit()
            session["user"] = username
            flash("Account created!")
            return redirect(url_for("home"))
        except sqlite3.IntegrityError:
            flash("Username already exists.")
        finally:
            conn.close()
    return render_template_string(
        HTML_TEMPLATE,
        mode="signup",
        files=[],
        year=datetime.now().year,
        developer_name="Your Name",
    )
from flask import Response

ADS_TXT_CONTENT = "google.com, pub-5727672126572675, DIRECT, f08c47fec0942fa0\n"

@app.route("/ads.txt")
def ads_txt():
    return Response(ADS_TXT_CONTENT, mimetype="text/plain; charset=utf-8")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
