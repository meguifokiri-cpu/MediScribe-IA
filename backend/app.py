from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector, os

app = Flask(__name__)
CORS(app)

# Dossier pour stocker les enregistrements audio (Gestion de fichier)
UPLOAD_FOLDER = 'recordings'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def db():
    return mysql.connector.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        port=os.getenv('DB_PORT')
    )

@app.route('/api/consultations', methods=['GET'])
def get_consultations():
    c = db()
    cur = c.cursor(dictionary=True)
    # Structure de table pour le milieu médical
    cur.execute('''CREATE TABLE IF NOT EXISTS consultations (
        id INT AUTO_INCREMENT PRIMARY KEY, 
        audio_path VARCHAR(255),
        symptomes TEXT, 
        diagnostic TEXT, 
        ordonnance TEXT
    )''')
    cur.execute('SELECT * FROM consultations ORDER BY id DESC')
    return jsonify(cur.fetchall())

@app.route('/api/upload', methods=['POST'])
def upload_and_save():
    # Simulation du workflow : on reçoit l'audio et les textes manuels
    audio_file = request.files.get('audio')
    symptomes = request.form.get('symptomes')
    diagnostic = request.form.get('diagnostic')
    ordonnance = request.form.get('ordonnance')
    
    filename = ""
    if audio_file:
        filename = os.path.join(UPLOAD_FOLDER, audio_file.filename)
        audio_file.save(filename)
    
    c = db()
    cur = c.cursor()
    cur.execute(
        'INSERT INTO consultations (audio_path, symptomes, diagnostic, ordonnance) VALUES (%s, %s, %s, %s)',
        (filename, symptomes, diagnostic, ordonnance)
    )
    c.commit()
    return jsonify({'status': 'Consultation sauvegardée'})

app.run(host='0.0.0.0', port=5000)