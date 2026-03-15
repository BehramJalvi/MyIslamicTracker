# ☪ MyIslamicTracker – Family Islamic Activity Tracker

A simple web application for families to track daily Islamic activities including
prayers, Qur'an reading, fasting, charity, and other good deeds.

---

## 🚀 Quick Start

### 1. Install Python
Download Python 3.9+ from https://python.org

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

### 4. Open in browser
```
http://127.0.0.1:5000
```

---

## 🔑 Demo Accounts (auto-created on first run)

| Email                  | Password   | Role   |
|------------------------|------------|--------|
| ahmad@example.com      | admin123   | Admin  |
| fatima@example.com     | member123  | Member |

Family invite code: **DEMO1234**

---

## 📁 Project Structure

```
MyIslamicTracker/
├── app.py                  ← All routes & business logic
├── models.py               ← Database models (tables)
├── config.py               ← App configuration
├── requirements.txt        ← Python packages
├── README.md               ← This file
├── templates/
│   ├── base.html           ← Shared layout
│   ├── login.html          ← Login page
│   ├── register.html       ← Registration page
│   ├── dashboard.html      ← Main dashboard
│   ├── add_activity.html   ← Log an activity
│   ├── report.html         ← Charts & reports
│   ├── family.html         ← Family management
│   └── activities.html     ← Activity history
└── static/
    └── style.css           ← Custom styles
```

---

## ✨ Features

- **Authentication**: Register, Login, Logout with hashed passwords
- **Family System**: Create a family (become admin) or join with invite code
- **Prayer Tracker**: Mark each of 5 daily prayers completed/missed (live update)
- **Activity Logging**: Salah, Qur'an, Fasting, Charity, Dhikr, Other
- **Dashboard**: Today's summary, prayer status, family participation
- **Motivational Reminders**: Islamic reminders shown when prayers are missed
- **Reports**: 3 Chart.js charts — prayer consistency, Qur'an progress, family
- **Family Management**: Invite code, member list, admin controls

---

## 🛠 Tech Stack

- **Backend**: Python + Flask
- **Database**: SQLite + Flask-SQLAlchemy
- **Auth**: Flask-Login + Werkzeug password hashing
- **Frontend**: HTML + Bootstrap 5 + Chart.js
- **Fonts**: Google Fonts (Amiri + Nunito)

---

## 📖 How to Add Features

### Add a new page
1. Create `templates/mypage.html` extending `base.html`
2. Add route in `app.py`: `@app.route('/mypage')`
3. Add nav link in `templates/base.html`

### Add a new activity type
1. Add radio button in `add_activity.html`
2. Add emoji mapping in `dashboard.html` and `activities.html`

### Reset the database
Delete `database.db` and re-run `python app.py` — fresh DB with sample data.

---

## 🌐 Deploy for Free

**PythonAnywhere** (recommended for beginners):
1. Sign up at https://pythonanywhere.com
2. Upload your project files
3. Set up a Web App pointing to `app.py`
4. Done! Your app is live.

---

*Built with ❤️ for Muslim families. May Allah accept it. آمين*
