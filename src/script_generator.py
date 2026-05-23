"""
Générateur de scripts TikTok/Reels — hooks, texte écran, scène, caption, hashtags.

Risques couverts :
- Copyright musique/voix/marques → aucune musique ni marque citée dans les scripts
- Contenu trompeur               → rappel systématique du caractère IA dans le script
- Personnage incohérent          → nom et personnalité du persona utilisés dans la scène
"""

import random
from typing import Dict, List

# ---------------------------------------------------------------------------
# Banques de contenu par niche
# ---------------------------------------------------------------------------

_HOOKS: Dict[str, List[str]] = {
    "fitness": [
        "POV : tu commences ta vraie transformation 💪",
        "Ce que personne ne te dit sur la progression fitness...",
        "J'ai changé ça et tout a changé en 30 jours 🔥",
        "Ma routine matinale qui transforme tout ☀️",
        "Tu peux faire ça depuis chez toi — sans matériel 🏠",
        "La vérité sur la discipline vs la motivation 🧠",
        "Pourquoi 80% des gens ne progressent plus après 3 semaines...",
    ],
    "lifestyle": [
        "Mon morning routine qui a tout changé ✨",
        "Choses que j'aurais voulu savoir à 20 ans...",
        "POV : ta vie idéale commence aujourd'hui 🌟",
        "Ce détail qui fait toute la différence dans ta journée 💫",
        "Comment j'organise mes semaines pour rester sereine 🗓️",
        "Le secret des gens épanouis que personne ne te dit",
        "Arrête de faire ça si tu veux vraiment avancer 🚀",
    ],
    "luxe": [
        "Pourquoi j'ai craqué pour ça (et je ne regrette pas) 💎",
        "Mon unboxing du moment — le verdict ✨",
        "L'upgrade qui a tout changé pour moi 👑",
        "POV : on monte d'un niveau 🚀",
        "Ce que les gens qui réussissent font différemment",
        "Investissement ou dépense ? Voilà ma réponse 💡",
        "Luxury qui reste accessible — mon top du mois 💎",
    ],
    "étudiant": [
        "Comment je révise sans me stresser (méthode validée) 📚",
        "Mes tips pour rester focus pendant 3h d'affilée 🎯",
        "POV : productivité au max même en période de partiels 💻",
        "Ce qui m'a sauvé pendant les révisions",
        "Routine étudiant réaliste — ça marche vraiment",
        "La technique que mes profs ne t'enseignent pas 🧠",
        "Comment je mémorise 2× plus vite ⚡",
    ],
    "mode": [
        "Tenue du moment 🔥 — oui ou non ?",
        "J'ai stylé ce look pour moins de 40€ 👗",
        "Ce combo qui fait tout sans effort 💯",
        "POV : ton dressing passe au niveau supérieur ✨",
        "La tendance que tout le monde va porter cet été",
        "3 tenues, 1 pièce — comment multiplier les looks",
        "Minimalisme stylé : 10 pièces pour 30 looks 🎯",
    ],
    "beauté": [
        "Mon secret pour ce teint — enfin je te dis tout 🌟",
        "GRWM pour une soirée spéciale 💄",
        "Le produit qui a changé ma routine en 2 semaines",
        "Avant / après — le résultat me surprend encore",
        "5 minutes chrono pour ce look 💄⚡",
        "La routine soin que je fais chaque soir (simple) ✨",
        "Ce que j'aurais aimé connaître avant pour ma peau",
    ],
}

