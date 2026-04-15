from flask import Flask, request, redirect, session
import threading
import asyncio
import bot
import os

# 🔐 ENV VARIABLES (Render-safe)
TOKEN = os.getenv("TOKEN")
PASSWORD = "monkeyadmin"

app = Flask(__name__)
app.secret_key = "supersecretkey"

# 🧠 START BOT SAFELY
def start_bot():
    if TOKEN:
        bot.run_bot(TOKEN)
    else:
        print("❌ TOKEN not found in environment variables!")

threading.Thread(target=start_bot, daemon=True).start()

# 🎨 UI
STYLE = """
<style>
body {
    background:#111;
    color:white;
    font-family:Arial;
    display:flex;
    justify-content:center;
    align-items:center;
    height:100vh;
}

.box {
    width:300px;
    background:#1c1c1c;
    padding:20px;
    border-radius:10px;
    text-align:center;
    box-shadow:0 0 10px #00ff88;
}

input {
    width:90%;
    padding:10px;
    margin:5px;
    border:none;
    border-radius:5px;
}

button {
    width:95%;
    padding:10px;
    margin-top:5px;
    border:none;
    border-radius:5px;
    background:#00ff88;
    cursor:pointer;
}

a { color:#00ff88; }
</style>
"""

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["password"] == PASSWORD:
            session["auth"] = True
            return redirect("/")
        return "Wrong password ❌"

    return STYLE + """
    <div class="box">
        <h2>Login</h2>
        <form method="post">
            <input name="password" type="password" placeholder="Password">
            <button>Login</button>
        </form>
    </div>
    """

# ---------------- DASHBOARD ----------------
@app.route("/")
def home():
    if not session.get("auth"):
        return redirect("/login")

    return STYLE + """
    <div class="box">
        <h2>🦍 Bot Panel</h2>

        <form action="/role" method="post">
            <input name="role" placeholder="Role name">
            <button>Set Role</button>
        </form>

        <form action="/send" method="post">
            <input name="channel" placeholder="Channel ID">
            <input name="message" placeholder="Message">
            <button>Send</button>
        </form>

        <a href="/logout">Logout</a>
    </div>
    """

# ---------------- ROLE ----------------
@app.route("/role", methods=["POST"])
def role():
    bot.CONFIG["role_name"] = request.form["role"]
    return redirect("/")

# ---------------- SEND ----------------
@app.route("/send", methods=["POST"])
def send():
    if not session.get("auth"):
        return redirect("/login")

    channel = request.form["channel"]
    message = request.form["message"]

    future = asyncio.run_coroutine_threadsafe(
        bot.send_message(channel, message),
        bot.bot.loop
    )

    future.result()
    return redirect("/")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)