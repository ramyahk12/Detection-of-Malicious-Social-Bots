from flask import Flask, render_template, request, redirect, session
import sqlite3
import joblib
import re

app = Flask(__name__)
app.secret_key = "your_secret_key"

# ✅ Load Model + Vectorizer
model = joblib.load("models/model.pkl")
vectorizer = joblib.load("models/vectorizer.pkl")  # ✅ FIXED


############################################
# ✅ URL EXTRACTION FUNCTION
############################################
def extract_urls(text):
    url_pattern = r'(https?://[^\s]+)'
    return re.findall(url_pattern, text)


############################################
# ✅ ADVANCED URL SAFETY CHECK FUNCTION
############################################
def check_url_safety(url):
    reasons = []
    malicious = False

    bad_tlds = [".xyz", ".top", ".gq", ".ml", ".tk", ".info", ".click", ".win"]
    scam_keywords = ["free", "win", "offer", "gift", "click", "reward", "bonus", "claim"]
    shorteners = ["bit.ly", "tinyurl", "goo.gl", "t.co", "shorturl", "is.gd"]

    # 1. Suspicious TLDs
    if any(url.endswith(tld) for tld in bad_tlds):
        malicious = True
        reasons.append("Suspicious domain extension")

    # 2. Scam keywords
    if any(kw in url.lower() for kw in scam_keywords):
        malicious = True
        reasons.append("Contains spam/scam keyword")

    # 3. Very long URLs
    if len(url) > 70:
        malicious = True
        reasons.append("URL is unusually long")

    # 4. Shortened URLs
    if any(s in url.lower() for s in shorteners):
        malicious = True
        reasons.append("Shortened URL detected")

    return malicious, reasons


############################################
# ✅ HOME PAGE
############################################
@app.route("/")
def home():
    return render_template("index.html")


############################################
# ✅ PREDICTION ROUTE
############################################
@app.route("/predict", methods=["POST"])
def predict():
    text = request.form["tweet"]

    # ✅ Clean input to avoid \r\n issues
    clean_text = text.strip().replace("\r", "").replace("\n", "")

    # ✅ Convert text → TF-IDF vector
    X = vectorizer.transform([clean_text])

    # ✅ ML Prediction
    prediction = model.predict(X)[0]
    confidence_score = model.predict_proba(X)[0][prediction]

    result = "Bot" if prediction == 1 else "Human"
    confidence = f"{confidence_score * 100:.2f}%"

    # ✅ URL Detection
    urls = extract_urls(clean_text)
    url_results = []
    for u in urls:
        malicious, reasons = check_url_safety(u)
        url_results.append({
            "url": u,
            "malicious": malicious,
            "reasons": reasons
        })

    # ✅ Save Prediction to DB
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO predictions (tweet, prediction, confidence) VALUES (?, ?, ?)",
                (clean_text, result, confidence))
    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        tweet=clean_text,
        result=result,
        confidence=confidence,
        urls_found=len(urls),
        url_results=url_results
    )


############################################
# ✅ USER REGISTER
############################################
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("app.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email, password))
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


############################################
# ✅ USER LOGIN
############################################
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("app.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = user[1]
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


############################################
# ✅ ADMIN LOGIN
############################################
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["admin"] = True
            return redirect("/admin/dashboard")
        else:
            return render_template("admin_login.html", error="Incorrect admin credentials")

    return render_template("admin_login.html")


############################################
# ✅ ADMIN DASHBOARD
############################################
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect("/admin/login")

    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    cur.execute("SELECT id, tweet, prediction, confidence, created_at FROM predictions")
    preds = cur.fetchall()
    conn.close()

    formatted = []
    for p in preds:
        formatted.append({
            "id": p[0],
            "tweet": p[1],
            "prediction": p[2],
            "confidence": p[3],
            "created_at": p[4]
        })

    return render_template("admin_dashboard.html", preds=formatted)


############################################
# ✅ LOGOUT
############################################
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


############################################
# ✅ RUN APP
############################################
if __name__ == "__main__":
    app.run(debug=True)
