# 💬 Django Redis Chat

A real-time group chat application built with **Django**, **Django Channels**, **WebSockets**, **Redis**, and **Daphne**. Users can join named chat rooms, send messages instantly, and see full chat history — all without page refreshes.

---

## 📸 Screenshots

> **Note:** Replace the images below with real screenshots by saving them to the `screenshots/` folder and pushing to GitHub.

---

### 🏠 Rooms List
**URL:** `http://127.0.0.1:8080/rooms/`

<p align="center">
  <img src="https://placehold.co/900x500/0d1117/58a6ff?text=Rooms+List+Page" alt="Rooms List" width="900"/>
</p>

Browse all available chat rooms. Each card shows the room name, slug, member count, and a Join button.

---

### 🚪 Join a Room
**URL:** `http://127.0.0.1:8080/rooms/<slug>/join/`

<p align="center">
  <img src="https://placehold.co/900x500/0d1117/58a6ff?text=Join+Room+Page" alt="Join Room" width="900"/>
</p>

Enter a display name to join the room. No account required — name is stored in your session.

---

### 💬 Live Chat Room
**URL:** `http://127.0.0.1:8080/rooms/<slug>/`

<p align="center">
  <img src="https://placehold.co/900x500/0d1117/58a6ff?text=Live+Chat+Room" alt="Chat Room" width="900"/>
</p>

Real-time chat with WebSocket. Your messages appear on the right (blue), others on the left. System join/leave notices shown in the centre.

---

### ⚙️ Admin Panel
**URL:** `http://127.0.0.1:8080/admin/`

<p align="center">
  <img src="https://placehold.co/900x500/0d1117/58a6ff?text=Django+Admin+Panel" alt="Admin Panel" width="900"/>
</p>

Create and manage chat rooms, view all messages and members.

---

### How to add real screenshots

1. Run the app and take screenshots of each page
2. Save them as:
   ```
   screenshots/rooms.png
   screenshots/join.png
   screenshots/chat.png
   screenshots/admin.png
   ```
3. Update the image tags in this README to point to the local files:
   ```markdown
   ![Rooms List](screenshots/rooms.png)
   ```
4. Commit and push:
   ```bash
   git add screenshots/ README.md
   git commit -m "add real screenshots"
   git push
   ```

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | Django 6.1 |
| WebSocket server | Daphne (ASGI) |
| Real-time layer | Django Channels 4 |
| Message bus | Redis 8.0 via `channels_redis` |
| Database | SQLite (dev) |
| Frontend | Vanilla JS + WebSocket API |
| Python | 3.12 |

---

## 🏗️ Project Structure

```
CHATAPP/
├── mysite/                       # Django project root
│   ├── manage.py
│   ├── mysite/                   # Project config
│   │   ├── settings.py           # Django settings + channel layers
│   │   ├── urls.py               # Root URL config
│   │   ├── asgi.py               # ASGI entry point (HTTP + WebSocket)
│   │   └── wsgi.py
│   └── myapp/                    # Chat application
│       ├── models.py             # ChatRoom, Message models
│       ├── views.py              # index, join, room views
│       ├── consumers.py          # WebSocket consumer (ChatConsumer)
│       ├── routing.py            # WebSocket URL routing
│       ├── urls.py               # HTTP URL routing
│       ├── admin.py              # Admin registration
│       └── templates/myapp/
│           ├── base.html         # Shared layout + nav
│           ├── index.html        # Room listing page
│           ├── join.html         # Username entry page
│           └── room.html         # Live chat UI
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 How It Works

### Message Flow

```
User types message → presses Enter
        │
        │  WebSocket
        ▼
consumers.py → receive()
        │
        ├─► save_message()  ──► SQLite (permanent history)
        │
        └─► group_send()    ──► Redis (message bus)
                                    │
                        ┌───────────┴───────────┐
                        ▼                       ▼
                  Consumer (User B)      Consumer (User C)
                        │                       │
                   self.send()             self.send()
                        │                       │
                   WebSocket               WebSocket
                        │                       │
                  Browser renders         Browser renders
                  bubble instantly        bubble instantly
```

### Redis Role

Redis acts as the **shared message bus** between all WebSocket connections. Without Redis, two users connected to different server processes could not exchange messages. Redis makes the channel layer work across any number of connections and processes.

```
Without Redis (InMemory):  Single process only, messages lost on restart
With Redis:                Multi-process, multi-server, messages survive restarts
```

### Session-based Identity

No login required. Users enter a display name on the join page, which is stored in the Django session cookie. The WebSocket consumer reads this name from the session at connect time.

---

## 🛠️ Local Setup

### Prerequisites

- Python 3.12+
- Redis 7+ running on port 6380 (or adjust `settings.py`)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/MSIVAPAPARAO13/django-redis-chat.git
cd django-redis-chat
```

### 2. Create and activate virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run database migrations

```bash
cd mysite
python manage.py migrate
```

### 5. Create a superuser

```bash
python manage.py createsuperuser
```

### 6. Start Redis (Windows)

```bash
# Download Redis 8 for Windows from:
# https://github.com/redis-windows/redis-windows/releases
redis-server --port 6380
```

### 7. Start the ASGI server

```bash
daphne -b 127.0.0.1 -p 8080 mysite.asgi:application
```

### 8. Open the app

| URL | Purpose |
|---|---|
| `http://127.0.0.1:8080/rooms/` | View all chat rooms |
| `http://127.0.0.1:8080/rooms/<slug>/join/` | Join a room |
| `http://127.0.0.1:8080/rooms/<slug>/` | Live chat |
| `http://127.0.0.1:8080/admin/` | Admin panel |

---

## 📦 Dependencies

```
django>=6.1
channels>=4.0
daphne>=4.0
channels_redis>=4.0
redis>=4.6
```

---

## 🗄️ Models

### ChatRoom
| Field | Type | Description |
|---|---|---|
| `name` | CharField | Display name of the room |
| `slug` | SlugField | URL-safe unique identifier |
| `members` | ManyToManyField | Registered users in the room |

### Message
| Field | Type | Description |
|---|---|---|
| `room` | ForeignKey | The room this message belongs to |
| `sender` | ForeignKey | Auth user (null for guest users) |
| `content` | TextField | Message text |
| `created_at` | DateTimeField | Auto-set timestamp |

---

## 🔌 Key Configuration — settings.py

```python
# ASGI application
ASGI_APPLICATION = 'mysite.asgi.application'

# Redis channel layer
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [('127.0.0.1', 6380)],
        },
    },
}
```

---

## ✨ Features

- ✅ Real-time messaging via WebSockets
- ✅ Multiple named chat rooms
- ✅ Guest login — no account needed, just a display name
- ✅ Messages saved to database (full history on page load)
- ✅ Your messages right-aligned (blue), others left-aligned
- ✅ System join/leave notifications
- ✅ Redis-backed channel layer (production-ready message bus)
- ✅ Dark UI with no external CSS dependencies
- ✅ Django Admin for room management

---

## 📝 Adding Screenshots

To add real screenshots:

1. Take screenshots of the running app
2. Save them into a `screenshots/` folder at the project root:
   ```
   screenshots/
   ├── rooms.png
   ├── join.png
   ├── chat.png
   └── admin.png
   ```
3. Commit and push — the images will appear in this README automatically.

---

## 👤 Author

**MSIVAPAPARAO13**
- GitHub: [@MSIVAPAPARAO13](https://github.com/MSIVAPAPARAO13)

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
