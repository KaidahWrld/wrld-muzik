from flask import Flask, render_template, request, redirect, url_for, send_from_directory, session, flash
import os
import json
import werkzeug.utils

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'wrld_muzik_secret'

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "wrld123"

@app.route('/')
def index():
    # Get all songs safely
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        songs = []
    else:
        songs = [
            f for f in os.listdir(app.config['UPLOAD_FOLDER'])
            if f.lower().endswith(('.mp3', '.wav', '.ogg'))
        ]

    # Trending = first 5 only (NO duplication)
    trending = songs[:5]

    # Recently added = last 5 only
    recently_added = songs[-5:]

    return render_template(
        'index.html',
        trending=trending,
        recently_added=recently_added
    )


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/upload', methods=['GET', 'POST'])
def upload_page():
    if request.method == 'POST':
        artist = request.form.get('artist')
        title = request.form.get('title')
        genre = request.form.get('genre')
        file = request.files.get('music')

        if file and artist and title:
            filename = f"{artist}-{title}-{file.filename}"
            filename = werkzeug.utils.secure_filename(filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

            # Save metadata
            with open('songs.json', 'r', encoding='utf-8') as f:
                songs = json.load(f)

            songs.append({
                "artist": artist,
                "title": title,
                "genre": genre,
                "filename": filename,
                "status": "pending"
            })

            with open('songs.json', 'w', encoding='utf-8') as f:
                json.dump(songs, f, indent=4)

            return redirect(url_for('index'))

    return render_template('upload.html')

@app.route('/admin')
def admin_dashboard():
    with open('songs.json', 'r', encoding='utf-8') as f:
        songs = json.load(f)

    pending_songs = [s for s in songs if s['status'] == 'pending']
    return render_template('admin.html', pending_songs=pending_songs)

@app.route('/admin/approve/<filename>')
def approve_song(filename):
    with open('songs.json', 'r', encoding='utf-8') as f:
        songs = json.load(f)

    for song in songs:
        if song['filename'] == filename:
            song['status'] = 'approved'
            break

    with open('songs.json', 'w', encoding='utf-8') as f:
        json.dump(songs, f, indent=4)

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/reject/<filename>')
def reject_song(filename):
    with open('songs.json', 'r', encoding='utf-8') as f:
        songs = json.load(f)

    songs = [s for s in songs if s['filename'] != filename]

    with open('songs.json', 'w', encoding='utf-8') as f:
        json.dump(songs, f, indent=4)

    return redirect(url_for('admin_dashboard'))
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials")

    return render_template('admin_login.html')
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))


if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True)

