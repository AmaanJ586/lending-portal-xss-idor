# Secure Coding Note – Lending Portal Remediation

**Project:** Secure Refactor and Retest of a Sample Lending Portal (XSS and IDOR)  
**Target File:** `app/app.py`

This note summarizes each security fix applied to the sample microfinance portal and how the safeguards work together.

---

## 1. Reflected XSS Remediation (Output Encoding + Input Validation)
- **What was wrong:** The `/profile` route took the `msg` query parameter and inserted it directly into an HTML f-string (`<div class='box'><strong>Notice:</strong> {raw_msg}</div>`), allowing `<script>` tags to run in the user's browser.
- **How it was fixed:**
  - **Output Encoding:** Notice text is rendered through Jinja's `render_template_string("... {{ notice_msg }} ...", notice_msg=raw_msg)` without `| safe`, so characters like `<`, `>`, `&`, and quotes are automatically HTML-escaped.
  - **Server-Side Input Validation:** Before rendering, `msg` is trimmed, capped at 120 characters, and checked against a strict character allowlist (`[A-Za-z0-9 .,!?_-]*`). Inputs containing angle brackets or disallowed symbols are discarded.

## 2. IDOR / Broken Object Level Authorization Remediation
- **What was wrong:** `/loans/<int:loan_id>` looked up any loan by numeric ID and returned the full borrower record without checking who was logged in.
- **How it was fixed:** After querying the loan record, the route verifies that either `session.get("role") == "admin"` or `loan["borrower_id"] == session.get("user_id")`. Any unauthorized borrower request immediately receives HTTP `403 Forbidden`.

## 3. Parameterized SQLite Queries
- **What was wrong:** String-built SQL queries risk SQL injection if user-supplied values are ever concatenated into query strings.
- **How it was fixed:** Every database query in `app/app.py` uses parameterized `?` placeholders (`conn.execute("... WHERE id = ?", (value,))`), keeping SQL structure separate from user input.

## 4. Session Safeguards (Rotation on Login & Invalidation on Logout)
- **What was wrong:** Reusing pre-login session state or leaving stale cookies valid after logout exposes accounts to session fixation and unauthorized reuse.
- **How it was fixed:**
  - **Login Rotation:** On valid credentials, `/login` calls `session.clear()` and generates a fresh `secrets.token_urlsafe(24)` value in `session["session_id"]` before storing user identity fields.
  - **Logout Invalidation:** `/logout` pops `session_id`, calls `session.clear()`, and expires the `session` cookie (`Max-Age=0; Expires=Thu, 01 Jan 1970 00:00:00 GMT`), forcing any follow-up request to `/profile` back to `/login`.