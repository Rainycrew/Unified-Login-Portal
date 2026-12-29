English | [简体中文](README.zh-CN.md)

#  Unified Login Portal

[![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Vanilla JS](https://img.shields.io/badge/frontend-vanilla%20JS-f7df1e)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/Rainycrew/Unified-Login-Portal?display_name=tag)](https://github.com/Rainycrew/Unified-Login-Portal/releases)

A ready-to-use **unified login portal + SSO (single sign-on) platform**. Users register and log in once, then access every integrated third-party app without logging in again. It supports tiered access control (User / SVIP / Admin), and provides an online-customizable login-state widget system — third-party sites integrate with just a few lines of code.

Built on **FastAPI + SQLite + SMTP**, with a separated frontend that has zero framework dependencies (vanilla HTML/CSS/JS), making it lightweight to deploy and easy to extend.

---

## Preview

![Unified login portal](docs/screenshots/portal-login.png)

![Admin email template manager](docs/screenshots/portal-admin.png)

[▶ Watch the HowToUse demo video](HowToUse.mp4) · [简体中文说明](README.zh-CN.md)

---

## Features

- **Account system**: username/email login, email-verification registration (username + name + email + image captcha + email code double-check), password reset, remember-me (30 days)
- **Security**: PBKDF2-SHA256 salted password hashing (never plaintext), image captcha, signed session tokens, login rate limiting, token revocation, constant-time admin key comparison
- **User tiers**: Lv1 User / Lv2 SVIP / Lv3 Admin, adjustable from the admin panel
- **Admin panel**: four modules — Users, Email Templates, Apps, Integration Styles
- **SSO single sign-on**: OAuth2 authorization-code (simplified) flow, one-time code + App Secret exchange
- **Tiered access control**: each app can set a minimum required level; checked at authorization, denied automatically when insufficient
- **App gallery**: after login, shows only apps accessible at the user's level; locked ones grayed out
- **Integration style system**: 4 preset styles + online HTML/CSS editing with live preview, stored in DB, one-click switching per app
- **Minimal integration**: `sso-client.js` universal script, a few lines to integrate, with login-success callback
- **Login redirect**: unauthenticated access → portal login → auto redirect back (preserving query params and hash)
- **i18n**: Chinese/English toggle for the login page and admin panel

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | FastAPI · SQLAlchemy 2.0 · SQLite · pydantic-settings |
| Security | hashlib (PBKDF2-SHA256) · itsdangerous (session signing) |
| Email | SMTP (Alibaba Cloud enterprise mail) · Jinja2 templates |
| Frontend | Vanilla HTML / CSS / JavaScript (zero frameworks) |
| Deployment | uvicorn |

---

## Project Structure

```text
Unified-Login-Portal/
├── HowToUse.mp4                 # Demo walkthrough
├── LICENSE
├── README.md · README.zh-CN.md
├── requirements.txt             # Runtime dependencies (install from repo root)
└── MainProgram/                 # Application root (run.py lives here)
    ├── run.py                   # Entry point (uvicorn, port 5000)
    ├── .env.example             # Config template (copy to MainProgram/.env)
    ├── .env                     # Local secrets — never committed
    ├── backend/
    │   ├── main.py              # FastAPI app + page routes
    │   ├── config.py            # Settings loaded from MainProgram/.env
    │   ├── database.py          # SQLAlchemy engine, sessions, lightweight migration
    │   ├── models.py            # ORM models
    │   ├── schemas.py           # Pydantic request/response schemas
    │   ├── security.py          # Password hashing + signed session tokens
    │   ├── captcha.py           # Image captcha
    │   ├── mailer.py            # SMTP mail + Jinja2 template rendering
    │   ├── services.py          # Business services
    │   ├── seed.py              # Email templates / demo app / preset styles
    │   ├── deps.py              # FastAPI dependencies
    │   └── routers/             # auth · admin · apps · email_templates · sso · sso_styles
    ├── pages/                   # Login, dashboard, admin, SSO demo, sample sites
    ├── static/                  # Vanilla CSS / JS (incl. sso-client.js)
    ├── IMGURL/                  # Static images
    └── portal.db                # Local SQLite database (keep production data private)
```


---

## Getting Started

Run the commands below from the **repository root** unless noted. Python 3.10+ is recommended.

### 1. Install dependencies

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure `MainProgram/.env`

Copy the template and replace every placeholder. Never commit the real `.env`.

```bash
cp MainProgram/.env.example MainProgram/.env
# Windows PowerShell: Copy-Item MainProgram\.env.example MainProgram\.env
```

The important settings are:

```env
SECRET_KEY=replace-with-a-long-random-secret

# Optional for local development: leave username and password blank to show verification codes in the UI
SMTP_HOST=smtp.qiye.aliyun.com
SMTP_PORT=465
SMTP_USE_SSL=true
SMTP_USERNAME=
SMTP_PASSWORD=

ADMIN_USERNAME=admin
ADMIN_PASSWORD=replace-with-a-strong-admin-password
ADMIN_CONTACT_EMAIL=admin@example.com
ADMIN_SECRET_KEY=
```

> Alibaba Cloud free domain email uses `smtp.qiye.aliyun.com`. For port 587, set `SMTP_USE_SSL=false` and `SMTP_USE_TLS=true`.
> Leave **both** `SMTP_USERNAME` and `SMTP_PASSWORD` empty to use dev mode: the code is shown in a UI toast and returned in the response's `dev_code` field for local testing. Setting only the username is not dev mode — it attempts SMTP login. For production, fill in both with real mailbox credentials (usually an SMTP authorization code).

### 3. Run

```bash
python MainProgram/run.py
# or
cd MainProgram
uvicorn backend.main:app --reload --port 5000
```

Access:

| Page | URL |
| --- | --- |
| Login portal | http://127.0.0.1:5000 |
| Admin panel | http://127.0.0.1:5000/admin |
| SSO demo | http://127.0.0.1:5000/sso-demo |
| API docs | http://127.0.0.1:5000/docs |

---

## SSO Single Sign-On (third-party integration)

The portal acts as the identity provider (OAuth2 authorization-code simplified flow). Third-party sites do not store passwords; they only trust the portal's login state.

### Option 1: Frontend minimal integration (a few lines)

Include the universal script and initialize it. The login-state widget style is configured centrally in the portal admin panel:

```html
<script src="http://portal-host/static/js/sso-client.js"></script>
<script>
SSO.init({
  app_id: "your-app-id",
  app_secret: "your-app-secret",   // demo only; use Option 2 in production
  redirect_uri: "this-page-url",
  onSuccess: function(user) {      // login-success callback
    console.log(user.name);        // display name
    console.log(user.level);       // 1=User, 2=SVIP, 3=Admin
    console.log(user.username);    // username
    console.log(user.email);       // email
  }
});
</script>
```

The script automatically: redirects to the portal when unauthenticated → redirects back after login → exchanges user info → renders the login-state UI per the portal's configured style. After login, you can also read the current user anytime via `SSO.getUser()`.

### Option 2: Server-side secure integration (recommended for production)

`App Secret` must live in your own backend; the frontend only handles redirect and passing back the `code`:

```
① User visits your protected page while unauthenticated
   → 302 redirect: GET /sso/authorize?app_id=<AppID>&redirect_uri=<callback>

② User logs in at the portal
   → portal 302 redirects back: your-callback?code=xxxxxxxx

③ Your backend exchanges the code for user info:
   POST /sso/token
   { "app_id": "<AppID>", "app_secret": "<AppSecret>", "code": "<code>" }

④ Returns { ok, user: { id, username, name, email, level, is_admin, ... } }
   → store it in your own session, then render to the frontend
```

### Integration summary

1. **Register the app**: Admin panel → "Apps" → "New app", fill in name, description, callback URL, minimum level, and get `App ID` and `App Secret`.
2. **Get integration code**: click "Integration code" on the app row to copy the ready-to-paste snippet.
3. **Pick a style**: use the "Display style" dropdown on the app row to switch (preset + custom) with one click.
4. **Authorize / exchange token**: integrate using either option above.

### Tiered access control

- Each app can set a minimum required level (Lv1 User / Lv2 SVIP / Lv3 Admin).
- The level is checked at authorization; access is denied with a hint when insufficient.
- The post-login "app gallery" only lists apps accessible at the user's level, grayed out otherwise.

> Note: authorization codes are one-time and expire in 5 minutes; `App Secret` must stay on the third-party server side and never be exposed to the frontend.

---

## Integration Style System

The admin panel's "Integration Styles" module manages the **login-state widgets** shown on third-party sites after login:

- **Preset styles**: Pill (floating) · Top bar (sticky) · Minimal (logout only) · None (silent login), seeded from code
- **Custom styles**: edit HTML structure + CSS online, stored in the database, CRUD supported
- **Live preview**: see changes in real time in an iframe
- **Position mode**: floating (fixed) or scroll (sticky top bar with a "back to top" button)
- **Template variables**: `{{avatar}}` (tier-colored avatar), `{{name}}`, `{{level}}`, `{{username}}`, `{{email}}`

---

## Email Template Variables

Available when editing email templates in the admin panel:

| Variable | Description |
| --- | --- |
| `{{ code }}` | Verification code |
| `{{ username }}` | Username |
| `{{ expires_minutes }}` | Code validity in minutes |
| `{{ brand }}` | Brand name |
| `{{ admin_contact }}` | Admin contact email |
| `{{ year }}` | Current year |

---

## Security

- Passwords are hashed with PBKDF2-SHA256 (200k iterations + random salt), never stored in plaintext.
- Sessions use signed cookies (itsdangerous); remember-me tokens are stored and revocable.
- Image captcha and email codes are one-time with explicit expiration.
- SSO authorization codes are one-time and short-lived; App Secret is verified server-side.
- Admin secret-key login uses constant-time comparison (hmac.compare_digest) to prevent timing attacks.

---


## License

This project is open sourced under the [MIT License](LICENSE).
