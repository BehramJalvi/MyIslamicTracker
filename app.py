# app.py
# ─────────────────────────────────────────────
# Main Flask application – all routes live here
# ─────────────────────────────────────────────

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date, timedelta, datetime
from collections import defaultdict
import random
import string

from config import Config
from models import db, User, Family, Activity, Prayer

# ── App Setup ─────────────────────────────────
app = Flask(__name__)
app.config.from_object(Config)

# Attach database to app
db.init_app(app)

# ── Flask-Login Setup ─────────────────────────
login_manager = LoginManager(app)
login_manager.login_view = 'login'          # redirect here if not logged in
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    """Flask-Login calls this to get the current user object from the DB."""
    return User.query.get(int(user_id))


# ── Helper Functions ──────────────────────────

def generate_invite_code(length=8):
    """Generate a random alphanumeric invite code for a family.

    Ensures the code is unique (not already used by another family).
    """
    chars = string.ascii_uppercase + string.digits
    # Keep generating until we find a unique code (very unlikely to loop long)
    while True:
        code = ''.join(random.choices(chars, k=length))
        if not Family.query.filter_by(invite_code=code).first():
            return code


# The 5 daily prayers in order
PRAYERS = ['Fajr', 'Dhuhr', 'Asr', 'Maghrib', 'Isha']

# Motivational Islamic reminders shown when a prayer is missed
REMINDERS = [
    "🌙 'Indeed, prayer has been decreed upon the believers a decree of specified times.' – Quran 4:103",
    "⭐ The Prophet ﷺ said: 'The first matter that the slave will be brought to account for on the Day of Judgment is the prayer.'",
    "🤲 'Verily, prayer restrains from shameful and unjust deeds.' – Quran 29:45",
    "💚 Every prayer is a direct conversation with Allah. Don't miss it.",
    "🌸 'Salah is the pillar of the religion. Whoever establishes it, establishes the religion.' – Hadith",
    "☀️ Remember, Allah is always waiting for you to return. It's never too late to pray.",
]


def get_todays_prayers(user_id):
    """
    Return today's prayer records for a user.
    If no records exist yet for today, create them as 'pending'.
    """
    today = date.today()
    prayers = Prayer.query.filter_by(user_id=user_id, date=today).all()

    # If prayers haven't been created for today yet, create them
    if not prayers:
        for name in PRAYERS:
            p = Prayer(user_id=user_id, prayer_name=name, date=today, status='pending')
            db.session.add(p)
        db.session.commit()
        prayers = Prayer.query.filter_by(user_id=user_id, date=today).all()

    # Return as a dict: {'Fajr': <Prayer obj>, ...}
    return {p.prayer_name: p for p in prayers}


# ── ROUTES ────────────────────────────────────

