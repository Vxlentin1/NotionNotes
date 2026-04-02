"""
Configuration centrale de l'application.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# --- Notion ---
NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "")

# --- Google Gemini ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-flash-latest"

# --- Étiquettes disponibles (correspondant à ta DB Notion) ---
LABELS = [
    {"name": "Cisco",           "color": "#8B8B8B"},
    {"name": "Docker",          "color": "#6B5CE7"},
    {"name": "Cyber",           "color": "#27AE60"},
    {"name": "Windows",         "color": "#8E44AD"},
    {"name": "Linux",           "color": "#E74C3C"},
    {"name": "Cours",           "color": "#7F8C8D"},
    {"name": "Microsoft",       "color": "#2980B9"},
    {"name": "Réseau",          "color": "#D4B896"},
    {"name": "Software",        "color": "#9B8057"},
    {"name": "Powershell",      "color": "#C0392B"},
    {"name": "ActiveDirectory", "color": "#1A5276"},
]

# --- Template de mise en page Notion ---
# Définit la structure homogène de chaque note générée
NOTE_TEMPLATE_SECTIONS = [
    "summary",       # Callout résumé
    "objectives",    # Objectifs
    "prerequisites", # Prérequis
    "steps",         # Étapes techniques (avec blocs de code)
    "conclusion",    # Points clés / conclusion
    "resources",     # Ressources et liens utiles
]
