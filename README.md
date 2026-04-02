# 🚀 Notion AI Note Generator

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Gemini](https://img.shields.io/badge/Google_Gemini-AI--Model-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://aistudio.google.com/)
[![Notion](https://img.shields.io/badge/Notion-API-000000?style=for-the-badge&logo=notion&logoColor=white)](https://developers.notion.com/)
[![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

Une application web puissante pour automatiser la création de notes techniques structurées dans **Notion** grâce à l'IA **Google Gemini (Flash)**.

---

## 🌟 Points Forts

*   **Intelligence Artificielle** : Utilise Gemini pour générer du contenu technique pertinent (Résumé, Objectifs, Étapes, Code).
*   **Intégration Native** : Publication directe dans une base de données Notion avec un formatage riche (Callouts, Listes, Blocs de code).
*   **Multi-catégories** : Supporte plusieurs types de notes (Cisco, Docker, Linux, etc.) avec des tags automatiques.
*   **Prêt pour Docker** : Déploiement simplifié via Docker et Docker Compose.
*   **Interface Moderne** : UI réactive et intuitive développée avec FastAPI et VanillaJS.

---

## 🛠️ Installation et Configuration

### 1. Prérequis (API Keys)

Pour faire fonctionner ce projet, vous aurez besoin de :
1.  **Notion API Key** : Créez une intégration sur [developers.notion.com](https://www.notion.so/my-integrations).
2.  **Notion Database ID** : L'ID de 32 caractères de votre base de données Notion (assurez-vous d'avoir "invité" votre intégration sur la page).
3.  **Google Gemini API Key** : Obtenez une clé gratuite sur [Google AI Studio](https://aistudio.google.com/).

### 2. Configuration locale

Clonez le dépôt :

```bash
git clone https://github.com/Vxlentin1/NotionNotes.git
cd NotionNotes
```

Et créez un fichier `.env` à la racine :

```env
NOTION_API_KEY=votre_secret_notion
NOTION_DATABASE_ID=votre_id_database
GEMINI_API_KEY=votre_cle_gemini
```

---

## 🚀 Déploiement

### Option A : Docker (Recommandé)

Le moyen le plus simple et propre de lancer le projet :

```bash
# Construire et lancer
docker-compose up -d --build
```
L'application sera accessible sur **[http://localhost:8000](http://localhost:8000)**.

### Option B : Installation Manuelle

```bash
# 1. Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Ou .\venv\Scripts\activate sur Windows

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer le serveur
python main.py
```

---

## 📂 Architecture du Projet

```text
├── main.py              # Serveur FastAPI & Routes API
├── config.py            # Configuration & Définition des Labels
├── ai_generator.py      # Logique de génération de prompt Gemini
├── notion_publisher.py  # Publication vers l'API Notion (Block SDK)
├── static/              # Fichiers statiques (CSS, JS, Images)
├── templates/           # Templates HTML Jinja2
├── Dockerfile           # Configuration Docker
└── docker-compose.yml   # Orchestration des conteneurs
```

---

## 🔒 Sécurité

> [!CAUTION]
> **Ne jamais pousser votre fichier `.env` sur un dépôt public !**
> Le fichier `.gitignore` inclus ignorera automatiquement vos secrets, mais restez vigilant.

---

## 🎨 Personnalisation

Vous pouvez modifier les catégories disponibles en éditant la liste `LABELS` dans `config.py`. Assurez-vous que les noms correspondent exactement aux options de votre propriété "Multi-select" dans Notion.

---

## 📄 Licence

Ce projet est sous licence MIT. Libre à vous de l'utiliser et de le modifier !