_SCREEN_TEXT: Dict[str, List[str]] = {
    "fitness": [
        "Semaine {n} ✅",
        "La discipline > la motivation 💪",
        "No pain no gain 🔥",
        "Objectif atteint 🎯",
        "Chaque rep compte ⚡",
        "Mindset first 🧠",
    ],
    "lifestyle": [
        "Mon secret 🤫",
        "À tester absolument ✨",
        "Game changer 🔄",
        "Level up 🚀",
        "Choisir sa vie 💫",
        "Slow living ☁️",
    ],
    "luxe": [
        "Worth it 💎",
        "Upgrade time ✨",
        "Nouvelle ère 👑",
        "Luxe smart 💡",
        "Investis en toi 💎",
        "Élévation 🚀",
    ],
    "étudiant": [
        "Tips étudiants 📚",
        "Focus mode 🧠",
        "Méthode validée ✅",
        "+100% productivité 🎯",
        "Travailler smart ⚡",
        "Deep work 🔒",
    ],
    "mode": [
        "Oui ou non ? 🤔",
        "Stylé & malin 👗",
        "Look du jour ✨",
        "Trend alert 🔔",
        "Moins c'est plus 🎯",
        "Le détail qui tue 💫",
    ],
    "beauté": [
        "Mon astuce 💄",
        "Résultat en 5 min ⚡",
        "Secret révélé 🌟",
        "Before / After ✨",
        "Peau de pêche 🍑",
        "Glow up 🌸",
    ],
}

_CAPTIONS: Dict[str, str] = {
    "fitness": (
        "Chaque jour est une nouvelle chance de devenir la meilleure version de toi-même 💪✨\n"
        "La clé ? La constance, pas la perfection.\n{hashtags}"
    ),
    "lifestyle": (
        "La vie que tu veux commence par les choix que tu fais aujourd'hui 🌟\n"
        "Prends soin de toi, pour toi.\n{hashtags}"
    ),
    "luxe": (
        "Parce que tu mérites le meilleur — et tu peux y accéder avec intelligence 💎\n"
        "Élever son niveau de vie, c'est d'abord un mindset.\n{hashtags}"
    ),
    "étudiant": (
        "Travailler smarter, pas harder 📚✨\n"
        "Partager ce qui m'aide — parce que le succès ça se construit ensemble.\n{hashtags}"
    ),
    "mode": (
        "Le style, c'est une façon de dire qui tu es sans parler 👗✨\n"
        "Et ça ne coûte pas forcément cher.\n{hashtags}"
    ),
    "beauté": (
        "La beauté commence quand tu décides d'être toi-même 💄🌸\n"
        "Simple, efficace, authentique.\n{hashtags}"
    ),
}

_HASHTAGS: Dict[str, List[str]] = {
    "fitness": [
        "#fitness", "#workout", "#fitnessmotivation", "#transformation",
        "#sport", "#healthy", "#gym", "#fitlife", "#musculation",
        "#cardio", "#progressnotperfection", "#fitmindset",
    ],
    "lifestyle": [
        "#lifestyle", "#dayinmylife", "#morningroutine", "#aesthetic",
        "#vibes", "#contentcreator", "#tiktok", "#trending",
        "#inspiration", "#goals", "#slowliving", "#mindfulness",
    ],
    "luxe": [
        "#luxury", "#luxurylifestyle", "#fashion", "#style",
        "#elegant", "#premium", "#highend", "#glamour",
        "#chic", "#sophisticated", "#luxelife", "#upgrade",
    ],
    "étudiant": [
        "#etudiant", "#student", "#study", "#studytips",
        "#productivity", "#studymotivation", "#université",
        "#revision", "#focus", "#studyaesthetic", "#deepwork",
    ],
    "mode": [
        "#fashion", "#style", "#ootd", "#outfit",
        "#fashionista", "#lookdujour", "#tenue", "#mode",
        "#stylish", "#trends", "#streetstyle", "#capsulewardrobe",
    ],
    "beauté": [
        "#beauty", "#makeup", "#grwm", "#skincare",
        "#beaute", "#maquillage", "#skincareroutine", "#glam",
        "#makeuptutorial", "#beautytech", "#glowup", "#selfcare",
    ],
}

