# 📚 LinkSnip URL Shortener — Complete Beginner's Learning Guide

> **Who is this for?** If you've never built a web application before, or you've seen terms like
> "FastAPI", "JWT", "ORM", and "REST API" and had no idea what they mean — this guide is for you.
> We'll walk through **every single thing** used in this project, **why** it was chosen, and
> **how** it works — line by line when needed.

---

## 📑 Table of Contents

1. [What Does This Project Do?](#1-what-does-this-project-do)
2. [Project Folder Structure](#2-project-folder-structure)
3. [The Programming Language — Python](#3-the-programming-language--python)
4. [The Web Framework — FastAPI](#4-the-web-framework--fastapi)
5. [The Server — Uvicorn](#5-the-server--uvicorn)
6. [The Database — SQLite](#6-the-database--sqlite)
7. [Talking to the Database — SQLAlchemy (ORM)](#7-talking-to-the-database--sqlalchemy-orm)
8. [Data Validation — Pydantic](#8-data-validation--pydantic)
9. [Authentication — JWT, Passlib & OAuth2](#9-authentication--jwt-passlib--oauth2)
10. [QR Code Generation — qrcode Library](#10-qr-code-generation--qrcode-library)
11. [Short Code Generation — secrets & string](#11-short-code-generation--secrets--string)
12. [All the API Endpoints Explained](#12-all-the-api-endpoints-explained)
13. [The Frontend — HTML, CSS & JavaScript](#13-the-frontend--html-css--javascript)
14. [Key Design Patterns Used](#14-key-design-patterns-used)
15. [How Everything Connects Together](#15-how-everything-connects-together)
16. [The requirements.txt File](#16-the-requirementstxt-file)
17. [How to Run This Project](#17-how-to-run-this-project)
18. [Glossary of Terms](#18-glossary-of-terms)

---

## 1. What Does This Project Do?

LinkSnip is a **URL shortener** — just like [bit.ly](https://bit.ly) or [tinyurl.com](https://tinyurl.com).

Here's the idea:
```
Long URL:   https://www.example.com/very/long/path/to/some/page?with=query&params=123
Short URL:  http://localhost:8000/aB3xK9
```

When someone visits the short URL, they get **redirected** to the original long URL.

### Features in This Project:
| Feature | Description |
|---------|-------------|
| **URL Shortening** | Paste a long URL → get a short one |
| **Custom Aliases** | Instead of random characters, use something like `/my-brand` |
| **Expiration Dates** | Set a date after which the short link stops working |
| **User Accounts** | Sign up and login to manage your links |
| **Click Tracking** | Every time someone clicks a short link, it's recorded |
| **Analytics** | See how many clicks your links got, from where, and when |
| **QR Codes** | Generate a QR code image for any short link |
| **Dashboard** | A full management panel for logged-in users |

---

## 2. Project Folder Structure

```
Url shortner/
│
├── main.py              ← 🚀 The entry point — starts the whole app
├── database.py          ← 🗄️ Database connection setup
├── models.py            ← 📊 Database table definitions (User, URL, Click)
├── schemas.py           ← ✅ Data validation rules (what shape data should be)
├── auth.py              ← 🔐 Authentication logic (passwords, tokens)
├── requirements.txt     ← 📦 List of all Python libraries needed
├── url_shortener.db     ← 💾 The actual SQLite database file
│
├── routers/             ← 📂 API route handlers (organized by feature)
│   ├── __init__.py      ← Makes this folder a Python package
│   ├── auth_router.py   ← Signup, login, profile endpoints
│   ├── url_router.py    ← Shorten, list, update, delete URL endpoints
│   └── analytics_router.py ← Click stats endpoints
│
├── utils/               ← 📂 Utility/helper functions
│   ├── __init__.py      ← Makes this folder a Python package
│   ├── shortcode.py     ← Generates random short codes
│   └── qr.py            ← Generates QR code images
│
├── static/              ← 📂 Frontend files (what you see in the browser)
│   ├── index.html       ← Landing page
│   ├── dashboard.html   ← User dashboard page
│   ├── css/
│   │   └── style.css    ← All the styling (colors, layout, animations)
│   ├── js/
│   │   ├── auth.js      ← Frontend auth logic (login, signup, token storage)
│   │   ├── app.js       ← Landing page interactions
│   │   └── dashboard.js ← Dashboard page interactions
│   └── assets/
│       └── favicon.svg  ← Browser tab icon
│
└── venv/                ← 📂 Virtual environment (isolated Python packages)
```

### What is `__init__.py`?
When you see `__init__.py` inside a folder, it tells Python: *"Treat this folder as a package
(a collection of modules that can be imported)."* Without it, you can't write
`from routers import auth_router`.

### What is `__pycache__`?
Python automatically creates this folder. When you run a `.py` file, Python compiles it into
**bytecode** (a `.pyc` file) for faster execution next time. You can safely ignore this folder.

---

## 3. The Programming Language — Python

**What is Python?**
Python is a high-level, general-purpose programming language. "High-level" means it reads almost
like English, making it beginner-friendly.

**Why Python for this project?**
- It has incredible libraries for web development (like FastAPI)
- It's the most popular language for beginners
- It's great for rapid prototyping — you can build something fast

**Python version**: This project uses Python 3.10+ (you need at least 3.10 for some features).

### Key Python Features Used in This Project

#### 1. Type Hints
```python
def hash_password(password: str) -> str:
```
- `password: str` — tells us the `password` argument should be a string
- `-> str` — tells us this function returns a string
- Python **doesn't enforce** these at runtime — they're like documentation that tools can check

#### 2. Decorators
```python
@app.get("/")
def get_index():
```
The `@` symbol is a **decorator**. It wraps the function below it with extra behavior. Here,
`@app.get("/")` means: "When someone makes a GET request to `/`, run the function below."

#### 3. Context Managers (yield)
```python
def get_db():
    db = SessionLocal()
    try:
        yield db    # ← "Pause here and give db to the caller"
    finally:
        db.close()  # ← "After the caller is done, clean up"
```
The `yield` keyword makes this a **generator**. FastAPI uses it as a **dependency** — it creates
a database session, hands it to your endpoint, and guarantees cleanup.

#### 4. f-strings
```python
short_url = f"{base_url}{code}"
```
The `f` before the string lets you embed variables directly inside curly braces `{}`.

#### 5. Optional Type
```python
from typing import Optional
custom_alias: Optional[str] = None
```
This means the value can be either a `str` **or** `None` (nothing).

---

## 4. The Web Framework — FastAPI

### What is a Web Framework?
A web framework handles the boring, repetitive parts of building a web app:
- Listening for incoming HTTP requests
- Routing requests to the right function
- Parsing request data
- Returning responses in the right format

### What is FastAPI?
FastAPI is a **modern, fast Python web framework** for building APIs. It's built on top of two
other tools:
- **Starlette** — for the web parts (handling HTTP requests)
- **Pydantic** — for data validation (making sure data is the right shape)

### Why FastAPI Over Flask or Django?
| Feature | FastAPI | Flask | Django |
|---------|---------|-------|--------|
| Speed | ⚡ Very fast | Moderate | Moderate |
| Auto documentation | ✅ Built-in Swagger | ❌ Manual | ❌ Manual |
| Type checking | ✅ Native | ❌ No | ❌ No |
| Async support | ✅ Built-in | ⚠️ Limited | ⚠️ Limited |
| Learning curve | 🟢 Easy | 🟢 Easy | 🟡 Moderate |

### How FastAPI is Used in This Project

#### Creating the App
```python
app = FastAPI(
    title="URL Shortener",
    description="A complete URL shortening service with analytics and custom aliases.",
    version="1.0.0"
)
```
This creates the FastAPI application object. The `title`, `description`, and `version` are used
to generate **automatic API documentation** at `http://localhost:8000/docs`.

#### Defining Routes (Endpoints)
```python
@app.get("/")           # GET request to "/"
def get_index():
    return FileResponse("static/index.html")

@app.get("/{short_code}")   # GET request to "/<anything>"
def redirect_to_original(short_code: str):
    ...
```

| Decorator | HTTP Method | When Is It Used? |
|-----------|-------------|------------------|
| `@app.get(...)` | GET | Fetching/reading data |
| `@app.post(...)` | POST | Creating new data |
| `@app.patch(...)` | PATCH | Partially updating data |
| `@app.delete(...)` | DELETE | Deleting data |

#### Path Parameters
```python
@app.get("/{short_code}")
def redirect_to_original(short_code: str):
```
`{short_code}` in the URL becomes a variable. If someone visits `/aB3xK9`, then
`short_code = "aB3xK9"`.

#### Dependency Injection
```python
def redirect_to_original(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db)
):
```
`Depends(get_db)` tells FastAPI: "Before running this function, call `get_db()` and pass the
result as the `db` parameter." This is called **Dependency Injection** — the function declares
what it needs, and the framework provides it.

#### CORS Middleware
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**What is CORS?** Cross-Origin Resource Sharing. When your frontend (at `localhost:8000`) tries
to make an API call, the browser checks if the server allows it. Without CORS middleware, the
browser would block the request.

- `allow_origins=["*"]` — Allow requests from **any** domain (in production, you'd restrict this)
- `allow_methods=["*"]` — Allow all HTTP methods (GET, POST, etc.)

#### Static Files
```python
app.mount("/static", StaticFiles(directory="static"), name="static")
```
This tells FastAPI: "Serve any file inside the `static/` folder when someone requests a URL
starting with `/static/`." For example, `/static/css/style.css` serves the CSS file.

#### APIRouter
```python
# In routers/auth_router.py
router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/signup")
def signup(...):
    ...

# In main.py
app.include_router(auth_router.router)
```
`APIRouter` lets you split your routes into separate files for organization. The `prefix` means
all routes in this router start with `/api/auth`. So `@router.post("/signup")` becomes
`/api/auth/signup`.

`tags=["Authentication"]` groups these endpoints together in the auto-generated docs.

#### HTTP Responses

| Response Type | What It Does | Used For |
|---------------|-------------|----------|
| `RedirectResponse(url)` | Sends browser to a different URL | The core redirect feature |
| `FileResponse(path)` | Returns a file | Serving HTML pages |
| `StreamingResponse(stream)` | Streams binary data | Returning QR code images |
| `HTTPException(status_code, detail)` | Returns an error | Telling the user something went wrong |

#### HTTP Status Codes Used
| Code | Name | Meaning |
|------|------|---------|
| 200 | OK | Success (default) |
| 204 | No Content | Success, but nothing to return (for DELETE) |
| 307 | Temporary Redirect | "Go to this other URL instead" |
| 400 | Bad Request | The client sent invalid data |
| 401 | Unauthorized | Not logged in / bad credentials |
| 403 | Forbidden | Logged in but not allowed |
| 404 | Not Found | The thing doesn't exist |
| 410 | Gone | It existed but has expired |

---

## 5. The Server — Uvicorn

### What is Uvicorn?
Uvicorn is an **ASGI server**. Let's break that down:

- **Server**: A program that listens for incoming network requests and handles them
- **ASGI**: Asynchronous Server Gateway Interface — a standard for Python web servers
  that supports async operations (handling multiple requests at once)

### Why Uvicorn?
FastAPI is just the framework — it can't listen for network requests by itself. Uvicorn is the
actual server that:
1. Listens on a port (like 8000)
2. Receives HTTP requests from browsers
3. Passes them to FastAPI
4. Sends FastAPI's responses back to the browser

### How to Use It
```bash
uvicorn main:app --reload
```
- `main` — the file name (`main.py`)
- `app` — the FastAPI instance variable name
- `--reload` — auto-restart when you change code (for development only)

### The `[standard]` in requirements.txt
```
uvicorn[standard]==0.30.0
```
The `[standard]` is an **extras** specifier. It installs Uvicorn with additional dependencies
for better performance (like `uvloop` for faster event loop and `httptools` for faster HTTP parsing).

---

## 6. The Database — SQLite

### What is a Database?
A database is a structured way to store data persistently (it survives when you close the app).
Think of it like a collection of **spreadsheets** (tables) with **rows** and **columns**.

### What is SQLite?
SQLite is a **file-based** database. Unlike MySQL or PostgreSQL, which need a separate server
running, SQLite stores everything in a **single file** (`url_shortener.db`).

### Why SQLite?
| Advantage | Explanation |
|-----------|-------------|
| Zero setup | No database server to install |
| Portable | Just one file — easy to share |
| Perfect for small apps | Great for development and small-scale projects |
| Built into Python | The `sqlite3` module comes pre-installed |

### The Database File
```
url_shortener.db    ← This is the entire database, all tables and data
```
You can open this with tools like [DB Browser for SQLite](https://sqlitebrowser.org/) to
see the data visually.

### Connection String
```python
SQLALCHEMY_DATABASE_URL = "sqlite:///./url_shortener.db"
```
- `sqlite:///` — use the SQLite driver
- `./url_shortener.db` — file path (current directory)

### The `check_same_thread` Setting
```python
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
```
SQLite by default only allows the **same thread** that created the connection to use it.
FastAPI handles multiple requests in different threads, so we disable this check.

---

## 7. Talking to the Database — SQLAlchemy (ORM)

### What is an ORM?
ORM stands for **Object-Relational Mapping**. It lets you work with database tables as
**Python classes** instead of writing raw SQL.

**Without ORM (raw SQL):**
```sql
SELECT * FROM users WHERE username = 'john';
```

**With ORM (SQLAlchemy):**
```python
db.query(User).filter(User.username == 'john').first()
```

Both do the same thing, but the ORM approach is:
- More Pythonic
- Safer (prevents SQL injection attacks)
- Easier to maintain

### Key SQLAlchemy Concepts

#### 1. Engine
```python
engine = create_engine(SQLALCHEMY_DATABASE_URL)
```
The engine is the **connection to the database**. It manages the pool of connections
and translates Python operations into SQL.

#### 2. Session
```python
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```
A **session** is like a conversation with the database. You open it, do stuff
(read/write data), and close it.

- `autocommit=False` — Changes don't save automatically; you must call `db.commit()`
- `autoflush=False` — Don't automatically sync Python objects with the DB until you ask

#### 3. Base
```python
Base = declarative_base()
```
This is the **base class** for all your models (table definitions). Every table class
inherits from this.

#### 4. Models (Table Definitions)
```python
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
```

This creates a `users` table that looks like:

| Column | Type | Rules |
|--------|------|-------|
| id | Integer | Auto-incrementing, primary key |
| username | String | Must be unique, indexed for fast lookups |
| email | String | Must be unique, indexed |
| hashed_password | String | Cannot be null (empty) |
| created_at | DateTime | Defaults to current UTC time |

**Column Options Explained:**
- `primary_key=True` — This column uniquely identifies each row
- `unique=True` — No two rows can have the same value
- `index=True` — Creates an index for faster searches (like a book's index)
- `nullable=False` — This column cannot be empty
- `autoincrement=True` — Automatically assigns the next number
- `default=...` — Value used if none is provided

#### 5. Relationships
```python
# In User model:
urls = relationship("URL", back_populates="owner", cascade="all, delete-orphan")

# In URL model:
owner = relationship("User", back_populates="urls")
```

This creates a **link between tables**. A User can have **many** URLs (one-to-many).

- `back_populates` — Both sides know about each other
- `cascade="all, delete-orphan"` — If you delete a User, all their URLs are deleted too

#### 6. ForeignKey
```python
user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
```
A **Foreign Key** is a reference from one table to another. Here, each URL can optionally
belong to a user. The `user_id` column stores the `id` of the user who created the URL.

#### 7. Common Database Operations
```python
# CREATE (add new data)
new_user = User(username="john", email="john@example.com", hashed_password="...")
db.add(new_user)
db.commit()
db.refresh(new_user)  # Reload from DB to get auto-generated fields like id

# READ (fetch data)
user = db.query(User).filter(User.username == "john").first()

# UPDATE (modify data)
url.is_active = False
db.commit()

# DELETE (remove data)
db.delete(url)
db.commit()
```

#### 8. Creating Tables
```python
models.Base.metadata.create_all(bind=engine)
```
This tells SQLAlchemy: "Look at all the classes that inherit from `Base`, and create
the corresponding tables in the database if they don't already exist."

### The Three Tables in This Project

#### Users Table
| Column | Type | Purpose |
|--------|------|---------|
| id | Integer | Unique identifier |
| username | String | Login name |
| email | String | User's email |
| hashed_password | String | Encrypted password |
| created_at | DateTime | When they signed up |

#### URLs Table
| Column | Type | Purpose |
|--------|------|---------|
| id | Integer | Unique identifier |
| short_code | String | The random code (e.g., `aB3xK9`) |
| original_url | String | The long URL to redirect to |
| custom_alias | String | Optional custom name (e.g., `my-brand`) |
| user_id | Integer | Who created it (optional, FK to users) |
| created_at | DateTime | When it was created |
| expires_at | DateTime | When it expires (optional) |
| is_active | Boolean | Whether the link is enabled |

#### Clicks Table
| Column | Type | Purpose |
|--------|------|---------|
| id | Integer | Unique identifier |
| url_id | Integer | Which URL was clicked (FK to urls) |
| ip_address | String | Visitor's IP address |
| user_agent | String | Visitor's browser info |
| referrer | String | Where they came from |
| country | String | Visitor's country (placeholder) |
| clicked_at | DateTime | When the click happened |

---

## 8. Data Validation — Pydantic

### What is Pydantic?
Pydantic is a library for **data validation**. It checks that the data your API receives
has the right shape and types.

### Why Do We Need It?
Without validation, a user could send garbage data to your API:
```json
{
    "original_url": "not-a-url",
    "custom_alias": "a"
}
```
Pydantic catches this and returns an error **before** your code even runs.

### How It Works — Schemas

#### BaseModel
```python
from pydantic import BaseModel

class UserBase(BaseModel):
    username: str
    email: str
```
Any class that inherits from `BaseModel` becomes a **schema**. When FastAPI receives data,
it automatically validates it against the schema.

#### Schemas vs Models — What's the Difference?
| | Models (`models.py`) | Schemas (`schemas.py`) |
|--|---------------------|----------------------|
| **Purpose** | Define database tables | Define API data shapes |
| **Library** | SQLAlchemy | Pydantic |
| **Used for** | Saving/loading from DB | Validating request/response data |

Think of it this way:
- **Schema** = the *contract* for what data looks like going in/out of the API
- **Model** = the *blueprint* for how data is stored in the database

#### Schema Inheritance
```python
class UserBase(BaseModel):      # Shared fields
    username: str
    email: str

class UserCreate(UserBase):     # Adds password for signup
    password: str

class UserResponse(UserBase):   # Adds id and created_at for responses
    id: int
    created_at: datetime
```
This avoids repeating the same fields. `UserCreate` has everything `UserBase` has, **plus**
a `password` field.

#### Special Pydantic Types
```python
from pydantic import HttpUrl

class URLBase(BaseModel):
    original_url: HttpUrl    # ← Must be a valid URL (http:// or https://)
```
`HttpUrl` automatically validates that the input is a proper URL. If someone sends
`"not-a-url"`, Pydantic rejects it.

#### ConfigDict — from_attributes
```python
class UserResponse(UserBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
```
`from_attributes=True` tells Pydantic: "You can create this schema from a SQLAlchemy model
object by reading its attributes." Without this, Pydantic couldn't convert database objects
into response data.

#### Optional Fields
```python
custom_alias: Optional[str] = None
expires_at: Optional[datetime] = None
```
`Optional[str]` means the field can be a string or `None`. `= None` sets the default to `None`,
so the field doesn't have to be provided.

---

## 9. Authentication — JWT, Passlib & OAuth2

### The Big Picture
Authentication is how the app knows **who you are**. Here's the flow:

```
1. User signs up → password gets HASHED and saved
2. User logs in → password is VERIFIED against the hash
3. Server creates a JWT TOKEN and sends it to the user
4. User includes the TOKEN in every future request
5. Server DECODES the token to know who's making the request
```

### Password Hashing — passlib + bcrypt

#### What is Hashing?
Hashing converts a password into an unreadable string. It's **one-way** — you can't get
the original password back.

```
Password: "mypassword123"
Hashed:   "$2b$12$LJ3m4ys4Dp8Vb5PZq8Q9LeC8f7Gv5hy..."
```

#### Why Hash Passwords?
If someone hacks your database, they see the hashed passwords — which are useless without
the original.

#### The Library — passlib
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```

- `passlib` — A library that supports many hashing algorithms
- `CryptContext` — A helper that manages hashing configuration
- `schemes=["bcrypt"]` — Use the **bcrypt** algorithm (one of the most secure)
- `deprecated="auto"` — Automatically handle old hashing schemes

#### Hashing and Verifying
```python
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
```

- `hash()` — Convert a password to a hash (for signup)
- `verify()` — Check if a password matches a hash (for login)

### JWT Tokens — python-jose

#### What is JWT?
JWT (JSON Web Token) is a compact, self-contained way to represent identity. It looks like:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
eyJzdWIiOiJqb2huIiwiZXhwIjoxNjkwMDAwMDAwfQ.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

It has three parts separated by dots:
1. **Header** — Algorithm and token type
2. **Payload** — The actual data (like username and expiration)
3. **Signature** — Ensures the token hasn't been tampered with

#### Why JWT?
After login, the server needs to recognize the user on every request. Options:
- **Sessions** — Store login state on the server (uses memory)
- **JWT** — Store login state in the token itself (stateless, scalable)

#### The Library — python-jose
```python
from jose import JWTError, jwt
```

- `jose` — JavaScript Object Signing and Encryption (for Python)
- `jwt.encode()` — Creates a token
- `jwt.decode()` — Reads a token
- `JWTError` — Error raised when a token is invalid or expired

#### Creating a Token
```python
SECRET_KEY = "url-shortener-dev-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```

- `SECRET_KEY` — A secret string used to sign the token. **Anyone who knows this can
  forge tokens**, so in production, use a long random string stored securely.
- `ALGORITHM = "HS256"` — HMAC-SHA256, a secure signing algorithm
- `data = {"sub": "john"}` — The payload (`sub` = subject = username)
- `"exp"` — Expiration time. After this, the token is invalid.

#### Verifying a Token
```python
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
    except JWTError:
        return None
    user = db.query(models.User).filter(models.User.username == username).first()
    return user
```

This function:
1. Extracts the token from the request (via `oauth2_scheme`)
2. Decodes it to get the username
3. Looks up the user in the database
4. Returns the user object (or `None` if anything fails)

### OAuth2 — FastAPI's Built-in

#### What is OAuth2?
OAuth2 is a **standard protocol** for authorization. FastAPI uses a simplified version of it.

#### OAuth2PasswordBearer
```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)
```

This tells FastAPI:
- Look for a token in the `Authorization: Bearer <token>` header
- The login endpoint is at `/api/auth/login` (shown in auto-docs)
- `auto_error=False` — Don't automatically throw a 401 error if no token is found
  (we handle it manually to allow both authenticated and anonymous requests)

#### OAuth2PasswordRequestForm
```python
from fastapi.security import OAuth2PasswordRequestForm

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
```

This is a built-in form that expects `username` and `password` as **form fields**
(not JSON). This is the OAuth2 standard for password-based login.

### Two Levels of Authentication

```python
# Level 1: Optional — returns user if logged in, None otherwise
def get_current_user(...) -> Optional[models.User]:

# Level 2: Required — raises 401 error if not logged in
def get_required_user(current_user = Depends(get_current_user)) -> models.User:
    if not current_user:
        raise HTTPException(status_code=401, ...)
```

- **URL shortening** uses Level 1 — anyone can shorten, but logged-in users get the link
  saved to their account
- **Dashboard, editing, deleting** use Level 2 — you must be logged in

---

## 10. QR Code Generation — qrcode Library

### What is a QR Code?
A QR (Quick Response) code is a 2D barcode that can be scanned by a phone camera to
open a URL.

### The Library
```python
import qrcode
from io import BytesIO
```

- `qrcode` — Library for creating QR code images
- `BytesIO` — An in-memory file-like object (we create the image in memory, not on disk)

### How It Works
```python
def generate_qr(url: str) -> BytesIO:
    qr = qrcode.QRCode(
        version=1,                                    # Size (1 = smallest)
        error_correction=qrcode.constants.ERROR_CORRECT_M,  # Medium error correction
        box_size=10,                                  # Pixels per QR "box"
        border=4,                                     # Border width in boxes
    )
    qr.add_data(url)           # Add the URL data
    qr.make(fit=True)          # Generate the QR matrix

    img = qr.make_image(
        fill_color="#667eea",   # QR code color (purple — matches our theme!)
        back_color="#0f0f23"    # Background color (dark — matches our theme!)
    )

    buffer = BytesIO()         # Create an in-memory file
    img.save(buffer, format="PNG")  # Save the image to it
    buffer.seek(0)             # Move cursor to the start so it can be read
    return buffer
```

### Why `BytesIO` Instead of Saving to Disk?
We don't want to create actual image files on the server for every QR code request.
`BytesIO` lets us create the image **in memory** and stream it directly to the user.

### Returning the QR Code
```python
qr_stream = generate_qr(short_url)
return StreamingResponse(qr_stream, media_type="image/png")
```
`StreamingResponse` sends the image bytes directly to the browser with the correct
content type (`image/png`), so the browser displays it as an image.

### `qrcode[pil]` in requirements.txt
```
qrcode[pil]==7.4.2
```
The `[pil]` extra installs **Pillow** (a Python imaging library) so `qrcode` can generate
actual image files (PNG, JPEG, etc.) instead of just text-based QR codes.

---

## 11. Short Code Generation — secrets & string

### The Goal
Generate random, URL-safe codes like `aB3xK9` that are unique in the database.

### The Libraries
```python
import string
import secrets
```

- `string` — Built-in Python module with predefined character sets
- `secrets` — Built-in Python module for generating cryptographically strong random numbers

### The Character Set
```python
ALPHABET = string.ascii_letters + string.digits
# Result: "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
# That's 62 possible characters!
```

With 6 characters from 62 options, there are **62⁶ = 56,800,235,584** (56 billion) possible
combinations.

### Why `secrets` Instead of `random`?
```python
# ❌ Don't use this for security-sensitive code:
import random
random.choice(ALPHABET)

# ✅ Use this instead:
import secrets
secrets.choice(ALPHABET)
```

`random` is **predictable** — if someone knows the seed, they can guess the next output.
`secrets` uses the operating system's **cryptographic random number generator**, which is
unpredictable.

### Ensuring Uniqueness
```python
def generate_unique_code(db: Session, length: int = 6) -> str:
    while True:
        code = generate_short_code(length)
        existing = db.query(models.URL).filter(models.URL.short_code == code).first()
        if not existing:
            return code
```

This generates random codes in a loop until it finds one that doesn't already exist in the
database. With 56 billion possibilities, collisions are extremely rare.

---

## 12. All the API Endpoints Explained

### Authentication Endpoints (`/api/auth`)

#### POST `/api/auth/signup` — Create Account
```
Request Body (JSON):
{
    "username": "john",
    "email": "john@example.com",
    "password": "securepassword123"
}

Response (JSON):
{
    "id": 1,
    "username": "john",
    "email": "john@example.com",
    "created_at": "2026-08-09T18:00:00Z"
}
```
**What it does:**
1. Checks if username/email already exists
2. Hashes the password with bcrypt
3. Creates a new user in the database
4. Returns user info (without password!)

#### POST `/api/auth/login` — Get Access Token
```
Request Body (Form Data — NOT JSON):
username=john
password=securepassword123

Response (JSON):
{
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer"
}
```
**What it does:**
1. Finds the user by username
2. Verifies the password against the stored hash
3. Creates a JWT token
4. Returns the token

**Why Form Data?** This follows the OAuth2 password grant standard. The frontend sends
it as `FormData` instead of JSON.

#### GET `/api/auth/me` — Get Current User Profile
```
Headers:
Authorization: Bearer eyJhbGciOi...

Response (JSON):
{
    "id": 1,
    "username": "john",
    "email": "john@example.com",
    "created_at": "2026-08-09T18:00:00Z"
}
```
**What it does:** Decodes the JWT token, finds the user, and returns their profile.

### URL Endpoints (`/api/urls`)

#### POST `/api/urls/shorten` — Shorten a URL
```
Request Body (JSON):
{
    "original_url": "https://www.example.com/very/long/path",
    "custom_alias": "my-brand",        ← optional
    "expires_at": "2026-12-31T23:59"   ← optional
}

Response (JSON):
{
    "id": 1,
    "short_code": "my-brand",
    "original_url": "https://www.example.com/very/long/path",
    "custom_alias": "my-brand",
    "short_url": "http://localhost:8000/my-brand",
    "created_at": "2026-08-09T18:00:00Z",
    "expires_at": "2026-12-31T23:59:00Z",
    "is_active": true,
    "total_clicks": 0
}
```
**What it does:**
1. If custom alias is provided, validates it (3-30 chars, alphanumeric + hyphens)
2. If no alias, generates a random 6-character code
3. Creates the URL record in the database
4. Returns the full short URL

**Authentication:** Optional. If logged in, the URL is linked to your account.

#### GET `/api/urls/` — List Your URLs
```
Headers: Authorization: Bearer <token>

Response (JSON): Array of URL objects
```
**Authentication:** Required.

#### PATCH `/api/urls/{short_code}` — Update a URL
```
Headers: Authorization: Bearer <token>

Request Body (JSON):
{
    "custom_alias": "new-alias",       ← optional
    "expires_at": "2027-01-01T00:00",  ← optional
    "is_active": false                 ← optional
}
```
**Authentication:** Required. You must own the URL.

#### DELETE `/api/urls/{short_code}` — Delete a URL
```
Headers: Authorization: Bearer <token>
Response: 204 No Content
```
**Authentication:** Required. You must own the URL.

#### GET `/api/urls/{short_code}/qr` — Get QR Code
```
Response: PNG image (binary data)
```
**Authentication:** Not required. Returns a QR code image for the short URL.

### Analytics Endpoint

#### GET `/api/urls/{short_code}/stats` — Get Click Statistics
```
Headers: Authorization: Bearer <token>

Response (JSON):
{
    "url": { ... URL object ... },
    "clicks": [ ... array of click objects ... ],
    "clicks_by_date": { "2026-08-09": 15, "2026-08-08": 8 },
    "total_clicks": 23
}
```
**Authentication:** Required. You must own the URL.

### The Redirect Endpoint

#### GET `/{short_code}` — The Core Redirect
```
Browser visits: http://localhost:8000/aB3xK9
Server responds: 307 Redirect → https://www.example.com/very/long/path
```

**What it does:**
1. Looks up the short code in the database
2. Checks if the URL is active and not expired
3. Logs the click (IP, browser, referrer)
4. Redirects the browser to the original URL

**Why 307 instead of 301 or 302?**
- `301` (Permanent Redirect) — browsers cache this forever, so you can't change it later
- `302` (Found) — can change the HTTP method
- `307` (Temporary Redirect) — preserves the HTTP method and doesn't cache

---

## 13. The Frontend — HTML, CSS & JavaScript

### Overview
The frontend is a **single-page-like application** built with vanilla (plain) HTML, CSS,
and JavaScript — no React, Vue, or Angular.

### HTML — The Structure

#### `index.html` (Landing Page)
**Key sections:**
- **Navbar** — Logo, navigation links, login/signup buttons
- **Hero** — Big headline, URL shortening form
- **How It Works** — Three-step explanation
- **Modals** — Popup dialogs for login, signup, and QR codes
- **Toast Container** — For notification messages

#### `dashboard.html` (User Dashboard)
**Key sections:**
- **Stats Grid** — Total links, total clicks, active links
- **Links Table** — All your shortened URLs with actions
- **Modals** — Edit link, analytics chart, QR code

#### Semantic HTML Elements Used
| Element | Purpose |
|---------|---------|
| `<nav>` | Navigation bar |
| `<main>` | Main content area |
| `<section>` | Distinct content sections |
| `<footer>` | Page footer |
| `<form>` | Data input forms |
| `<table>` | Tabular data display |

### CSS — The Styling

#### Google Fonts
```css
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
```
Loads the **Inter** font from Google Fonts. Inter is a clean, modern font designed
specifically for screen readability.

#### CSS Custom Properties (Variables)
```css
:root {
    --primary-gradient: linear-gradient(135deg, #667eea, #764ba2);
    --bg-color: #0f0f23;
    --text-primary: #e2e8f0;
    --accent: #38bdf8;
    --success: #34d399;
    --error: #f87171;
    --font-family: 'Inter', sans-serif;
    --radius-card: 12px;
    --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
```
Variables defined in `:root` (the whole document) can be reused everywhere:
```css
color: var(--text-primary);
```
If you want to change the accent color, you only change it **once** in `:root`.

#### Design Techniques Used

**1. Glassmorphism:**
```css
.glass-card {
    background: rgba(255, 255, 255, 0.05);    /* Almost transparent */
    backdrop-filter: blur(20px);                /* Blur whatever's behind */
    border: 1px solid rgba(255, 255, 255, 0.1); /* Subtle border */
}
```
Creates a frosted-glass effect. The element is semi-transparent with a blur effect.

**2. Gradient Text:**
```css
.gradient-text {
    background: var(--primary-gradient);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
```
Makes text appear as a gradient color instead of a single color.

**3. Animated Background:**
```css
body::before {
    content: '';
    position: fixed;
    background: radial-gradient(circle, rgba(102, 126, 234, 0.1), rgba(15, 15, 35, 1) 60%);
    animation: move-bg 20s ease-in-out infinite alternate;
}
```
Creates a subtle, slowly moving gradient in the background.

**4. CSS Animations:**
```css
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
```
Defines an animation that makes elements fade in while sliding upward.

**5. Cubic Bezier Transitions:**
```css
transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
```
This creates smooth, natural-feeling transitions (not just linear speed).

**6. clamp() for Responsive Text:**
```css
.hero h1 {
    font-size: clamp(3rem, 5vw, 5rem);
}
```
`clamp(min, preferred, max)` — The font size adapts to screen width but never goes below
3rem or above 5rem.

**7. Responsive Design:**
```css
@media (max-width: 768px) {
    .url-input-group {
        flex-direction: column;  /* Stack elements vertically on mobile */
    }
}
```
`@media` queries change the styling based on screen size.

### JavaScript — The Behavior

#### Architecture Pattern
The JavaScript is organized into **object literals** (plain objects with methods):

```javascript
const auth = {     // Authentication logic
    getToken() { ... },
    login() { ... },
    ...
};

const app = {      // Landing page logic
    init() { ... },
    showResult() { ... },
    ...
};

const dashboard = { // Dashboard logic
    loadData() { ... },
    renderTable() { ... },
    ...
};
```

#### Key JavaScript Concepts Used

**1. localStorage — Client-Side Storage**
```javascript
// Save the token
localStorage.setItem('url_shortener_token', token);

// Read the token
localStorage.getItem('url_shortener_token');

// Delete the token
localStorage.removeItem('url_shortener_token');
```
`localStorage` is a browser feature that stores key-value pairs **persistently** (survives
page refreshes and browser restarts). It's used to keep the JWT token.

**2. fetch() — Making API Calls**
```javascript
const response = await fetch('/api/auth/signup', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, email, password })
});
const data = await response.json();
```
`fetch()` is the browser's built-in function for making HTTP requests. It returns a
**Promise** — which is why we use `await`.

**3. async/await — Handling Asynchronous Code**
```javascript
async function login(username, password) {
    const data = await auth.apiRequest('/api/auth/login', { ... });
    // This line runs AFTER the API call completes
}
```
- `async` — Marks a function as asynchronous
- `await` — Pauses execution until the Promise resolves
- Without `await`, the code would continue **before** the API response arrives

**4. FormData — Sending Form Data**
```javascript
const formData = new FormData();
formData.append('username', username);
formData.append('password', password);
```
`FormData` is used for the login endpoint because OAuth2's password grant expects
form-encoded data, not JSON.

**5. Event Listeners**
```javascript
document.addEventListener('DOMContentLoaded', () => {
    app.init();
});
```
`DOMContentLoaded` fires when the HTML has been fully loaded and parsed (but images etc.
may still be loading). This ensures our JavaScript runs **after** all the HTML elements exist.

**6. navigator.clipboard — Copy to Clipboard**
```javascript
await navigator.clipboard.writeText(url);
```
Modern browser API for copying text to the user's clipboard.

**7. Blob and createObjectURL — File Downloads**
```javascript
fetch(img.src)
    .then(resp => resp.blob())           // Get the image as raw binary
    .then(blob => {
        const url = window.URL.createObjectURL(blob);  // Create a temporary URL
        const a = document.createElement('a');          // Create a hidden link
        a.href = url;
        a.download = 'qr-code.png';                    // Set the filename
        a.click();                                      // Click it to download
    });
```
This is the standard trick for triggering file downloads from JavaScript.

**8. DOM Manipulation**
```javascript
document.getElementById('result-section').classList.add('show');
document.querySelector('.auth-only').classList.remove('hidden');
element.innerHTML = `<div>New content</div>`;
```
JavaScript interacts with the HTML by finding elements and modifying their classes,
attributes, or content.

---

## 14. Key Design Patterns Used

### 1. MVC-like Separation
| Layer | Files | Responsibility |
|-------|-------|---------------|
| **Model** | `models.py`, `database.py` | Data structure & storage |
| **View** | `static/` (HTML, CSS, JS) | User interface |
| **Controller** | `routers/*.py`, `main.py` | Business logic & routing |

### 2. Repository Pattern (Implicit)
Database queries are done directly in the route handlers using `db.query(...)`.
In larger apps, you'd separate these into a dedicated repository layer.

### 3. Dependency Injection
```python
db: Session = Depends(get_db)
current_user: models.User = Depends(auth.get_required_user)
```
Functions declare their dependencies, and FastAPI provides them. This makes testing easier
and code more modular.

### 4. Middleware Pattern
```python
app.add_middleware(CORSMiddleware, ...)
```
Middleware sits between the request and the response, processing every request that passes
through. CORS middleware adds the right headers to every response.

### 5. Schema Validation Layer
Incoming data passes through Pydantic schemas **before** reaching your code. This is a
form of the **Validation Pattern** — separating validation from business logic.

---

## 15. How Everything Connects Together

Here's the complete flow when a user shortens a URL:

```
┌──────────────┐
│   Browser    │
│  (Frontend)  │
└──────┬───────┘
       │ 1. User pastes URL and clicks "Shorten"
       │    POST /api/urls/shorten
       │    Body: {"original_url": "https://..."}
       │    Header: Authorization: Bearer <token>  (if logged in)
       ▼
┌──────────────┐
│   Uvicorn    │  2. Receives the HTTP request
│   (Server)   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   FastAPI    │  3. Routes to url_router.shorten_url()
│  (Framework) │  4. Validates data with Pydantic schema (URLCreate)
│              │  5. Injects dependencies (db session, current_user)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  url_router  │  6. Validates custom alias (regex check)
│  (Handler)   │  7. Generates short code (if no alias)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  SQLAlchemy  │  8. Creates URL object
│   (ORM)      │  9. Saves to database (INSERT INTO urls ...)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   SQLite     │  10. Data is stored on disk in url_shortener.db
│ (Database)   │
└──────────────┘
       │
       ▼
       │  11. Response flows back up:
       │      SQLAlchemy → url_router → FastAPI → Uvicorn → Browser
       │
       │  Response: {"short_url": "http://localhost:8000/aB3xK9", ...}
```

And here's the flow when someone clicks a short URL:

```
┌──────────────┐
│   Browser    │  1. User visits http://localhost:8000/aB3xK9
└──────┬───────┘
       ▼
┌──────────────┐
│   main.py    │  2. @app.get("/{short_code}") catches this
│              │  3. Queries database for "aB3xK9"
│              │  4. Checks: is_active? not expired?
│              │  5. Logs the click (IP, user-agent, referrer)
│              │  6. Returns RedirectResponse(original_url)
└──────┬───────┘
       ▼
┌──────────────┐
│   Browser    │  7. Browser follows the redirect to the original URL
│              │     https://www.example.com/very/long/path
└──────────────┘
```

---

## 16. The requirements.txt File

This file lists all external Python packages the project needs. You install them with:
```bash
pip install -r requirements.txt
```

| Package | Version | What It Does |
|---------|---------|-------------|
| `fastapi` | 0.115.0 | The web framework |
| `uvicorn[standard]` | 0.30.0 | The ASGI server that runs FastAPI |
| `sqlalchemy` | 2.0.32 | ORM for database operations |
| `pydantic` | 2.8.0 | Data validation (bundled with FastAPI, but we pin the version) |
| `python-jose[cryptography]` | 3.3.0 | JWT token creation and verification |
| `passlib[bcrypt]` | 1.7.4 | Password hashing with bcrypt |
| `python-multipart` | 0.0.9 | Required for parsing form data (login form) |
| `qrcode[pil]` | 7.4.2 | QR code image generation |
| `aiosqlite` | 0.20.0 | Async SQLite driver (for potential async operations) |

### What Do the Brackets `[...]` Mean?
```
uvicorn[standard]
python-jose[cryptography]
passlib[bcrypt]
qrcode[pil]
```
These are called **extras**. They install the package **plus** additional optional
dependencies:
- `uvicorn[standard]` installs Uvicorn + `uvloop`, `httptools` (for performance)
- `python-jose[cryptography]` installs jose + the `cryptography` library (for JWT signing)
- `passlib[bcrypt]` installs passlib + the `bcrypt` library
- `qrcode[pil]` installs qrcode + `Pillow` (for image generation)

### What is a Virtual Environment (`venv/`)?
```bash
python -m venv venv     # Create it
venv\Scripts\activate   # Activate it (Windows)
```
A virtual environment is an **isolated Python installation**. Packages installed here
don't affect your system Python. This prevents conflicts between different projects.

---

## 17. How to Run This Project

### Step-by-Step

```bash
# 1. Open a terminal in the project folder

# 2. Create a virtual environment (if not already done)
python -m venv venv

# 3. Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the server
uvicorn main:app --reload

# 6. Open your browser
# Main app:    http://localhost:8000
# API docs:    http://localhost:8000/docs      ← Interactive API explorer!
# Alt docs:    http://localhost:8000/redoc     ← Alternative documentation
```

### The Auto-Generated API Docs
FastAPI automatically creates interactive documentation at `/docs` (Swagger UI).
You can **test every endpoint** directly from the browser — no Postman needed!

---

## 18. Glossary of Terms

| Term | Definition |
|------|-----------|
| **API** | Application Programming Interface — a way for programs to talk to each other |
| **REST API** | A style of API that uses HTTP methods (GET, POST, PUT, DELETE) and URLs |
| **Endpoint** | A specific URL + HTTP method that does something (e.g., `POST /api/auth/signup`) |
| **HTTP** | HyperText Transfer Protocol — the language browsers and servers speak |
| **JSON** | JavaScript Object Notation — a data format like `{"key": "value"}` |
| **CRUD** | Create, Read, Update, Delete — the four basic database operations |
| **ORM** | Object-Relational Mapping — using Python objects instead of raw SQL |
| **JWT** | JSON Web Token — a compact token for authentication |
| **Hashing** | Converting data into a fixed-length string that can't be reversed |
| **Middleware** | Code that runs on every request/response (like a checkpoint) |
| **CORS** | Cross-Origin Resource Sharing — security rules for browser requests |
| **Dependency Injection** | A function declares what it needs, and the framework provides it |
| **Schema** | A definition of what shape data should be (like a template) |
| **Model** | A Python class that maps to a database table |
| **Migration** | Updating database structure without losing data (not used here, but important) |
| **Route / Router** | A URL pattern mapped to a handler function |
| **Handler** | The function that processes a request and returns a response |
| **Token** | A string that proves you're authenticated |
| **Bearer Token** | A token sent in the `Authorization` header: `Bearer <token>` |
| **Form Data** | Data sent as key-value pairs (like an HTML form submission) |
| **Static Files** | Files served as-is (CSS, JS, images) — not processed by the server |
| **Redirect** | Telling the browser to go to a different URL |
| **Streaming Response** | Sending data in chunks instead of all at once |
| **Regex** | Regular Expression — a pattern for matching text (like `^[a-zA-Z0-9-]{3,30}$`) |
| **UUID** | Universally Unique Identifier — a globally unique string |
| **Base64** | A way to encode binary data as text |
| **ASGI** | Asynchronous Server Gateway Interface — Python's async web standard |
| **Virtual Environment** | An isolated Python installation for a specific project |

---

## 🎯 Next Steps for Learning

1. **Try the API docs** — Visit `http://localhost:8000/docs` and test each endpoint
2. **Read the error messages** — When something breaks, the error tells you what went wrong
3. **Add a feature** — Try adding password reset, or link click limits
4. **Learn about migrations** — Use **Alembic** to manage database schema changes
5. **Deploy it** — Try deploying on **Render**, **Railway**, or **Vercel**
6. **Add tests** — Write unit tests using **pytest** and FastAPI's `TestClient`

---

> 💡 **Remember**: Every developer started as a beginner. The fact that you're reading this
> guide means you're already on the right track. Don't try to memorize everything — understand
> the **concepts**, and the details will come with practice.
