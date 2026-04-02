"""
Génération du contenu de la note via Google Gemini.
Retourne un dict structuré prêt à être converti en blocs Notion.
"""
import json
import re
import google.generativeai as genai
from google.api_core import exceptions
from config import GEMINI_API_KEY, GEMINI_MODEL


def _clean_json(text: str) -> str:
    """Extrait le JSON brut d'une réponse Gemini (supprime les balises markdown)."""
    text = text.strip()
    # Supprimer les blocs ```json ... ```
    match = re.search(r"```(?:json)?\s*([\s\S]+?)```", text)
    if match:
        return match.group(1).strip()
    return text


def generate_note_content(topic: str, label: str, previous_data: dict = None, instruction: str = None, context_text: str = None) -> dict:
    """
    Appelle Gemini pour générer ou affiner le contenu structuré de la note.

    Args:
        topic: Description initiale ou sujet.
        label: Catégorie Notion.
        previous_data: Données de la note précédente (si affinement).
        instruction: Instruction spécifique pour l'affinement (si affinement).
        context_text: Texte extrait d'un document joint (contexte additionnel).
    """
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(GEMINI_MODEL)

    schema_instruction = """
Structure JSON exacte à respecter :
{
  "title": "Titre court et précis de la note",
  "icon": "Un seul Emoji pertinent pour le sujet (ex: 🔐, 💻, 🌐)",
  "summary": "Résumé en 2-3 phrases expliquant l'objectif de la note.",
  "objectives": ["Objectif 1", "Objectif 2"],
  "prerequisites": ["Prérequis 1"],
  "steps": [
    {
      "title": "Étape 1",
      "explanation": "Explication détaillée...",
      "code": "commande...",
      "code_language": "bash/powershell/etc."
    }
  ],
  "conclusion": ["Point clé 1"],
  "resources": [{"title": "Lien", "url": "https://..."}]
}
"""

    if previous_data and instruction:
        # Cas d'AFFINEMENT
        system_prompt = f"""Tu es un expert IT. Tu dois MODIFIER une note technique existante selon les instructions de l'utilisateur.
Garde la structure JSON et réponds UNIQUEMENT en JSON.
{schema_instruction}"""
        
        user_prompt = f"""Note actuelle :
{json.dumps(previous_data, indent=2, ensure_ascii=False)}

Instruction de modification : {instruction}"""
    else:
        # Cas de GÉNÉRATION INITIALE
        system_prompt = f"""Tu es un expert IT. Génère une note technique structurée en français pour un wiki Notion.
La catégorie est : {label}
Réponds UNIQUEMENT en JSON.
{schema_instruction}"""
        
        if context_text:
            system_prompt += f"\n\nIMPORTANT : Un document joint a été fourni pour cette note. PRIORISE les informations techniques contenues dans ce texte pour garantir l'exactitude de la note.\n\nContenu du document :\n{context_text[:15000]}" # Limite raisonnable de caractères

        user_prompt = f"Crée une note complète sur le sujet : {topic}"

    try:
        response = model.generate_content(
            f"{system_prompt}\n\n{user_prompt}",
            generation_config=genai.GenerationConfig(
                temperature=0.7,
                max_output_tokens=8192,
            )
        )
    except exceptions.ResourceExhausted:
        raise ValueError("Quota API Gemini dépassé (429). Veuillez patienter une minute avant de réessayer.")
    except Exception as e:
        available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        error_msg = f"Erreur Gemini : {str(e)}\nModèles disponibles pour ta clé : {', '.join(available_models)}"
        raise ValueError(error_msg)

    raw_text = response.text
    clean_text = _clean_json(raw_text)

    try:
        data = json.loads(clean_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Gemini a retourné un JSON invalide : {e}")

    # Validation & Défauts
    required_keys = ["title", "icon", "summary", "objectives", "prerequisites", "steps", "conclusion", "resources"]
    for key in required_keys:
        if key not in data:
            if key == "icon": data[key] = "📝"
            elif key in ["title", "summary"]: data[key] = ""
            else: data[key] = []
    
    return data