# ── Home ──────────────────────────────────────
@app.route('/')
def index():
    """Redirect logged-in users to dashboard, others to login."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


# ── Register ──────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username    = request.form.get('username', '').strip()
        email       = request.form.get('email', '').strip()
        password    = request.form.get('password', '')
        family_name = request.form.get('family_name', '').strip()
        invite_code = request.form.get('invite_code', '').strip()

        # Basic validation
        if not username or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')

        # Check username/email uniqueness
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return render_template('register.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('register.html')

        # Determine family: join existing or create new
        family = None
        role   = 'member'

        if invite_code:
            # Join an existing family using invite code
            family = Family.query.filter_by(invite_code=invite_code).first()
            if not family:
                flash('Invalid invite code. Please check and try again.', 'danger')
                return render_template('register.html')
        elif family_name:
            # Create a brand-new family; this user becomes admin
            family = Family(name=family_name, invite_code=generate_invite_code())
            db.session.add(family)
            db.session.flush()  # get the family.id before committing
            role = 'admin'
        else:
            flash('Please either create a family or enter an invite code.', 'danger')
            return render_template('register.html')

        # Hash the password before saving (NEVER store plain text)
        hashed_pw = generate_password_hash(password)

        user = User(
            username  = username,
            email     = email,
            password  = hashed_pw,
            role      = role,
            family_id = family.id
        )
        db.session.add(user)
        db.session.commit()

        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


# ── Login ─────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        user = User.query.filter_by(email=email).first()

        # check_password_hash compares plain password with hashed one
        if user and check_password_hash(user.password, password):
            login_user(user, remember=remember)
            # Redirect to the page the user originally tried to visit
            next_page = request.args.get('next')
            flash(f'Assalamu Alaikum, {user.username}! 🌙', 'success')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Incorrect email or password.', 'danger')

    return render_template('login.html')


# ── Logout ────────────────────────────────────
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out. Ma\'a salama! 🌿', 'info')
    return redirect(url_for('login'))


# ── Dashboard ─────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    today = date.today()

    # Get or create today's prayer records
    prayers_dict = get_todays_prayers(current_user.id)
    prayers_list = [prayers_dict.get(p, None) for p in PRAYERS]

    # Count how many prayers are completed today
    completed_count = sum(1 for p in prayers_dict.values() if p.status == 'completed')

    # Check for missed prayers → show motivational reminder
    missed_count = sum(1 for p in prayers_dict.values() if p.status == 'missed')
    reminder = None
    if missed_count > 0:
        reminder = random.choice(REMINDERS)

    # Today's non-prayer activities
    todays_activities = Activity.query.filter_by(
        user_id=current_user.id, date=today
    ).order_by(Activity.created_at.desc()).all()

    # Family summary: prayer completion for each member today
    family_summary = []
    if current_user.family:
        for member in current_user.family.members:
            member_prayers = Prayer.query.filter_by(user_id=member.id, date=today).all()
            done = sum(1 for p in member_prayers if p.status == 'completed')
            family_summary.append({
                'username': member.username,
                'completed': done,
                'total': 5
            })

    return render_template('dashboard.html',
        today             = today,
        prayers_list      = prayers_list,
        prayer_names      = PRAYERS,
        completed_count   = completed_count,
        missed_count      = missed_count,
        reminder          = reminder,
        todays_activities = todays_activities,
        family_summary    = family_summary,
    )


# ── Update Prayer Status (AJAX) ───────────────
@app.route('/update_prayer', methods=['POST'])
@login_required
def update_prayer():
    """
    Called via JavaScript (fetch) when user clicks a prayer button.
    Returns JSON so the page updates without a full reload.
    """
    prayer_id = request.form.get('prayer_id')
    status    = request.form.get('status')  # 'completed' or 'missed'

    prayer = Prayer.query.get(prayer_id)
    if not prayer or prayer.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Not found'}), 404

    prayer.status = status
    db.session.commit()

    # Count today's completed prayers for the badge
    today = date.today()
    completed = Prayer.query.filter_by(
        user_id=current_user.id, date=today, status='completed'
    ).count()

    return jsonify({'success': True, 'completed': completed})


# ── Add Activity ──────────────────────────────
@app.route('/add_activity', methods=['GET', 'POST'])
@login_required
def add_activity():
    if request.method == 'POST':
        activity_type = request.form.get('activity_type')
        date_str      = request.form.get('date')
        status        = request.form.get('status', 'completed')
        details       = request.form.get('details', '').strip()

        if not activity_type or not date_str:
            flash('Activity type and date are required.', 'danger')
            return render_template('add_activity.html')

        # Convert string date → Python date object
        activity_date = datetime.strptime(date_str, '%Y-%m-%d').date()

        activity = Activity(
            user_id       = current_user.id,
            activity_type = activity_type,
            date          = activity_date,
            status        = status,
            details       = details
        )
        db.session.add(activity)
        db.session.commit()

        flash('Activity recorded! Jazak Allah Khair 🌟', 'success')
        return redirect(url_for('dashboard'))

    # Pre-fill today's date in the form
    return render_template('add_activity.html', today=date.today().isoformat())


# ── Reports ───────────────────────────────────
@app.route('/report')
@login_required
def report():
    """
    Build data for Chart.js charts:
    1. Weekly prayer consistency (last 7 days)
    2. Qur'an reading (last 30 days)
    3. Family prayer participation (today)
    """
    today = date.today()

    # ── Chart 1: Weekly Prayer Consistency ──
    # For each of the last 7 days, count completed prayers
    labels_7   = []
    completed_7 = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        labels_7.append(d.strftime('%a %d'))
        count = Prayer.query.filter_by(
            user_id=current_user.id, date=d, status='completed'
        ).count()
        completed_7.append(count)

    # ── Chart 2: Qur'an Reading (last 30 days) ──
    labels_30     = []
    quran_30      = []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        labels_30.append(d.strftime('%b %d'))
        count = Activity.query.filter_by(
            user_id=current_user.id,
            activity_type='quran',
            date=d,
            status='completed'
        ).count()
        quran_30.append(count)

    # ── Chart 3: Family Participation (today) ──
    family_labels = []
    family_data   = []
    if current_user.family:
        for member in current_user.family.members:
            prayers = Prayer.query.filter_by(user_id=member.id, date=today).all()
            done = sum(1 for p in prayers if p.status == 'completed')
            family_labels.append(member.username)
            family_data.append(done)

    # ── Activity Summary for the past 7 days ──
    activity_types = ['salah', 'quran', 'fasting', 'charity', 'other']
    activity_totals = {}
    for atype in activity_types:
        count = Activity.query.filter(
            Activity.user_id == current_user.id,
            Activity.activity_type == atype,
            Activity.date >= (today - timedelta(days=7))
        ).count()
        activity_totals[atype] = count

    return render_template('report.html',
        labels_7        = labels_7,
        completed_7     = completed_7,
        labels_30       = labels_30,
        quran_30        = quran_30,
        family_labels   = family_labels,
        family_data     = family_data,
        activity_totals = activity_totals,
    )


# ── Family Management ─────────────────────────
@app.route('/family')
@login_required
def family():
    """Show family info. Admin can see the invite code."""
    if not current_user.family:
        flash('You are not in a family yet.', 'warning')
        return redirect(url_for('dashboard'))

    members = User.query.filter_by(family_id=current_user.family_id).all()
    return render_template('family.html',
        family  = current_user.family,
        members = members,
    )


# ── Remove Family Member (Admin only) ─────────
@app.route('/family/remove/<int:user_id>', methods=['POST'])
@login_required
def remove_member(user_id):
    if not current_user.is_admin():
        flash('Only admins can remove members.', 'danger')
        return redirect(url_for('family'))

    user = User.query.get_or_404(user_id)

    # Don't allow admin to remove themselves
    if user.id == current_user.id:
        flash('You cannot remove yourself.', 'danger')
        return redirect(url_for('family'))

    user.family_id = None
    db.session.commit()
    flash(f'{user.username} has been removed from the family.', 'success')
    return redirect(url_for('family'))


# ── Activity History ──────────────────────────
@app.route('/activities')
@login_required
def activities():
    """Show all past activities for the current user."""
    all_activities = Activity.query.filter_by(user_id=current_user.id)\
        .order_by(Activity.date.desc()).all()
    return render_template('activities.html', activities=all_activities)


# ── Database Initialization & Sample Data ─────
def create_sample_data():
    """
    Creates sample family + users + activities so you can test the app
    immediately after setup. Only runs if no users exist.
    """
    if User.query.first():
        return  # Already has data, skip

    print("Creating sample data...")

    # Create a sample family
    family = Family(name='Al-Rahman Family', invite_code='DEMO1234')
    db.session.add(family)
    db.session.flush()

    # Create admin user (password: admin123)
    admin = User(
        username  = 'Ahmad',
        email     = 'ahmad@example.com',
        password  = generate_password_hash('admin123'),
        role      = 'admin',
        family_id = family.id
    )
    db.session.add(admin)

    # Create a second member (password: member123)
    member = User(
        username  = 'Fatima',
        email     = 'fatima@example.com',
        password  = generate_password_hash('member123'),
        role      = 'member',
        family_id = family.id
    )
    db.session.add(member)
    db.session.flush()

    # Add some sample prayer records for the past week
    today = date.today()
    for i in range(7):
        d = today - timedelta(days=i)
        for prayer_name in PRAYERS:
            # Randomly set some as completed, some as missed
            status = 'completed' if random.random() > 0.2 else 'missed'
            p = Prayer(user_id=admin.id, prayer_name=prayer_name, date=d, status=status)
            db.session.add(p)

    # Add some sample activities
    sample_activities = [
        ('quran',   'Read 2 pages of Surah Al-Baqarah'),
        ('fasting', 'Fasted on Monday (Sunnah fast)'),
        ('charity', 'Donated to local masjid'),
        ('quran',   'Completed Juz 1'),
        ('other',   'Attended Friday Khutbah'),
    ]
    for i, (atype, detail) in enumerate(sample_activities):
        a = Activity(
            user_id       = admin.id,
            activity_type = atype,
            date          = today - timedelta(days=i),
            status        = 'completed',
            details       = detail
        )
        db.session.add(a)

    db.session.commit()
    print("Sample data created! Login: ahmad@example.com / admin123")


# ── Context Processor ────────────────────────
@app.context_processor
def inject_now():
    """Make 'now' available in ALL templates automatically."""
    return {'now': datetime.utcnow()}


# ── App Entry Point ───────────────────────────
if __name__ == '__main__':
    with app.app_context():
        db.create_all()          # Create all tables
        create_sample_data()     # Add sample data for testing
    app.run(debug=True)