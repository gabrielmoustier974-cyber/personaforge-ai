"""
Gestion du stockage local — JSON, images, projets, personas.

Risques couverts :
- JSON corrompu         → backup automatique + retour valeur par défaut
- Fichiers manquants    → création à la volée via ensure_directories()
- Mauvais format image  → validate_image() avec PIL
- Image trop lourde     → vérification taille en MB
- Suppression données   → delete_project() et delete_all_data()
- Confidentialité       → stockage local uniquement, jamais en ligne
"""

import io
import json
import shutil
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from .config import (
    ALLOWED_FORMATS,
    BILLING_FILE,
    DATA_DIR,
    EXPORTS_DIR,
    MAX_IMAGE_SIZE_MB,
    PERSONAS_FILE,
    PROJECTS_FILE,
    UPLOADS_DIR,
)


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------

def ensure_directories() -> None:
    """Crée tous les répertoires nécessaires s'ils n'existent pas."""
    for d in (DATA_DIR, UPLOADS_DIR, EXPORTS_DIR):
        d.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# JSON générique
# ---------------------------------------------------------------------------

def load_json(file_path: Path, default: Any = None) -> Any:
    """
    Charge un fichier JSON avec gestion d'erreurs.
    En cas de corruption, sauvegarde un backup et retourne `default`.
    """
    if default is None:
        default = {}
    if not file_path.exists():
        return default
    try:
        content = file_path.read_text(encoding="utf-8").strip()
        if not content:
            return default
        return json.loads(content)
    except (json.JSONDecodeError, OSError):
        # Backup du fichier corrompu pour éviter la perte totale
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = file_path.with_suffix(f".backup_{ts}.json")
        try:
            shutil.copy2(file_path, backup)
        except OSError:
            pass
        return default


def save_json(file_path: Path, data: Any) -> bool:
    """
    Sauvegarde atomique via fichier temporaire pour éviter la corruption.
    """
    tmp = file_path.with_suffix(".tmp")
    try:
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(file_path)
        return True
    except OSError:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        return False


# ---------------------------------------------------------------------------
# Personas
# ---------------------------------------------------------------------------

def load_personas() -> List[Dict]:
    return load_json(PERSONAS_FILE, [])


def save_personas(personas: List[Dict]) -> bool:
    return save_json(PERSONAS_FILE, personas)


def add_persona(persona: Dict) -> bool:
    personas = load_personas()
    personas.append(persona)
    return save_personas(personas)


def delete_persona(persona_id: str) -> bool:
    personas = load_personas()
    personas = [p for p in personas if p.get("id") != persona_id]
    return save_personas(personas)


def get_persona_by_id(persona_id: str) -> Optional[Dict]:
    for p in load_personas():
        if p.get("id") == persona_id:
            return p
    return None


# ---------------------------------------------------------------------------
# Projets
# ---------------------------------------------------------------------------

def load_projects() -> List[Dict]:
    return load_json(PROJECTS_FILE, [])


def save_projects(projects: List[Dict]) -> bool:
    return save_json(PROJECTS_FILE, projects)


def add_project(project: Dict) -> bool:
    projects = load_projects()
    projects.append(project)
    return save_projects(projects)


# ---------------------------------------------------------------------------
# Validation et sauvegarde d'images
# ---------------------------------------------------------------------------

def validate_image(image_bytes: bytes, filename: str) -> Tuple[bool, str]:
    """
    Valide le format, la taille et l'intégrité d'une image.
    Retourne (valide, message).
    """
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_FORMATS:
        return False, (
            f"Format « {ext} » non supporté. "
            f"Utilisez : {', '.join(f.upper() for f in ALLOWED_FORMATS)}"
        )

    size_mb = len(image_bytes) / (1024 * 1024)
    if size_mb > MAX_IMAGE_SIZE_MB:
        return False, (
            f"Image trop lourde ({size_mb:.1f} MB). "
            f"Maximum autorisé : {MAX_IMAGE_SIZE_MB} MB"
        )

    try:
        img = Image.open(io.BytesIO(image_bytes))
        img.verify()
        return True, "Image valide."
    except Exception:
        return False, "Fichier image invalide ou corrompu."


def save_uploaded_image(image_bytes: bytes, filename: str, project_id: str) -> Optional[Path]:
    """Sauvegarde une image uploadée dans le répertoire uploads."""
    ensure_directories()
    ext = filename.rsplit(".", 1)[-1].lower()
    target = UPLOADS_DIR / f"{project_id}.{ext}"
    try:
        target.write_bytes(image_bytes)
        return target
    except OSError:
        return None


def get_image_info(image_bytes: bytes) -> Dict:
    """Retourne les métadonnées basiques d'une image."""
    try:
        img = Image.open(io.BytesIO(image_bytes))
        return {
            "width": img.width,
            "height": img.height,
            "format": img.format or "?",
            "mode": img.mode,
        }
    except Exception:
        return {}


def load_project_image(project_id: str) -> Optional[bytes]:
    """Charge les bytes de l'image d'un projet si elle existe."""
    for ext in ALLOWED_FORMATS:
        path = UPLOADS_DIR / f"{project_id}.{ext}"
        if path.exists():
            return path.read_bytes()
    return None


# ---------------------------------------------------------------------------
# Suppression
# ---------------------------------------------------------------------------

def delete_project(project_id: str) -> bool:
    """Supprime un projet, son image et ses exports."""
    try:
        for f in UPLOADS_DIR.glob(f"{project_id}.*"):
            f.unlink(missing_ok=True)
        for f in EXPORTS_DIR.glob(f"{project_id}*"):
            f.unlink(missing_ok=True)
        projects = load_projects()
        projects = [p for p in projects if p.get("id") != project_id]
        save_projects(projects)
        return True
    except Exception:
        return False


def delete_all_data() -> bool:
    """Supprime toutes les données, uploads et exports (droit à l'oubli)."""
    try:
        for d in (UPLOADS_DIR, EXPORTS_DIR):
            if d.exists():
                shutil.rmtree(d)
        for f in (PERSONAS_FILE, PROJECTS_FILE, BILLING_FILE):
            f.unlink(missing_ok=True)
        ensure_directories()
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Utilitaires
# ---------------------------------------------------------------------------

def generate_id() -> str:
    return str(uuid.uuid4())[:8]
