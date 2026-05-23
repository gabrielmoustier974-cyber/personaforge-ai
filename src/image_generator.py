"""
Génération d'images via Pollinations.ai — 100% gratuit, aucune clé API requise.

Comment ça marche :
  GET https://image.pollinations.ai/prompt/{prompt}?width=576&height=1024&model=flux
  → retourne directement les bytes de l'image PNG

Modèles disponibles : flux (recommandé), flux-realism, turbo
Format 9:16 par défaut : 576×1024 px
"""

import random
from typing import Optional, Tuple
from urllib.parse import quote

import requests

POLLINATIONS_BASE = "https://image.pollinations.ai/prompt"

MODELS = {
    "flux": "Flux (qualité, recommandé)",
    "flux-realism": "Flux Realism (photoréaliste)",
    "turbo": "Turbo (rapide, moins détaillé)",
}

# Format 9:16 pour TikTok/Reels
DEFAULT_WIDTH = 576
DEFAULT_HEIGHT = 1024


def generate_image(
    prompt: str,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    seed: Optional[int] = None,
    model: str = "flux",
) -> Tuple[Optional[bytes], str, int]:
    """
    Génère une image via Pollinations.ai.
    Retourne (image_bytes, url_utilisée, seed) ou (None, message_erreur, seed).
    """
    if seed is None:
        seed = random.randint(1, 999999)

    # Limite le prompt à 1800 chars pour éviter les URLs trop longues
    clean_prompt = prompt[:1800].replace("\n", " ")
    encoded = quote(clean_prompt)

    url = (
        f"{POLLINATIONS_BASE}/{encoded}"
        f"?width={width}&height={height}"
        f"&model={model}&seed={seed}"
        f"&nologo=true&enhance=false"
    )

    try:
        resp = requests.get(url, timeout=90, stream=True)
        resp.raise_for_status()

        content_type = resp.headers.get("content-type", "")
        if not content_type.startswith("image"):
            return None, f"Réponse inattendue ({content_type}). Réessayez.", seed

        return resp.content, url, seed

    except requests.Timeout:
        return None, "Timeout — Pollinations.ai prend trop de temps. Réessayez dans quelques secondes.", seed
    except requests.HTTPError as e:
        return None, f"Erreur HTTP {e.response.status_code}. Réessayez.", seed
    except requests.RequestException as e:
        return None, f"Erreur réseau : {str(e)}", seed


def generate_image_variations(
    prompt: str,
    count: int = 4,
    model: str = "flux",
) -> list:
    """
    Génère plusieurs variations d'une même image avec des seeds différentes.
    Retourne une liste de (image_bytes, seed).
    """
    results = []
    for _ in range(count):
        seed = random.randint(1, 999999)
        img, _, used_seed = generate_image(prompt, seed=seed, model=model)
        if img:
            results.append((img, used_seed))
    return results


def check_pollinations_status() -> bool:
    """Vérifie rapidement si Pollinations.ai est accessible."""
    try:
        resp = requests.get("https://image.pollinations.ai/", timeout=10)
        return resp.status_code < 500
    except Exception:
        return False
