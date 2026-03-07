from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os
import time
from dotenv import load_dotenv
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from azure.ai.transcription import TranscriptionClient
from azure.ai.transcription.models import TranscriptionContent, TranscriptionOptions

app = Flask(__name__)
CORS(app)
load_dotenv()

# Configuration des dossiers
UPLOAD_FOLDER = 'recordings'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Configuration Azure
ENDPOINT = os.getenv("AZURE_SPEECH_ENDPOINT")
API_KEY = os.getenv("AZURE_SPEECH_API_KEY")
LANGUAGE_ENDPOINT = os.getenv("AZURE_LANGUAGE_ENDPOINT")
LANGUAGE_KEY = os.getenv("AZURE_LANGUAGE_KEY")

def db():
    return mysql.connector.connect(
        # On utilise le nom du service défini dans docker-compose.yml par défaut
        host=os.getenv('DB_HOST', 'db-fvuejs'), 
        user=os.getenv('DB_USER', 'user'),
        password=os.getenv('DB_PASSWORD', 'password'),
        database=os.getenv('DB_NAME', 'mediscribe'),
        port=int(os.getenv('DB_PORT', 3306)) # Toujours forcer en entier pour le port
    )

# --- NOUVEAU : Création automatique de la table ---
def init_db():
    time.sleep(15)
    try:
        c = db()
        cur = c.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS consultations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                audio_path VARCHAR(255),
                transcription TEXT,
                symptomes TEXT,
                diagnostic TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        c.commit()
        cur.close()
        c.close()
        print("✅ Base de données prête.")
    except Exception as e:
        print(f"❌ Erreur BDD : {e}")

def analyser_resume(texte):
    try:
        client = TextAnalyticsClient(LANGUAGE_ENDPOINT, AzureKeyCredential(LANGUAGE_KEY))
        input_conversation = [{
            "id": "1", "language": "fr", "modality": "text",
            "conversationItems": [
                {"id": "1", "participantId": "Patient", "text": texte, "role": "User"}
            ]
        }]

        poller = client.begin_analyze_conversation(
            task_batches=[{
                "taskName": "Resume Consultation",
                "kind": "ConversationalSummarizationTask",
                "parameters": {"summaryAspects": ["issue", "resolution"]}
            }],
            conversation_batches=input_conversation
        )
        
        resultat_job = poller.result()
        resume_final = {"symptomes": "Non détecté", "diagnostic": "Non détecté"}

        # Extraction sécurisée du JSON de réponse
        for result in resultat_job:
            for task in result.tasks.items:
                for conversation in task.results.conversations:
                    for summary in conversation.summaries:
                        if summary.aspect == "issue":
                            resume_final["symptomes"] = summary.text
                        elif summary.aspect == "resolution":
                            resume_final["diagnostic"] = summary.text
        return resume_final
    except Exception as e:
        print(f"Erreur Azure Language: {e}")
        return {"symptomes": "Erreur d'analyse", "diagnostic": "Erreur d'analyse"}

@app.route('/api/upload', methods=['POST'])
def upload_and_transcribe():
    audio_file = request.files.get('audio')
    if not audio_file:
        return jsonify({'error': 'Aucun fichier audio'}), 400

    file_path = os.path.join(UPLOAD_FOLDER, audio_file.filename)
    audio_file.save(file_path)

    try:
        # 1. Transcription
        client = TranscriptionClient(endpoint=ENDPOINT, credential=AzureKeyCredential(API_KEY))
        with open(file_path, "rb") as f:
            options = TranscriptionOptions(locales=["fr-FR"]) 
            request_content = TranscriptionContent(definition=options, audio=f)
            result = client.transcribe(request_content)
            transcribed_text = result.combined_phrases[0].text
        
        # 2. Résumé (Symptômes & Diagnostic)
        resumes = analyser_resume(transcribed_text)

        # 3. Sauvegarde BDD
        conn = db()
        cur = conn.cursor()
        cur.execute(
            'INSERT INTO consultations (audio_path, transcription, symptomes, diagnostic) VALUES (%s, %s, %s, %s)',
            (file_path, transcribed_text, resumes["symptomes"], resumes["diagnostic"])
        )
        conn.commit()
        cur.close()
        conn.close()

        return jsonify({
            'text': transcribed_text,
            'symptomes': resumes["symptomes"],
            'diagnostic': resumes["diagnostic"]
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/consultations', methods=['GET'])
def get_consultations():
    conn = db()
    cur = conn.cursor(dictionary=True)
    cur.execute('SELECT * FROM consultations ORDER BY id DESC')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)

@app.route('/api/clear_history', methods=['POST'])
def clear_history():
    conn = db()
    cur = conn.cursor()
    cur.execute("TRUNCATE TABLE consultations") 
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({'status': 'Historique vidé'})

if __name__ == '__main__':
    init_db() 
    app.run(host='0.0.0.0', port=5000, debug=True)
    