from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "phishshield_secret_key"

history = []


def detect_phishing(url):

    score = 0

    if url.startswith("http://"):
        score += 1

    if "@" in url:
        score += 1

    if len(url) > 40:
        score += 1

    if url.count("-") >= 2:
        score += 1

    if any(char.isdigit() for char in url):
        score += 1

    if score == 0:
        return "Safe Website", "99%", "Low"

    elif score == 1:
        return "Safe Website", "85%", "Low"

    elif score == 2:
        return "Suspicious Website", "75%", "Medium"

    elif score == 3:
        return "Phishing Website", "90%", "High"

    else:
        return "Phishing Website", "99%", "Very High"


@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    website = ""
    confidence = ""
    risk = ""

    if request.method == "POST":

        if "user" not in session:
            return redirect(url_for("login"))

        website = request.form["website"]

        result, confidence, risk = detect_phishing(website)

        history.append({
            "website": website,
            "result": result,
            "confidence": confidence,
            "risk": risk
        })

    return render_template(
        "index.html",
        result=result,
        website=website,
        confidence=confidence,
        risk=risk
    )


@app.route("/register", methods=["GET", "POST"])
def register():

    if "user" in session:
        return redirect(url_for("dashboard"))

    message = ""

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        connection = sqlite3.connect("database/phishshield.db")
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        existing = cursor.fetchone()

        if existing:

            message = "Email already registered."

        else:

            cursor.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name, email, password)
            )

            connection.commit()

            connection.close()

            return redirect(url_for("login"))

        connection.close()

    return render_template(
        "register.html",
        message=message
    )


@app.route("/login", methods=["GET", "POST"])
def login():

    if "user" in session:
        return redirect(url_for("dashboard"))

    message = ""

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        connection = sqlite3.connect("database/phishshield.db")
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        connection.close()

        if user:

            session["user"] = user[1]

            return redirect(url_for("dashboard"))

        else:

            message = "Invalid Email or Password"

    return render_template(
        "login.html",
        message=message
    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    total_scans = len(history)

    safe_count = sum(
        1 for item in history
        if item["result"] == "Safe Website"
    )

    phishing_count = sum(
        1 for item in history
        if item["result"] == "Phishing Website"
    )

    return render_template(
        "dashboard.html",
        history=history,
        total_scans=total_scans,
        safe_count=safe_count,
        phishing_count=phishing_count,
        username=session["user"]
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/features")
def features():
    return render_template("features.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=True)