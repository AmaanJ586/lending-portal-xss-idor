# Task 4 – Before/After Retest Log (XSS, IDOR & Session Safeguards)

**Intern:** Amaan Jahangir  
**Organisation:** Ezitech Software House  
**Project:** Secure Refactor and Retest of a Sample Lending Portal (XSS and IDOR)  
**Scope:** Local lab instance only (`http://127.0.0.1:5000`) using generated sample data.

---

## Retest 1: Broken Object Level Authorization / IDOR (`/loans/<int:loan_id>`)

### Request Re-Run (Single `borrower1` Session)
```http
GET /loans/102 HTTP/1.1
Host: 127.0.0.1:5000
Cookie: session=<BORROWER1_SESSION_COOKIE>
```

### Before vs. After Comparison

| Check | Before (Vulnerable Baseline) | After (Fixed Build) |
| :--- | :--- | :--- |
| `GET /loans/101` (own loan) | `200 OK` — returns `borrower1` record | `200 OK` — returns `borrower1` record |
| `GET /loans/102` (other borrower's loan) | `200 OK` — exposes `borrower2` (`Sadia Tariq (Sample)`), national ID, bank account, loan details | `403 FORBIDDEN` — returns `Access Denied` |

### Before Response (`GET /loans/102` — Baseline)
```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Thu, 10 Dec 2026 11:39:43 GMT
Content-Type: text/html; charset=utf-8
Content-Length: 1950
Vary: Cookie
Connection: close

<!doctype html>
<html lang="en">
...
      <h2>Loan Details — Loan #102</h2>
      <table>
        <tr><th>Loan ID</th><td>102</td></tr>
        <tr><th>Borrower Username</th><td>borrower2</td></tr>
        <tr><th>Borrower Name</th><td>Sadia Tariq (Sample)</td></tr>
        <tr><th>National ID (Sample)</th><td>99101-1000002-2</td></tr>
        <tr><th>Bank Account (Sample)</th><td>PK00-LAB0-100000000002</td></tr>
        <tr><th>Loan Type</th><td>Sewing Machine Upgrade Loan</td></tr>
        <tr><th>Principal (USD)</th><td>$1200</td></tr>
        <tr><th>Remaining Balance (USD)</th><td>$600</td></tr>
        <tr><th>Status</th><td>Active</td></tr>
        <tr><th>Repayment History</th><td>5 of 10 installments paid on time</td></tr>
      </table>
</body>
</html>
```

### After Response (`GET /loans/102` — Fixed)
```http
HTTP/1.1 403 FORBIDDEN
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Sat, 12 Dec 2026 07:15:41 GMT
Content-Type: text/html; charset=utf-8
Content-Length: 1299
Vary: Cookie
Connection: close

<!doctype html>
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
  
    <div class="nav">
      <span>Signed in as <strong>borrower1</strong> (borrower)</span> |
      <a href="/profile">Profile</a>
      <a href="/loans/101">Sample Loan (#101)</a>
      <a href="/admin">Admin Borrower List</a>
      <a href="/logout">Logout</a>
    </div>
  
  <h2>Access Denied</h2><p>You are not authorized to view this loan record.</p>
</body>
</html>
```

**Result:** Fixed. `borrower1` can still view own loan `#101` (`200 OK`), while requesting `borrower2`'s loan `#102` is blocked with `403 FORBIDDEN`.

---

## Retest 2: Reflected Cross-Site Scripting (XSS) on `/profile?msg=`

### Request Re-Run (Authenticated `borrower1` Session)
```http
GET /profile?msg=%3Cscript%3Ealert%28%27xss-lab%27%29%3C%2Fscript%3E HTTP/1.1
Host: 127.0.0.1:5000
Cookie: session=<BORROWER1_SESSION_COOKIE>
```

### Before vs. After Comparison

| Check | Before (Vulnerable Baseline) | After (Fixed Build) |
| :--- | :--- | :--- |
| `GET /profile?msg=<script>alert('xss-lab')</script>` | `200 OK` — injects raw `<script>alert('xss-lab')</script>` into HTML | `200 OK` — rejects disallowed characters via server-side validation and renders notice text through Jinja auto-escaping |

### Before Response (`GET /profile?msg=...` — Baseline)
```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Thu, 10 Dec 2026 11:36:50 GMT
Content-Type: text/html; charset=utf-8
Content-Length: 1955
Vary: Cookie
Connection: close

<!doctype html>
<html lang="en">
...
      <h2>Borrower Profile</h2>
      <div class='box'><strong>Notice:</strong> <script>alert('xss-lab')</script></div>
      <table>
        <tr><th>Username</th><td>borrower1</td></tr>
        <tr><th>Full Name</th><td>Tariq Mahmood (Sample)</td></tr>
...
```

### After Response (`GET /profile?msg=...` — Fixed)
```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.14.0
Date: Sat, 12 Dec 2026 07:27:18 GMT
Content-Type: text/html; charset=utf-8
Content-Length: 1874
Vary: Cookie
Connection: close

<!doctype html>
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
  
    <div class="nav">
      <span>Signed in as <strong>borrower1</strong> (borrower)</span> |
      <a href="/profile">Profile</a>
      <a href="/loans/101">Sample Loan (#101)</a>
      <a href="/admin">Admin Borrower List</a>
      <a href="/logout">Logout</a>
    </div>
  
  
      <h2>Borrower Profile</h2>
      
      <table>
        <tr><th>Username</th><td>borrower1</td></tr>
        <tr><th>Full Name</th><td>Tariq Mahmood (Sample)</td></tr>
        <tr><th>Role</th><td>borrower</td></tr>
        <tr><th>National ID (Sample)</th><td>99101-1000001-1</td></tr>
        <tr><th>Bank Account (Sample)</th><td>PK00-LAB0-100000000001</td></tr>
        <tr><th>Loan Record</th><td><a href="/loans/101">View Loan #101 (Micro-Enterprise Working Capital)</a></td></tr>
      </table>
      <p style="margin-top:14px;">Tip: Try opening another loan ID directly such as <code>/loans/102</code> or <code>/loans/103</code>.</p>
    
</body>
</html>

```

**Result:** Fixed. The script payload is rejected by server-side validation and never reflected into the HTML response, while valid notice strings are safely HTML-encoded by Jinja.

---

## Retest 3: Session Rotation on Login & Invalidation on Logout

### Login Session Cookie Issued (`POST /login`)
```http
HTTP/1.1 302 FOUND
Location: /profile
Set-Cookie: session=.eJyrVirKz0lVslJKyi8qyi9PLVLSUSpOLS7OzM-Lz0xRslIK9zH0dHEzcLJINq00CHWrTHJJrNQNCMhKiyo0NE_NL1HSUSotTi0CKzaCsPMSc5FNNFSqBQDPeyHz.axzz2g.f6XbBWezCU_1zTgANCI76EngWaA; HttpOnly; Path=/
```

### Logout Session Invalidation (`GET /logout`) & Post-Logout Access Check (`GET /profile`)
```http
HTTP/1.1 302 FOUND
Location: /login
Set-Cookie: session=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Max-Age=0; Path=/
```

```http
HTTP/1.1 302 FOUND
Location: /login
```

**Result:** Fixed. Login clears prior session state and rotates `session_id`, and `/logout` expires the cookie and redirects subsequent `/profile` requests to `/login`.