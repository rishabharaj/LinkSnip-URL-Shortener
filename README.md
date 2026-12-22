# ✂️ LinkSnip

**A fast, no-BS URL shortener built with FastAPI.**

Shorten links. Track clicks. Generate QR codes. That's it.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## What's this?

LinkSnip is a self-hosted URL shortener I built to learn FastAPI and backend development. It's got everything you'd expect from a URL shortener — custom aliases, expiration dates, click analytics, QR codes — plus a warm editorial interface with light and dark modes to manage it all.

**Not a toy project.** It has proper JWT auth, password hashing, input validation, and a production-ready project structure.

---

## Screenshots

Automatically follows your system theme by default, with a light/dark toggle in the navbar.

**Light Mode (Warm Editorial Paper)**

![LinkSnip Light Mode Preview](static/assets/preview.png)

**Dark Mode (Warm Espresso — Advanced Options Expanded)**

![LinkSnip Dark Mode Preview](static/assets/preview-dark.png)

> Try it live at [linksnip.runs-on.dev](https://linksnip.runs-on.dev/)

---

## Features

- 🔗 **Shorten URLs** — paste a long URL, get a short one
- ✏️ **Custom aliases** — use `linksnip.io/my-brand` instead of random characters
- ⏰ **Expiring links** — set a date, link dies automatically
- 📊 **Click analytics** — IP, user agent, referrer, timestamps
- 📱 **QR codes** — generated on the fly, themed to match the app
- 🔐 **User accounts** — JWT auth with bcrypt password hashing
- 🎨 **Dashboard** — manage all your links in one place
- 🚀 **Auto-docs** — Swagger UI at `/docs` (thanks FastAPI)

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite + SQLAlchemy ORM |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Frontend | Vanilla HTML/CSS/JS |
| QR Codes | qrcode + Pillow |

No React. No Tailwind. No 400MB `node_modules`. Just clean, simple code.

---

## Project Structure

```
├── main.py                 # app entry point
├── database.py             # db connection & session
├── models.py               # sqlalchemy models (User, URL, Click)
├── schemas.py              # pydantic validation schemas
├── auth.py                 # jwt + password hashing logic
├── requirements.txt
│
├── routers/
│   ├── auth_router.py      # signup, login, profile
│   ├── url_router.py       # shorten, list, update, delete, qr
│   └── analytics_router.py # click stats
│
├── utils/
│   ├── shortcode.py        # random code generator
│   └── qr.py               # qr code image generator
│
└── static/
    ├── index.html           # landing page
    ├── dashboard.html       # user dashboard
    ├── assets/              # logo & preview screenshots
    ├── css/style.css        # all styles
    └── js/
        ├── theme.js         # light/dark theme toggle
        ├── auth.js          # token management
        ├── app.js           # landing page logic
        └── dashboard.js     # dashboard logic
```

---

## Getting Started

```bash
# clone it
git clone https://github.com/rishabharaj/LinkSnip-URL-Shortener.git
cd LinkSnip-URL-Shortener

# set up virtual env
python -m venv venv
venv\Scripts\activate        # windows
# source venv/bin/activate   # mac/linux

# install deps
pip install -r requirements.txt

# run it
uvicorn main:app --reload
```

Open [http://localhost:8000](http://localhost:8000) and you're good to go.

API docs live at [http://localhost:8000/docs](http://localhost:8000/docs).

---

## API Endpoints

### Auth
| Method | Endpoint | What it does |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Create account |
| POST | `/api/auth/login` | Get JWT token |
| GET | `/api/auth/me` | Get your profile |

### URLs
| Method | Endpoint | What it does |
|--------|----------|-------------|
| POST | `/api/urls/shorten` | Shorten a URL |
| GET | `/api/urls/` | List your URLs |
| PATCH | `/api/urls/{code}` | Update a URL |
| DELETE | `/api/urls/{code}` | Delete a URL |
| GET | `/api/urls/{code}/qr` | Get QR code (PNG) |
| GET | `/api/urls/{code}/stats` | Get click analytics |

### Redirect
| Method | Endpoint | What it does |
|--------|----------|-------------|
| GET | `/{short_code}` | Redirects to original URL |

---

## How the redirect works

```
Browser hits  →  GET /aB3xK9
Server finds  →  aB3xK9 maps to https://example.com/long/url
Server logs   →  IP, browser, referrer, timestamp
Server sends  →  307 redirect to original URL
Browser goes  →  https://example.com/long/url
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `url-shortener-dev-secret-key...` | JWT signing key. **Change this in production.** |

---

## Learning Guide

New to backend development? Check out [`LEARNING_GUIDE.md`](LEARNING_GUIDE.md) — it explains every file, every library, and every concept used in this project. Written for complete beginners.

---

## Contributing

Found a bug? Want to add a feature? PRs are welcome.

1. Fork it
2. Create your branch (`git checkout -b feat/cool-thing`)
3. Commit (`git commit -m 'add cool thing'`)
4. Push (`git push origin feat/cool-thing`)
5. Open a PR

---

## License

MIT — do whatever you want with it.

---

Built by [@rishabharaj](https://github.com/rishabharaj) while learning FastAPI 🚀
