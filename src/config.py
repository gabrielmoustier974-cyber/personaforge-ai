from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
EXPORTS_DIR = BASE_DIR / "exports"

PERSONAS_FILE = DATA_DIR / "personas.json"
PROJECTS_FILE = DATA_DIR / "projects.json"
BILLING_FILE = DATA_DIR / "billing.json"

MAX_IMAGE_SIZE_MB = 10
ALLOWED_FORMATS = ["jpg", "jpeg", "png", "webp"]

PLANS = {
    "free": {
        "name": "FREE",
        "price": "0€",
        "emoji": "🆓",
        "credits_per_month": 10,
        "max_personas": 3,
        "watermark_required": True,
        "features": [
            "10 crédits/mois",
            "3 personas maximum",
            "Watermark obligatoire",
            "Export standard",
            "Historique limité",
        ],
    },
    "starter": {
        "name": "STARTER",
        "price": "7,99€/mois",
        "emoji": "⭐",
        "credits_per_month": 150,
        "max_personas": None,
        "watermark_required": False,
        "features": [
            "150 crédits/mois",
            "Personas illimités",
            "Watermark optionnel",
            "Exports premium",
            "Historique complet",
        ],
    },
    "pro": {
        "name": "PRO",
        "price": "19,99€/mois",
        "emoji": "🚀",
        "credits_per_month": 600,
        "max_personas": None,
        "watermark_required": False,
        "features": [
            "600 crédits/mois",
            "Génération rapide",
            "Prompts avancés",
            "Historique complet",
            "Organisation de projets",
        ],
    },
    "studio": {
        "name": "STUDIO",
        "price": "49€/mois",
        "emoji": "🏢",
        "credits_per_month": 2500,
        "max_personas": None,
        "watermark_required": False,
        "features": [
            "2500 crédits/mois",
            "Génération massive",
            "Multi-projets",
            "Analytics futurs",
            "Outils avancés",
        ],
    },
}

CREDIT_COSTS = {
    "image_prompt": 1,
    "tiktok_script": 1,
    "export_pack": 2,
    "ai_image_generation": 5,
    "ai_video_generation": 20,
}

CREDIT_LABELS = {
    "image_prompt": "Prompt image",
    "tiktok_script": "Script TikTok",
    "export_pack": "Export pack",
    "ai_image_generation": "Génération image IA",
    "ai_video_generation": "Génération vidéo IA",
}

NICHES = ["fitness", "lifestyle", "luxe", "étudiant", "mode", "beauté"]

LEGAL_DISCLAIMER = """
**PersonaForge AI — Usage éthique et légal uniquement**

Cette application crée des **personnages fictifs** ou des avatars avec **consentement explicite**.
Elle ne doit PAS être utilisée pour : deepfake non consenti · usurpation d'identité · copie de célébrité ou influenceur.

En utilisant cet outil, vous acceptez d'en faire un usage responsable et conforme à la loi.
"""

APP_VERSION = "1.0.0"
