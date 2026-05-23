"""
Export des packs de contenu en Markdown et JSON.

Risques couverts :
- Contenu trompeur   → watermark et mention légale systématiques dans chaque export
- Copyright          → disclaimer sur la musique et les marques
- Confidentialité    → export local uniquement, jamais envoyé en ligne
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict

from .config import EXPORTS_DIR
from .storage import ensure_directories


def _build_markdown(
    persona: Dict,
    variation: Dict,
    script: Dict,
    prompts: Dict,
    project_id: str,
    watermark_required: bool,
) -> str:
    """Construit le contenu Markdown complet d'un export."""
    now = datetime.now().strftime("%d/%m/%Y à %H:%M")
    name = persona.get("name", "N/A")
    wm_note = (
        "**WATERMARK OBLIGATOIRE** : inclure « AI generated character » sur chaque visuel."
        if watermark_required
        else "Watermark recommandé : « AI generated character »."
    )

    def _v(d: Dict, key: str) -> str:
        return d.get(key, "—")

    return f"""# PersonaForge AI — Export Pack Content
> Généré le {now}
> Projet : `{project_id}`
> ⚠️ {wm_note}

---

## Fiche Personnage — {name}

| Champ | Valeur |
|---|---|
| **Nom** | {_v(persona, "name")} |
| **Âge fictif** | {_v(persona, "age")} ans |
| **Niche** | {_v(persona, "niche")} |
| **Personnalité** | {_v(persona, "personality")} |
| **Style vestimentaire** | {_v(persona, "style")} |

**Description physique :** {_v(persona, "physical_description")}

**Limites à respecter :** {_v(persona, "limits")}

**Personnage fictif :** {"Oui — inspiration libre, pas une copie" if persona.get("is_fictional") else "Usage avec consentement explicite"}

---

## Variation

| Élément | Valeur |
|---|---|
| **Cheveux** | {_v(variation, "hair")} |
| **Tenue** | {_v(variation, "outfit")} |
| **Maquillage** | {_v(variation, "makeup")} |
| **Décor** | {_v(variation, "setting")} |
| **Pose** | {_v(variation, "pose")} |
| **Lumière** | {_v(variation, "lighting")} |
| **Style TikTok** | {_v(variation, "tiktok_style")} |
| **Action** | {_v(variation, "action")} |

---

## Prompt Image (9:16 vertical)

```
{_v(prompts, "image_prompt")}
```

## Prompt Vidéo (5–8 s, vertical 9:16)

```
{_v(prompts, "video_prompt")}
```

## Negative Prompt

```
{_v(prompts, "negative_prompt")}
```

## Prompt de Cohérence du Personnage

```
{_v(prompts, "consistency_prompt")}
```

---

## Script TikTok / Reels

**Hook d'accroche**
> {_v(script, "hook")}

**Texte à l'écran**
> {_v(script, "screen_text")}

### Déroulé de la scène

{_v(script, "scene")}

### Caption

{_v(script, "caption")}

### Hashtags

{" ".join(script.get("hashtags", []))}

---

## Informations techniques

| Paramètre | Valeur |
|---|---|
| **Format** | Vertical 9:16 |
| **Durée estimée** | {_v(script, "estimated_duration")} |
| **Style** | {_v(script, "style")} |
| **Niche** | {_v(script, "niche")} |

---

## Mentions légales

- Contenu généré par **PersonaForge AI v1.0**
- Personnage entièrement **fictif** — aucune ressemblance intentionnelle avec une personne réelle
- L'utilisateur confirme avoir les droits sur la photo de référence utilisée
- Musique, voix et marques dans le contenu final doivent être libres de droits
- Format recommandé pour publication : **Vertical 9:16**

*AI generated character — PersonaForge AI*
"""


def export_to_markdown(
    persona: Dict,
    variation: Dict,
    script: Dict,
    prompts: Dict,
    project_id: str,
    watermark_required: bool = True,
) -> Path:
    """Exporte un pack contenu en fichier Markdown et retourne le chemin."""
    ensure_directories()
    name = persona.get("name", "persona").replace(" ", "_")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = EXPORTS_DIR / f"{project_id}_{name}_{ts}.md"

    content = _build_markdown(persona, variation, script, prompts, project_id, watermark_required)
    path.write_text(content, encoding="utf-8")
    return path


def export_to_json(
    persona: Dict,
    variation: Dict,
    script: Dict,
    prompts: Dict,
    project_id: str,
    watermark_required: bool = True,
) -> Path:
    """Exporte un pack contenu en fichier JSON et retourne le chemin."""
    ensure_directories()
    name = persona.get("name", "persona").replace(" ", "_")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = EXPORTS_DIR / f"{project_id}_{name}_{ts}.json"

    data = {
        "metadata": {
            "generated_by": "PersonaForge AI",
            "version": "1.0.0",
            "generated_at": datetime.now().isoformat(),
            "project_id": project_id,
            "watermark_required": watermark_required,
            "legal_notice": (
                "Fictional AI generated character. "
                "No real person was copied or impersonated. "
                "User confirmed ownership/consent for reference photo."
            ),
        },
        "persona": persona,
        "variation": variation,
        "prompts": prompts,
        "script": script,
    }

    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
