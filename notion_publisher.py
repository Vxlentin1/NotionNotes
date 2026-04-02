"""
Publication de la note dans Notion.
Convertit le dict structuré de l'IA en blocs Notion API et crée la page.
"""
from datetime import datetime
from notion_client import Client
from config import NOTION_API_KEY, NOTION_DATABASE_ID


def _rich_text(content: str) -> list:
    """Helper : crée un objet rich_text Notion."""
    return [{"type": "text", "text": {"content": content}}]


def _heading2(text: str) -> dict:
    return {
        "object": "block",
        "type": "heading_2",
        "heading_2": {"rich_text": _rich_text(text)}
    }


def _heading3(text: str) -> dict:
    return {
        "object": "block",
        "type": "heading_3",
        "heading_3": {"rich_text": _rich_text(text)}
    }


def _paragraph(text: str) -> dict:
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": _rich_text(text)}
    }


def _bullet(text: str) -> dict:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": _rich_text(text)}
    }


def _code_block(code: str, language: str = "plain text") -> dict:
    # Notion accepte des langages spécifiques
    lang_map = {
        "powershell": "powershell",
        "bash": "bash",
        "shell": "bash",
        "sh": "bash",
        "cmd": "plain text",
        "python": "python",
        "yaml": "yaml",
        "yml": "yaml",
        "json": "json",
        "javascript": "javascript",
        "js": "javascript",
        "typescript": "typescript",
        "ts": "typescript",
        "sql": "sql",
        "xml": "xml",
        "dockerfile": "docker",
        "docker": "docker",
        "": "plain text",
    }
    notion_lang = lang_map.get(language.lower(), "plain text")

    # Notion limite les blocs de code à 2000 caractères
    chunks = [code[i:i+1990] for i in range(0, len(code), 1990)]
    blocks = []
    for chunk in chunks:
        blocks.append({
            "object": "block",
            "type": "code",
            "code": {
                "rich_text": _rich_text(chunk),
                "language": notion_lang
            }
        })
    return blocks


def _callout(text: str, emoji: str = "📌") -> dict:
    return {
        "object": "block",
        "type": "callout",
        "callout": {
            "rich_text": _rich_text(text),
            "icon": {"type": "emoji", "emoji": emoji},
            "color": "blue_background"
        }
    }


def _divider() -> dict:
    return {"object": "block", "type": "divider", "divider": {}}


def build_notion_blocks(note: dict) -> list:
    """
    Convertit le dict structuré (produit par Gemini) en liste de blocs Notion.
    Structure homogène : Résumé → Objectifs → Prérequis → Étapes → Conclusion → Ressources
    """
    blocks = []

    # ── 📌 Résumé (Callout) ──────────────────────────────────────
    if note.get("summary"):
        blocks.append(_callout(note["summary"], "📌"))
        blocks.append(_divider())

    # ── 🎯 Objectifs ─────────────────────────────────────────────
    if note.get("objectives"):
        blocks.append(_heading2("🎯 Objectifs"))
        for obj in note["objectives"]:
            blocks.append(_bullet(obj))
        blocks.append(_divider())

    # ── ✅ Prérequis ──────────────────────────────────────────────
    if note.get("prerequisites"):
        blocks.append(_heading2("✅ Prérequis"))
        for prereq in note["prerequisites"]:
            blocks.append(_bullet(prereq))
        blocks.append(_divider())

    # ── 🔧 Étapes ────────────────────────────────────────────────
    if note.get("steps"):
        blocks.append(_heading2("🔧 Étapes"))
        for step in note["steps"]:
            blocks.append(_heading3(step.get("title", "Étape")))
            if step.get("explanation"):
                blocks.append(_paragraph(step["explanation"]))
            if step.get("code") and step["code"].strip():
                code_blocks = _code_block(step["code"], step.get("code_language", ""))
                blocks.extend(code_blocks)
        blocks.append(_divider())

    # ── 💡 Conclusion ─────────────────────────────────────────────
    if note.get("conclusion"):
        blocks.append(_heading2("💡 Conclusion & Points clés"))
        for point in note["conclusion"]:
            blocks.append(_bullet(point))
        blocks.append(_divider())

    # ── 🔗 Ressources ─────────────────────────────────────────────
    if note.get("resources"):
        blocks.append(_heading2("🔗 Ressources utiles"))
        for res in note["resources"]:
            title = res.get("title", "Lien")
            url = res.get("url", "")
            if url:
                blocks.append({
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {
                        "rich_text": [{
                            "type": "text",
                            "text": {"content": title, "link": {"url": url}}
                        }]
                    }
                })
            else:
                blocks.append(_bullet(title))

    return blocks


def publish_to_notion(note: dict, label: str) -> dict:
    """
    Crée la page dans la base de données Notion.

    Args:
        note: Dict structuré avec title, summary, steps, etc.
        label: Étiquette Notion à appliquer (ex: "ActiveDirectory")

    Returns:
        dict avec 'url' et 'id' de la page créée
    """
    notion = Client(auth=NOTION_API_KEY)

    title = note.get("title", "Note sans titre")
    blocks = build_notion_blocks(note)

    # Notion limite à 100 blocs par requête → on envoie les 100 premiers
    # puis on appende le reste
    first_batch = blocks[:100]
    remaining = blocks[100:]

    # Préparer l'icône
    icon_emoji = note.get("icon", "📝")
    
    # Créer la page
    response = notion.pages.create(
        parent={"database_id": NOTION_DATABASE_ID},
        icon={"type": "emoji", "emoji": icon_emoji},
        properties={
            "Nom": {
                "title": [{"text": {"content": title}}]
            },
            "Categorie": {
                "select": {"name": label}
            },
            "Date de création": {
                "date": {"start": datetime.now().isoformat()}
            }
        },
        children=first_batch
    )

    page_id = response["id"]
    page_url = response["url"]

    # Appender les blocs restants si nécessaire
    if remaining:
        for i in range(0, len(remaining), 100):
            chunk = remaining[i:i+100]
            notion.blocks.children.append(block_id=page_id, children=chunk)

    return {"id": page_id, "url": page_url, "title": title}
