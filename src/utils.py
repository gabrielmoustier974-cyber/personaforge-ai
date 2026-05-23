"""
Utilitaires généraux — image, texte, formatage, personas d'exemple.
"""

import io
from datetime import datetime
from typing import Dict, List, Optional

from PIL import Image


def resize_image_for_display(image_bytes: bytes, max_width: int = 320) -> bytes:
    """Redimensionne une image pour l'affichage dans l'interface."""
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        if img.width <= max_width:
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=85)
            return buf.getvalue()
        ratio = max_width / img.width
        new_size = (max_width, int(img.height * ratio))
        img = img.resize(new_size, Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return buf.getvalue()
    except Exception:
        return image_bytes


def format_file_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


def format_datetime(iso_string: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_string)
        return dt.strftime("%d/%m/%Y à %H:%M")
    except Exception:
        return iso_string


def get_aspect_ratio_warning(width: int, height: int) -> Optional[str]:
    """Avertit si l'image est éloignée du format 9:16."""
    if height == 0:
        return None
    ratio = width / height
    if abs(ratio - 9 / 16) > 0.25:
        orientation = "paysage" if ratio > 1 else "portrait non-standard"
        return (
            f"Image {width}×{height}px ({orientation}). "
            "Le format recommandé pour TikTok/Reels est vertical 9:16."
        )
    return None


def truncate_text(text: str, max_length: int = 120) -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length].rstrip() + "…"


def build_example_personas() -> List[Dict]:
    """
    Retourne deux personas d'exemple prêts à l'emploi.
    Axelle — fitness/lifestyle premium  |  Lola — mode/lifestyle
    """
    now = datetime.now().isoformat()
    return [
        {
            "id": "example_axelle",
            "name": "Axelle",
            "age": 26,
            "niche": "fitness",
            "personality": (
                "Déterminée, inspirante et disciplinée, avec une touche de douceur bienveillante. "
                "Elle partage ses vraies galères autant que ses victoires."
            ),
            "style": (
                "Athleisure premium — tons neutres, earth tones, pièces techniques haut de gamme. "
                "Toujours soignée même en tenue de sport."
            ),
            "physical_description": (
                "Femme fictive, cheveux bruns longs et brillants, "
                "teint lumineux et uniforme, carrure athlétique et tonique, "
                "regard intense et expressif, sourire chaleureux."
            ),
            "limits": (
                "Personnage entièrement fictif. Aucune copie de personne réelle. "
                "Contenu fitness/lifestyle positif et inclusif uniquement. "
                "Pas de body-shaming, pas de produits miracles."
            ),
            "is_fictional": True,
            "watermark_required": True,
            "created_at": now,
            "project_id": "example_axelle",
        },
        {
            "id": "example_lola",
            "name": "Lola",
            "age": 23,
            "niche": "mode",
            "personality": (
                "Solaire, confiante et fun, accessible et sans prise de tête. "
                "Passionnée de mode abordable et de bons plans stylés."
            ),
            "style": (
                "Casual chic — couleurs pastel et blanc cassé, fit girl aesthetic, "
                "street style tendance. Elle prouve qu'on peut être stylée sans se ruiner."
            ),
            "physical_description": (
                "Femme fictive, cheveux blonds mi-longs légèrement ondulés, "
                "sourire lumineux très expressif, silhouette sportive et tonique, "
                "énergie positive et rayonnante, peau légèrement hâlée."
            ),
            "limits": (
                "Personnage entièrement fictif. Aucune copie de personne réelle. "
                "Style lifestyle/mode bienveillant. "
                "Pas de contenu body-shaming, pas de fast fashion controversée."
            ),
            "is_fictional": True,
            "watermark_required": True,
            "created_at": now,
            "project_id": "example_lola",
        },
    ]
