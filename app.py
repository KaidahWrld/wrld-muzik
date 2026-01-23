from flask import (
    Flask, render_template, request,
    redirect, url_for, send_from_directory, session
)
import os
import json
from werkzeug.utils import secure_filename

# ---------------- BASIC SETUP ----------------

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'wrld_muzik_secret'

SONGS_FILE = 'songs.json'

# ---------------- ENSURE FILES/FOLDERS EXIST ----------------

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

if not os.path.exists(SONGS_FILE):
    with open(SONGS_FILE, 'w', encoding='utf-8') as f:
        json.dump([], f)

# ---------------- HOME PAGE ----------------

@app.route('/')
def index():
    query = request.args.get('q', '').lower()

    with open(SONGS_FILE, 'r', encoding='utf-8') as f:
        songs = json.load(f)

    approved = [s for s in songs if s.get('status') == 'approved']

    if query:
        approved = [
            s for s in approved
            if query in s['artist'].lower()
            or query in s['title'].lower()
            or query in s['genre'].lower()
        ]

    trending = approved[:5]
    recent = approved[::-1][:5]

    return render_template(
        'index.html',
        trending=trending,
        recent=recent,
        query=query
    )

# ---------------- SERVE AUDIO FILES ----------------

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ---------------- UPLOAD PAGE ----------------

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        artist = request.form.get('artist')
        title = request.form.get('title')
        genre = request.form.get('genre')
        file = request.files.get('music')

        if file and artist and title:
            filename = secure_filename(f"{artist}-{title}-{file.filename}")
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

            with open(SONGS_FILE, 'r', encoding='utf-8') as f:
                songs = json.load(f)

            songs.append({
                "artist": artist,
                "title": title,
                "genre": genre,
                "filename": filename,
                "status": "pending"
            })

            with open(SONGS_FILE, 'w', encoding='utf-8') as f:
                json.dump(songs, f, indent=4, ensure_ascii=False)

        return redirect(url_for('index'))

    return render_template('upload.html')

# ---------------- ADMIN LOGIN ----------------

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if (
            request.form.get('username') == ADMIN_USERNAME and
            request.form.get('password') == ADMIN_PASSWORD
        ):
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))

    return render_template('admin_login.html')

# ---------------- ADMIN DASHBOARD ----------------

@app.route('/admin')
def admin_dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    with open(SONGS_FILE, 'r', encoding='utf-8') as f:
        songs = json.load(f)

    pending_songs = [s for s in songs if s.get('status') == 'pending']

    return render_template(
        'admin.html',
        pending_songs=pending_songs
    )

# ---------------- APPROVE SONG ----------------

@app.route('/admin/approve/<filename>')
def approve_song(filename):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    with open(SONGS_FILE, 'r', encoding='utf-8') as f:
        songs = json.load(f)

    for song in songs:
        if song['filename'] == filename:
            song['status'] = 'approved'

    with open(SONGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(songs, f, indent=4, ensure_ascii=False)

    return redirect(url_for('admin_dashboard'))

# ---------------- LOGOUT ----------------

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

# ---------------- RUN APP ----------------

if __name__ == '__main__':
    app.run(debug=True)

