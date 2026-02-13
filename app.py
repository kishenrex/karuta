import os
import threading
from flask import Flask, render_template, request, jsonify, send_from_directory
import yt_dlp

app = Flask(__name__)
BASE_DIR = os.path.join(os.getcwd(), 'downloads')

# Ensure downloads directory exists
if not os.path.exists(BASE_DIR):
    os.makedirs(BASE_DIR)

def download_playlist_thread(url):
    options = {
        'format': 'bestaudio/best',
        
        'outtmpl': os.path.join(BASE_DIR, '%(playlist_title)s/%(title)s.%(ext)s'),
        'download_archive': os.path.join(BASE_DIR, 'archive.txt'),
        'nooverwrites': True,
        'quiet': True,
        'ignoreerrors': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])
        print(f"Finished downloading: {url}")
    except Exception as e:
        print(f"Error downloading: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url')
    if not url:
        return jsonify({'status': 'error', 'message': 'No URL provided'}), 400
    
    # Start download in a background thread
    thread = threading.Thread(target=download_playlist_thread, args=(url,))
    thread.start()
    
    return jsonify({'status': 'success', 'message': 'Download started in background!'})

@app.route('/playlists')
def list_playlists():
    """Returns a list of folders (playlists) in the downloads directory."""
    if not os.path.exists(BASE_DIR):
        return jsonify([])
    playlists = [d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d))]
    return jsonify(playlists)

@app.route('/songs/<playlist_name>')
def list_songs(playlist_name):
    path = os.path.join(BASE_DIR, playlist_name)
    if not os.path.exists(path):
        return jsonify([])
    
    allowed_extensions = ('.mp3', '.m4a', '.flac', '.webm', '.opus', '.ogg')
    
    songs = [f for f in os.listdir(path) if f.lower().endswith(allowed_extensions)]
    return jsonify(songs)

@app.route('/stream/<playlist_name>/<filename>')
def stream_audio(playlist_name, filename):
    """Serves the actual audio file to the browser."""
    return send_from_directory(os.path.join(BASE_DIR, playlist_name), filename)

if __name__ == '__main__':
    app.run(debug=True, port=5001)