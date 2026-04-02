"""
Serveur FastAPI — Point d'entrée de l'application.
Lance avec : uvicorn main:app --reload --port 8000
"""
from fastapi import FastAPI, Request, File, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import traceback
import io

# Bibliothèques d'extraction
import pypdf
import docx

from config import LABELS, NOTION_API_KEY, NOTION_DATABASE_ID, GEMINI_API_KEY
from ai_generator import generate_note_content
from notion_publisher import publish_to_notion

app = FastAPI(title="Notion AI Note Generator")

# Fichiers statiques & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


async def extract_text_from_file(file: UploadFile) -> str:
    """Extrait le texte brut selon le format du fichier."""
    content = await file.read()
    filename = file.filename.lower()
    text = ""

    try:
        if filename.endswith(".pdf"):
            pdf_reader = pypdf.PdfReader(io.BytesIO(content))
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        
        elif filename.endswith(".docx"):
            doc = docx.Document(io.BytesIO(content))
            for para in doc.paragraphs:
                text += para.text + "\n"
        
        elif filename.endswith(".txt"):
            text = content.decode("utf-8", errors="ignore")
        
        return text.strip()
    except Exception as e:
        print(f"[ERROR] Extraction failed: {e}")
        return ""


class RefineRequest(BaseModel):
    draft: dict
    instruction: str
    label: str

class PublishRequest(BaseModel):
    draft: dict
    label: str


@app.get("/")
async def index(request: Request):
    """Sert la page principale."""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "labels": LABELS,
    })


@app.get("/health")
async def health():
    """Vérifie la configuration."""
    issues = []
    if not NOTION_API_KEY or NOTION_API_KEY.startswith("secret_XXX"):
        issues.append("NOTION_API_KEY manquante dans .env")
    if not NOTION_DATABASE_ID or "XXX" in NOTION_DATABASE_ID:
        issues.append("NOTION_DATABASE_ID manquante dans .env")
    if not GEMINI_API_KEY or "XXX" in GEMINI_API_KEY:
        issues.append("GEMINI_API_KEY manquante dans .env")

    if issues:
        return JSONResponse({"status": "error", "issues": issues}, status_code=400)
    return {"status": "ok", "message": "Toutes les clés API sont configurées ✅"}


@app.post("/generate")
async def generate(
    topic: str = Form(...),
    label: str = Form(...),
    attachment: UploadFile = File(None)
):
    """Étape 1 : Génère un premier draft (avec support fichier)."""
    try:
        context_text = ""
        if attachment and attachment.filename:
            context_text = await extract_text_from_file(attachment)
            print(f"[INFO] File context extracted: {len(context_text)} chars")

        draft = generate_note_content(topic, label, context_text=context_text)
        return {"success": True, "draft": draft}
    except ValueError as e:
        if "Quota" in str(e):
            return JSONResponse({"error": str(e)}, status_code=429)
        return JSONResponse({"error": str(e)}, status_code=400)
    except Exception as e:
        print(traceback.format_exc())
        return JSONResponse({"error": f"Erreur IA : {str(e)}"}, status_code=500)


@app.post("/refine")
async def refine(req: RefineRequest):
    """Étape Optionnelle : Affine le draft selon une instruction."""
    try:
        new_draft = generate_note_content(
            topic="", 
            label=req.label, 
            previous_data=req.draft, 
            instruction=req.instruction
        )
        return {"success": True, "draft": new_draft}
    except ValueError as e:
        if "Quota" in str(e):
            return JSONResponse({"error": str(e)}, status_code=429)
        return JSONResponse({"error": str(e)}, status_code=400)
    except Exception as e:
        print(traceback.format_exc())
        return JSONResponse({"error": f"Erreur d'affinement : {str(e)}"}, status_code=500)


@app.post("/publish")
async def publish(req: PublishRequest):
    """Étape 2 : Publie le draft final dans Notion."""
    try:
        result = publish_to_notion(req.draft, req.label)
        return {
            "success": True,
            "title": result["title"],
            "url": result["url"],
            "page_id": result["id"],
        }
    except Exception as e:
        print(traceback.format_exc())
        return JSONResponse({"error": f"Erreur Notion : {str(e)}"}, status_code=500)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
