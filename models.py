# models.py
# ─────────────────────────────────────────────
# Database models (tables) for our application
# Each class = one table in SQLite
# ─────────────────────────────────────────────

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

# Create the SQLAlchemy object (we attach it to the app later in app.py)
db = SQLAlchemy()


# ── Family Table ──────────────────────────────
class Family(db.Model):
    """Represents a family group. Multiple users can belong to one family."""
    __tablename__ = 'family'

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    # invite_code lets other members join the family
    invite_code = db.Column(db.String(20), unique=True, nullable=False)

    # One family → many users (back-reference from User model)
    members = db.relationship('User', backref='family', lazy=True)

    def __repr__(self):
        return f'<Family {self.name}>'


# ── User Table ────────────────────────────────
class User(db.Model, UserMixin):
    """
    Represents a registered user.
    UserMixin gives Flask-Login helper methods:
      is_authenticated, is_active, get_id(), etc.
    """
    __tablename__ = 'user'

    id         = db.Column(db.Integer, primary_key=True)
    username   = db.Column(db.String(80),  unique=True, nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    # Store hashed password – NEVER store plain text
    password   = db.Column(db.String(200), nullable=False)
    role       = db.Column(db.String(10),  default='member')  # 'admin' or 'member'
    created_at = db.Column(db.DateTime,    default=datetime.utcnow)

    # Foreign key → which family this user belongs to
    family_id  = db.Column(db.Integer, db.ForeignKey('family.id'), nullable=True)

    # One user → many activities
    activities = db.relationship('Activity', backref='user', lazy=True)

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.username}>'


# ── Activity Table ────────────────────────────
class Activity(db.Model):
    """
    Stores every Islamic activity a user records.
    activity_type can be: salah, quran, fasting, charity, other
    """
    __tablename__ = 'activity'

    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    activity_type = db.Column(db.String(50),  nullable=False)   # e.g. 'salah'
    date          = db.Column(db.Date,         nullable=False)
    status        = db.Column(db.String(20),   default='completed')  # completed / missed
    details       = db.Column(db.String(300),  nullable=True)        # extra notes
    created_at    = db.Column(db.DateTime,     default=datetime.utcnow)

    def __repr__(self):
        return f'<Activity {self.activity_type} on {self.date}>'


# ── Prayer Table ──────────────────────────────
class Prayer(db.Model):
    """
    Tracks the 5 daily prayers individually.
    prayer_name: fajr, dhuhr, asr, maghrib, isha
    """
    __tablename__ = 'prayer'

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    prayer_name = db.Column(db.String(20), nullable=False)
    date        = db.Column(db.Date,       nullable=False)
    status      = db.Column(db.String(20), default='pending')  # completed / missed / pending
    created_at  = db.Column(db.DateTime,   default=datetime.utcnow)

    # Relationship back to user
    user = db.relationship('User', backref=db.backref('prayers', lazy=True))

    def __repr__(self):
        return f'<Prayer {self.prayer_name} {self.date} {self.status}>'
