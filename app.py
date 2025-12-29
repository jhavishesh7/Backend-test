from flask import Flask, render_template, send_from_directory, url_for
from flask_socketio import SocketIO, emit
import random
import string
import os
import json

# #region agent log
log_path = r"e:\AI&ML\.cursor\debug.log"
def log_debug(session_id, run_id, hypothesis_id, location, message, data):
    try:
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps({"sessionId": session_id, "runId": run_id, "hypothesisId": hypothesis_id, "location": location, "message": message, "data": data, "timestamp": __import__('time').time() * 1000}) + '\n')
    except: pass
# #endregion

# Get the directory where this script is located
base_dir = os.path.dirname(os.path.abspath(__file__))

# #region agent log
log_debug("debug-session", "run1", "B", "app.py:15", "Base directory path", {"base_dir": base_dir, "css_exists": os.path.exists(os.path.join(base_dir, "style.css"))})
# #endregion

app = Flask(__name__, 
            template_folder=base_dir,
            static_folder=base_dir)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# #region agent log
log_debug("debug-session", "run1", "B", "app.py:22", "Flask static configuration", {"static_folder": app.static_folder, "static_url_path": app.static_url_path, "template_folder": app.template_folder})
# #endregion

socketio = SocketIO(app, cors_allowed_origins="*")

RANDOM_CHARS = string.ascii_letters + string.digits


def encode_word(word):
    if len(word) < 1:
        return word
    shifted = word[1:] + word[0]
    start = ''.join(random.choices(RANDOM_CHARS, k=3))
    end = ''.join(random.choices(RANDOM_CHARS, k=3))
    return start + shifted + end


def decode_word(word):
    if len(word) <= 6:
        return word
    core = word[3:-3]
    return core[-1] + core[:-1]


def encode_sentence(sentence):
    return " ".join(encode_word(w) for w in sentence.split(" "))


def decode_sentence(sentence):
    return " ".join(decode_word(w) for w in sentence.split(" "))


@app.route("/")
def index():
    # #region agent log
    log_debug("debug-session", "run1", "A", "app.py:47", "Index route called", {"template_path": os.path.join(app.template_folder, "index.html"), "template_exists": os.path.exists(os.path.join(app.template_folder, "index.html"))})
    # #endregion
    return render_template("index.html")

@app.route("/style.css")
def serve_css():
    # #region agent log
    css_path = os.path.join(base_dir, "style.css")
    log_debug("debug-session", "run1", "A", "app.py:53", "CSS route accessed", {"css_path": css_path, "exists": os.path.exists(css_path)})
    # #endregion
    return send_from_directory(base_dir, "style.css")

@app.route("/static/<path:filename>")
def serve_static(filename):
    # #region agent log
    file_path = os.path.join(base_dir, filename)
    log_debug("debug-session", "run1", "C", "app.py:59", "Static file requested", {"filename": filename, "file_path": file_path, "exists": os.path.exists(file_path)})
    # #endregion
    return send_from_directory(base_dir, filename)


@socketio.on('encode')
def handle_encode(data):
    text = data.get('text', '')
    result = encode_sentence(text)
    emit('result', {'result': result})


@socketio.on('decode')
def handle_decode(data):
    text = data.get('text', '')
    result = decode_sentence(text)
    emit('result', {'result': result})


@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('response', {'data': 'Connected to server'})


@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')


if __name__ == "__main__":
    socketio.run(app, debug=True)