_SCENE_TEMPLATES: List[str] = [
    (
        "**[0s–1s]** Plan large : {name} apparaît dans {setting}.\n"
        "**[1s–3s]** Zoom progressif vers le visage — expression {mood}.\n"
        "**[3s–5s]** {pose} — {action}.\n"
        "**[5s–7s]** Plan serré : regard direct caméra, texte à l'écran visible.\n"
        "**[7s–8s]** Cut vif avec transition dynamique."
    ),
    (
        "**[0s–1s]** Démarrage cut : {name} déjà en action dans {setting}.\n"
        "**[1s–3s]** {action} — caméra légèrement inclinée pour l'énergie.\n"
        "**[3s–5s]** Ralenti 0.5× sur le moment clé, {lighting}.\n"
        "**[5s–7s]** Retour vitesse normale — {pose}, sourire direct caméra.\n"
        "**[7s–8s]** Fondu rapide sur fond de couleur."
    ),
    (
        "**[0s–2s]** Travelling latéral : découverte de {name} dans {setting}, {lighting}.\n"
        "**[2s–4s]** Plan poitrine — {action}.\n"
        "**[4s–6s]** Texte animé apparaît à l'écran, {name} réagit avec {mood}.\n"
        "**[6s–8s]** Zoom arrière progressif — fin sur le décor complet."
    ),
]


# ---------------------------------------------------------------------------
# Génération principale
# ---------------------------------------------------------------------------

def generate_script(persona: Dict, variation: Dict, topic: str = "") -> Dict:
    """Génère un script TikTok/Reels complet."""
    niche = persona.get("niche", "lifestyle")
    name = persona.get("name", "le personnage fictif")
    personality = persona.get("personality", "dynamique et inspirant")

    hooks = _HOOKS.get(niche, _HOOKS["lifestyle"])
    hook = random.choice(hooks)

    texts = _SCREEN_TEXT.get(niche, _SCREEN_TEXT["lifestyle"])
    screen_text = random.choice(texts).replace("{n}", str(random.randint(1, 30)))

    hashtags_pool = _HASHTAGS.get(niche, _HASHTAGS["lifestyle"])
    selected = random.sample(hashtags_pool, min(8, len(hashtags_pool)))
    hashtags_str = " ".join(selected)

    caption_tpl = _CAPTIONS.get(niche, _CAPTIONS["lifestyle"])
    caption = caption_tpl.format(hashtags=hashtags_str)

    setting = variation.get("setting", "cadre moderne")
    pose = variation.get("pose", "face caméra, confiant(e)")
    lighting = variation.get("lighting", "lumière naturelle douce")
    action = variation.get("action", "regarde la caméra avec le sourire")
    tiktok_style = variation.get("tiktok_style", "lifestyle")

    scene_tpl = random.choice(_SCENE_TEMPLATES)
    scene = scene_tpl.format(
        name=name,
        setting=setting,
        mood=personality,
        pose=pose,
        action=action,
        lighting=lighting,
    )
    scene_full = (
        f"**Durée** : 5–8 secondes | **Format** : Vertical 9:16 | **Style** : {tiktok_style}\n\n"
        f"{scene}\n\n"
        f"> Personnage fictif généré par IA — ajouter watermark « AI generated character »"
    )

    if topic:
        scene_full += f"\n\n**Thème demandé** : {topic}"

    return {
        "hook": hook,
        "screen_text": screen_text,
        "scene": scene_full,
        "caption": caption,
        "hashtags": selected,
        "estimated_duration": "5–8 secondes",
        "format": "Vertical 9:16",
        "niche": niche,
        "style": tiktok_style,
    }


def generate_content_pack(persona: Dict, variation: Dict, topic: str = "") -> Dict:
    """Génère un pack contenu complet (script + métadonnées)."""
    script = generate_script(persona, variation, topic)
    return {
        "persona_name": persona.get("name", ""),
        "niche": persona.get("niche", ""),
        "script": script,
        "watermark_note": "Ajouter « AI generated character » en watermark",
        "format_note": "Format vertical 9:16 recommandé",
        "legal_note": "Contenu créé avec PersonaForge AI — personnage entièrement fictif",
    }
