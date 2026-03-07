# 🩺 Projet : MediScribe IA

## 📝 Présentation du projet
**MediScribe IA** est une application web intelligente conçue pour assister les professionnels de santé lors des consultations médicales. En intégrant des modèles de traitement du langage naturel (NLP), l'application transforme les échanges verbaux entre le médecin et le patient en comptes-rendus structurés et exploitables.

## 🚀 Le Problème : La charge administrative médicale
Aujourd'hui, un médecin passe en moyenne **30% à 50% de son temps** à rédiger des notes de consultation et à saisir des données dans des dossiers informatisés. Cette charge administrative :
* Réduit le temps d'écoute active accordé au patient.
* Augmente le risque d'erreurs de saisie par fatigue.
* Prolonge les journées de travail des praticiens.

**MediScribe IA** résout ce problème en automatisant la prise de notes. Le médecin peut se concentrer sur l'humain, tandis que l'IA s'occupe de la synthèse.

## ✨ Fonctionnalités clés (Prototype)
- **Capture Audio :** Enregistrement direct de la consultation via l'interface.
- **Synthèse Automatique :** Extraction intelligente des symptômes, du diagnostic et des prescriptions (Modèle IA de résumé).
- **Archivage Sécurisé :** Stockage des informations patient et des résumés dans une base de données MySQL.
- **Gestion des Fichiers :** Possibilité de télécharger l'audio original de la consultation pour archive légale.

## 🛠️ Stack Technique
- **Frontend :** Vue.js (Interface utilisateur réactive)
- **Backend :** Flask (API Python pour le traitement des données et de l'IA)
- **Base de données :** MySQL (Persistance des données patients)
- **Conteneurisation :** Docker & Docker Compose (Déploiement simplifié)

## 🛠️ Installation et Configuration

## la marche à suivre pour installer ces dépendances ainsi que les variables d'environnement nécessaires

- **creer un environnement virtuel a la racine du dossier backend** 
- **Un environnement virtuel activé (`.venv`) :** installez les bibliothèques nécessaires : pip install flask python-dotenv azure-ai-transcription azure-core
- **saisir ces packages azure-ai-transcription azure-identity dans le fichier requirement.txt et l'enregistrer a l'aide de cette commande pip install -r requirements.txt**
- **creer un fichier .env a la racine du dossier backend:** saisir mes cles et points de terminaisons en les definissant comme suite: AZURE_SPEECH_ENDPOINT="<your-speech-endpoint>" ; AZURE_SPEECH_API_KEY="<your-api-key>"
- **creer un fichier .gitignore(a la racine du dossier backend) pour ne pas exposer les ressources se trouvant dans le fichier .env**

## 👥 Membre du groupe
* **MEGUIFO FOTSO Lareine** 