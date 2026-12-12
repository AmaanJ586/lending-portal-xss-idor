import os
import re
import secrets
import sqlite3
import logging
from datetime import datetime, timezone
from flask import Flask, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = "dev-lending-baseline-secret"  # intentionally weak for local baseline only

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "portal.db")

LOG_DIR = os.path.join(BASE_DIR, "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)
ACCESS_LOG_PATH = os.path.join(LOG_DIR, "access.log")

access_logger = logging.getLogger("portal_access")
access_logger.setLevel(logging.INFO)
if not access_logger.handlers:
    fh = logging.FileHandler(ACCESS_LOG_PATH, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(message)s"))
    access_logger.addHandler(fh)


@app.after_request
def log_request(response):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ip = request.remote_addr or "-"
    user = session.get("username") or "anon"
    full_path = request.full_path.rstrip("?")
    access_logger.info(
        f'{ts} ip={ip} user={user} method={request.method} path="{full_path}" status={response.status_code}'
    )
    return response

app.secret_key = "dev-lending-baseline-secret"  # intentionally weak for local baseline only

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "portal.db")

BASE_LAYOUT = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Microfinance Borrower Portal (Lab Baseline)</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 32px; max-width: 920px; }
    .banner { background: #fff3cd; border: 1px solid #ffe69c; padding: 10px 14px; margin-bottom: 18px; }
    .nav { margin-bottom: 20px; padding-bottom: 10px; border-bottom: 1px solid #ddd; }
    .nav a { margin-right: 14px; }
    table { border-collapse: collapse; width: 100%; margin-top: 12px; }
    th, td { border: 1px solid #ccc; padding: 8px 10px; text-align: left; }
    th { background: #f4f4f4; }
    .error { color: #b00020; font-weight: bold; }
    .box { background: #f9f9f9; border: 1px solid #ddd; padding: 14px; margin-top: 12px; }
  </style>
</head>
<body>
  <div class="banner">
    <strong>Local Lab Only:</strong> Fictional microfinance borrower portal using generated sample data.
  </div>
  {% if session.get("user_id") %}
    <div class="nav">
      <span>Signed in as <strong>{{ session.get("username") }}</strong> ({{ session.get("role") }})</span> |
      <a href="{{ url_for('profile') }}">Profile</a>
      <a href="{{ url_for('loan_detail', loan_id=101) }}">Sample Loan (#101)</a>
      <a href="{{ url_for('admin_list') }}">Admin Borrower List</a>
      <a href="{{ url_for('logout') }}">Logout</a>
    </div>
  {% endif %}
  {{ body_html | safe }}
</body>
</html>
"""


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def render_page(body_html):
    return render_template_string(BASE_LAYOUT, body_html=body_html)


@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("profile"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error_html = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        conn.close()

        if user:
            session.clear()
            session["session_id"] = secrets.token_urlsafe(24)
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("profile"))
        error_html = '<p class="error">Invalid username or password.</p>'

    form_html = f"""
      <h2>Borrower &amp; Staff Login</h2>
      {error_html}
      <form method="post">
        <p><label>Username:<br><input type="text" name="username" required></label></p>
        <p><label>Password:<br><input type="password" name="password" required></label></p>
        <p><button type="submit">Log In</button></p>
      </form>
      <p>Sample borrower login example: <code>borrower1</code> / <code>Pass@101</code> (or <code>admin</code> / <code>Admin@123</code>)</p>
    """
    return render_page(form_html)


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?",
        (session["user_id"],),
    ).fetchone()
    loan = conn.execute(
        "SELECT * FROM loans WHERE borrower_id = ?",
        (session["user_id"],),
    ).fetchone()
    conn.close()

    # Deliberate baseline flaw #1: Reflected XSS via unescaped 'msg' query parameter
    raw_msg = request.args.get("msg", "").strip()
    if len(raw_msg) > 120 or not re.fullmatch(r"[A-Za-z0-9 .,!?_-]*", raw_msg):
        raw_msg = ""

    notice_html = ""
    if raw_msg:
        notice_html = render_template_string(
            "<div class='box'><strong>Notice:</strong> {{ notice_msg }}</div>",
            notice_msg=raw_msg,
        )

    loan_link_html = (
        f'<a href="/loans/{loan["id"]}">View Loan #{loan["id"]} ({loan["loan_type"]})</a>'
        if loan
        else "No direct borrower loan assigned"
    )

    body = f"""
      <h2>Borrower Profile</h2>
      {notice_html}
      <table>
        <tr><th>Username</th><td>{user["username"]}</td></tr>
        <tr><th>Full Name</th><td>{user["full_name"]}</td></tr>
        <tr><th>Role</th><td>{user["role"]}</td></tr>
        <tr><th>National ID (Sample)</th><td>{user["national_id"]}</td></tr>
        <tr><th>Bank Account (Sample)</th><td>{user["bank_account"]}</td></tr>
        <tr><th>Loan Record</th><td>{loan_link_html}</td></tr>
      </table>
      <p style="margin-top:14px;">Tip: Try opening another loan ID directly such as <code>/loans/102</code> or <code>/loans/103</code>.</p>
    """
    return render_page(body)


@app.route("/loans/<int:loan_id>")
def loan_detail(loan_id):
    if not session.get("user_id"):
        return redirect(url_for("login"))
    
    conn = get_db()
    # Deliberate baseline flaw #2: IDOR — no check verifying loan belongs to session["user_id"] or role == "admin"
    loan = conn.execute(
        """
        SELECT loans.*, users.username, users.full_name, users.national_id, users.bank_account
        FROM loans
        JOIN users ON loans.borrower_id = users.id
        WHERE loans.id = ?
        """,
        (loan_id,),
    ).fetchone()
    conn.close()

    if not loan:
            return render_page("<h2>Loan Not Found</h2><p>No loan record exists with that ID.</p>"), 404
    
    if session.get("role") != "admin" and loan["borrower_id"] != session.get("user_id"):
            return render_page("<h2>Access Denied</h2><p>You are not authorized to view this loan record.</p>"), 403
        

    body = f"""
      <h2>Loan Details — Loan #{loan["id"]}</h2>
      <table>
        <tr><th>Loan ID</th><td>{loan["id"]}</td></tr>
        <tr><th>Borrower Username</th><td>{loan["username"]}</td></tr>
        <tr><th>Borrower Name</th><td>{loan["full_name"]}</td></tr>
        <tr><th>National ID (Sample)</th><td>{loan["national_id"]}</td></tr>
        <tr><th>Bank Account (Sample)</th><td>{loan["bank_account"]}</td></tr>
        <tr><th>Loan Type</th><td>{loan["loan_type"]}</td></tr>
        <tr><th>Principal (USD)</th><td>${loan["principal_usd"]}</td></tr>
        <tr><th>Remaining Balance (USD)</th><td>${loan["balance_usd"]}</td></tr>
        <tr><th>Status</th><td>{loan["status"]}</td></tr>
        <tr><th>Repayment History</th><td>{loan["repayment_history"]}</td></tr>
      </table>
    """
    return render_page(body)


@app.route("/admin")
def admin_list():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    conn = get_db()
    rows = conn.execute(
        """
        SELECT users.id AS user_id, users.username, users.role, users.full_name,
               users.national_id, users.bank_account,
               loans.id AS loan_id, loans.loan_type, loans.balance_usd, loans.status
        FROM users
        LEFT JOIN loans ON loans.borrower_id = users.id
        ORDER BY users.id ASC
        """
    ).fetchall()
    conn.close()

    table_rows = ""
    for r in rows:
        loan_cell = (
            f'<a href="/loans/{r["loan_id"]}">#{r["loan_id"]}</a> — {r["loan_type"]} (${r["balance_usd"]}, {r["status"]})'
            if r["loan_id"]
            else "—"
        )
        table_rows += f"""
          <tr>
            <td>{r["user_id"]}</td>
            <td>{r["username"]}</td>
            <td>{r["full_name"]}</td>
            <td>{r["national_id"]}</td>
            <td>{r["bank_account"]}</td>
            <td>{loan_cell}</td>
          </tr>
        """

    body = f"""
      <h2>Sample Borrowers &amp; Loans Directory</h2>
      <table>
        <tr>
          <th>ID</th>
          <th>Username</th>
          <th>Full Name</th>
          <th>National ID</th>
          <th>Bank Account</th>
          <th>Loan</th>
        </tr>
        {table_rows}
      </table>
    """
    return render_page(body)


@app.route("/logout")
def logout():
    session.pop("session_id", None)
    session.clear()
    resp = redirect(url_for("login"))
    cookie_name = app.config.get("SESSION_COOKIE_NAME", "session")
    resp.delete_cookie(cookie_name, path="/")
    resp.set_cookie(cookie_name, "", expires=0, max_age=0, path="/")
    return resp


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)