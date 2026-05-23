"""
Générateur de prompts image, vidéo, négatif et cohérence de personnage.

Risques couverts :
- Prompt trop vague            → templates structurés avec tous les champs obligatoires
- Personnage incohérent        → prompt de cohérence dédié
- Variation trop éloignée      → ancrage sur la description physique du persona
- Contenu trompeur             → mention systématique "AI generated character"
- Identité réelle copiée       → mention "fictional" + "not based on any real person"
"""

from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Angles de tête — metadata utile pour renforcer la cohérence
# ---------------------------------------------------------------------------

FACE_ANGLE_META: Dict[str, Dict] = {
    "Face caméra (0°)": {
        "prompt_token": "straight-on front-facing portrait, both eyes fully visible, symmetrical face",
        "consistency_boost": "both eyes clearly visible, full face symmetry, front-facing",
        "negative_add": "side profile, averted gaze, turned head",
        "difficulty": "facile",
    },
    "3/4 droite (45°)": {
        "prompt_token": "three-quarter view turned slightly right, near eye fully visible, far eye partially visible",
        "consistency_boost": "same nose bridge from 3/4 angle, same cheekbone structure, matching jawline curve",
        "negative_add": "full side profile, completely front-facing",
        "difficulty": "moyen",
    },
    "3/4 gauche (45°)": {
        "prompt_token": "three-quarter view turned slightly left, near eye fully visible, far eye partially visible",
        "consistency_boost": "same nose bridge from 3/4 angle, same cheekbone structure, matching jawline curve",
        "negative_add": "full side profile, completely front-facing",
        "difficulty": "moyen",
    },
    "Profil droit (90°)": {
        "prompt_token": "strict right-side profile, single eye visible, ear visible, clean jawline silhouette",
        "consistency_boost": "consistent nose bridge profile, same ear shape, same jawline silhouette from side",
        "negative_add": "both eyes visible, front-facing, three-quarter view",
        "difficulty": "difficile",
    },
    "Profil gauche (90°)": {
        "prompt_token": "strict left-side profile, single eye visible, ear visible, clean jawline silhouette",
        "consistency_boost": "consistent nose bridge profile, same ear shape, same jawline silhouette from side",
        "negative_add": "both eyes visible, front-facing, three-quarter view",
        "difficulty": "difficile",
    },
    "Légèrement baissé": {
        "prompt_token": "head slightly tilted down, looking up at camera with eyes, chin tucked",
        "consistency_boost": "same brow ridge, same forehead, consistent eyelid shape from below angle",
        "negative_add": "fully upward gaze, straight-on neutral",
        "difficulty": "moyen",
    },
    "Légèrement relevé": {
        "prompt_token": "head slightly tilted back, looking slightly downward at camera, elongated neck",
        "consistency_boost": "same nose tip shape from below, consistent under-chin line",
        "negative_add": "chin down, fully front-facing flat",
        "difficulty": "moyen",
    },
}


def get_face_angle_options() -> List[str]:
    return list(FACE_ANGLE_META.keys())


def get_angle_difficulty_tip(angle: str) -> Optional[str]:
    """Retourne un conseil affiché dans l'UI selon la difficulté de l'angle."""
    meta = FACE_ANGLE_META.get(angle, {})
    d = meta.get("difficulty", "facile")
    tips = {
        "facile": None,
        "moyen": (
            "Angle 3/4 : la cohérence du visage est bonne avec les bons modèles. "
            "Utilise le prompt de cohérence dans ComfyUI avec IP-Adapter pour de meilleurs résultats."
        ),
        "difficile": (
            "Profil 90° : c'est l'angle le plus difficile à tenir en cohérence. "
            "Pour de bons résultats : utilise **ControlNet OpenPose** ou **IP-Adapter Face ID** "
            "avec la photo de référence comme image de contrôle."
        ),
    }
    return tips.get(d)


def extract_face_anchors(physical_description: str) -> str:
    """
    Extrait des tokens d'ancrage facial depuis la description physique du persona.
    Ces tokens sont réinjectés dans tous les prompts pour ancrer l'identité visuelle
    même quand la tête est tournée.
    """
    desc = physical_description.lower()
    anchors = []

    # Yeux
    for color in ("marron", "brun", "noisette", "vert", "bleu", "gris", "noir", "ambre",
                  "brown", "green", "blue", "grey", "gray", "black", "hazel", "amber"):
        if color in desc:
            anchors.append(f"{color} eyes")
            break

    for shape in ("amande", "en amande", "almond", "grand", "large", "petit", "small",
                  "en amande", "bridé", "hooded", "doe", "cat-eye"):
        if shape in desc:
            anchors.append(f"{shape}-shaped eyes")
            break

    # Peau
    for tone in ("claire", "lumineuse", "mate", "dorée", "hâlée", "ébène", "porcelaine",
                 "fair", "light", "medium", "olive", "tan", "dark", "ebony", "porcelain"):
        if tone in desc:
            anchors.append(f"{tone} skin tone")
            break

    # Mâchoire / visage
    for shape in ("ovale", "carré", "rond", "coeur", "diamond", "oval", "square",
                  "round", "heart-shaped", "defined jawline", "mâchoire"):
        if shape in desc:
            anchors.append(f"{shape} face shape")
            break

    # Pommettes
    for kw in ("pommettes", "cheekbone", "cheekbones", "high cheek"):
        if kw in desc:
            anchors.append("high defined cheekbones")
            break

    # Lèvres
    for kw in ("lèvres pulpeuses", "full lips", "lèvres fines", "thin lips", "lèvres"):
        if kw in desc:
            anchors.append("defined lip shape")
            break

    # Sourcils
    for kw in ("sourcils", "eyebrow", "eyebrows", "arched", "straight brow"):
        if kw in desc:
            anchors.append("distinctive brow shape")
            break

    if not anchors:
        return "consistent facial features, same face from all angles"

    return ", ".join(anchors)


# ---------------------------------------------------------------------------
# Options de variation disponibles
# ---------------------------------------------------------------------------

def get_variation_options() -> Dict[str, List[str]]:
    return {
        "hair": [
            "long flowing brunette hair",
            "short blonde pixie cut",
            "curly natural red hair",
            "sleek straight black hair",
            "beachy ombre waves",
            "high sleek ponytail",
            "messy elegant bun",
            "loose braided hair",
            "shoulder-length auburn hair",
            "platinum blonde lob",
        ],
        "outfit": [
            "fitted gym leggings and matching sports bra",
            "elegant off-shoulder black dress",
            "casual high-waist jeans and white crop top",
            "luxury streetwear — designer hoodie and tailored joggers",
            "chic business casual blazer and tailored trousers",
            "boho flowy summer maxi dress",
            "trendy pastel co-ord two-piece set",
            "athleisure set — seamless leggings and zip-up",
            "floor-length satin evening gown",
            "oversized hoodie, biker shorts and chunky sneakers",
        ],
        "makeup": [
            "no-makeup fresh skin look",
            "soft glam — warm tones, dewy skin",
            "bold classic red lip and clean skin",
            "dramatic smoky eye, nude lip",
            "glazed donut dewy skin, no liner",
            "bronze summer glow and copper eye",
            "editorial avant-garde graphic liner",
            "monochromatic blush — cheeks, lips, eyes",
            "glass skin with barely-there makeup",
            "dark gothic — deep plum lip, dark liner",
        ],
        "setting": [
            "minimalist modern apartment — white walls, natural light",
            "rooftop terrace with city skyline at sunset",
            "luxury boutique hotel room",
            "outdoor Parisian café terrace",
            "upscale gym with mirrors and equipment",
            "lush forest nature trail, dappled light",
            "golden sand beach at golden hour",
            "cozy home library — warm wood shelves, candles",
            "urban street with colorful mural wall",
            "clean white studio seamless background",
        ],
        "pose": [
            "looking directly and confidently at the camera",
            "genuine candid laugh, head tilted slightly",
            "elegant side profile with chin lifted",
            "both hands running through hair, dynamic",
            "walking casually towards the camera",
            "sitting relaxed cross-legged on a surface",
            "mid-jump with arms wide open, energetic",
            "standing in a graceful yoga stretch",
            "arms confidently crossed, strong stance",
            "pointing playfully at the camera with a wink",
        ],
        "lighting": [
            "golden hour — warm amber sunlight from the side",
            "professional studio ring light — soft and even",
            "blue hour — cool evening twilight",
            "soft natural window light — diffused and flattering",
            "dramatic Rembrandt-style side lighting",
            "urban neon lights at night — colourful and moody",
            "overcast sky — soft shadowless diffused light",
            "warm intimate candlelight",
            "bright high-key studio lighting",
            "moody low-key chiaroscuro lighting",
        ],
        "tiktok_style": [
            "clean minimal aesthetic lifestyle",
            "GRWM — Get Ready With Me close-up",
            "fitness motivation — dynamic energy",
            "luxury travel vlog cinematic",
            "fashion lookbook editorial",
            "beauty tutorial — professional close-up",
            "day in my life — candid vérité style",
            "transformation reveal — before/after",
            "behind the scenes — relaxed and authentic",
            "trending aesthetic — Pinterest-core",
        ],
        "action": [
            "smiling warmly and looking into the lens",
            "adjusting outfit, glancing at camera",
            "taking a slow sip of coffee, relaxed",
            "laughing at something off-screen",
            "applying lip gloss in a handheld mirror",
            "stretching arms up after working out",
            "flipping hair over one shoulder",
            "typing on a laptop, then looking up",
            "walking and suddenly turning to camera",
            "hands on hips, slight shoulder pop",
        ],
    }


# ---------------------------------------------------------------------------
# Générateurs de prompts
# ---------------------------------------------------------------------------

def generate_image_prompt(persona: Dict, variation: Dict) -> str:
    """
    Prompt image complet pour générateur IA (Stable Diffusion, DALL·E, Midjourney, etc.)
    Format 9:16 vertical, personnage fictif, cohérence d'identité renforcée par angle.
    """
    desc = persona.get("physical_description", "young woman, fit and stylish")
    niche = persona.get("niche", "lifestyle")
    style = persona.get("style", "modern and trendy")

    hair = variation.get("hair", "natural hair")
    outfit = variation.get("outfit", "casual chic outfit")
    makeup = variation.get("makeup", "natural makeup")
    setting = variation.get("setting", "modern apartment")
    pose = variation.get("pose", "confident pose facing camera")
    lighting = variation.get("lighting", "soft natural daylight")
    tiktok_style = variation.get("tiktok_style", "lifestyle aesthetic")

    # Angle de tête — ancrage visuel renforcé
    face_angle_key = variation.get("face_angle", "Face caméra (0°)")
    angle_meta = FACE_ANGLE_META.get(face_angle_key, FACE_ANGLE_META["Face caméra (0°)"])
    angle_token = angle_meta["prompt_token"]
    angle_consistency = angle_meta["consistency_boost"]

    # Extraction des marqueurs faciaux spécifiques depuis la description
    face_anchors = extract_face_anchors(desc)

    prompt = (
        f"Fictional AI generated character, {desc}, "
        f"{hair}, {makeup}, wearing {outfit}, "
        f"{angle_token}, {pose}, in {setting}, {lighting}, "
        f"{tiktok_style}, {niche} content creator aesthetic, {style} style, "
        f"vertical 9:16 portrait format, photorealistic, ultra high quality, "
        # Ancrage d'identité faciale — renforcé par angle et marqueurs extraits
        f"sharp facial details, {face_anchors}, "
        f"{angle_consistency}, "
        f"same unique fictional person as all other images, consistent identity across all angles, "
        f"not based on any real individual, original character design, "
        f"professional social media photography, "
        f"cinematic depth of field, bokeh background, "
        f"watermark 'AI generated character' in bottom corner"
    )
    return prompt


def generate_video_prompt(persona: Dict, variation: Dict) -> str:
    """
    Prompt vidéo court (5-8 secondes) pour TikTok/Reels/Shorts.
    Gère les mouvements de tête latéraux avec maintien de la cohérence faciale.
    """
    desc = persona.get("physical_description", "young woman, expressive and engaging")
    niche = persona.get("niche", "lifestyle")
    personality = persona.get("personality", "confident and warm")

    setting = variation.get("setting", "modern minimalist space")
    lighting = variation.get("lighting", "warm golden hour light")
    tiktok_style = variation.get("tiktok_style", "lifestyle aesthetic")
    pose = variation.get("pose", "confident natural stance")
    action = variation.get("action", "smiling and looking at camera")

    face_angle_key = variation.get("face_angle", "Face caméra (0°)")
    face_anchors = extract_face_anchors(desc)

    # Construction du mouvement de tête selon l'angle sélectionné
    head_motion_map = {
        "Face caméra (0°)":    "camera slowly pushes in on face, head stays front-facing throughout",
        "3/4 droite (45°)":    "character slowly turns head from front to right 3/4 view and back, smooth motion",
        "3/4 gauche (45°)":    "character slowly turns head from front to left 3/4 view and back, smooth motion",
        "Profil droit (90°)":  "character gradually turns head fully to the right side, ending in clean profile",
        "Profil gauche (90°)": "character gradually turns head fully to the left side, ending in clean profile",
        "Légèrement baissé":   "character tilts chin slightly down then looks up into camera with expressive eyes",
        "Légèrement relevé":   "character lifts chin slightly, elongated neck, looking gently downward at lens",
    }
    head_motion = head_motion_map.get(face_angle_key, "natural head movement towards camera")

    prompt = (
        f"Short vertical TikTok/Reels video clip, 5 to 8 seconds, "
        f"fictional AI generated character, {desc}, {personality} personality, "
        f"{face_anchors}, "
        f"{action} in {setting}, {lighting}, "
        f"{head_motion}, "
        f"{tiktok_style}, {niche} content niche, "
        f"face identity locked and consistent throughout entire clip duration, "
        f"same fictional character at every frame even during head rotation, "
        f"no face morphing, no identity drift between frames, "
        f"expressive natural face, fluid authentic movement, "
        f"vertical 9:16 format, cinematic shallow depth of field, "
        f"social-media-ready quality, visually engaging first frame, "
        f"not depicting any real individual"
    )
    return prompt


def generate_negative_prompt(face_angle: str = "Face caméra (0°)") -> str:
    """
    Negative prompt adapté à l'angle de tête choisi.
    Bloque les artefacts spécifiques à chaque angle (ex : mauvaise oreille en profil).
    """
    base = (
        "deformed face, deformed hands, deformed fingers, missing fingers, "
        "extra limbs, extra fingers, mutated hands, bad anatomy, "
        "ugly, blurry, low quality, low resolution, pixelated, jpeg artifacts, "
        "watermark, unintended text, logo, username, signature, "
        "uncanny valley face, plastic skin, doll-like, wax figure, "
        "face morphing, identity drift, different person, inconsistent face, "
        "copy of a real celebrity, copy of a real person, recognisable real identity, "
        "nsfw, explicit content, nudity, violence, gore, disturbing content, "
        "wrong body proportions, distorted torso, mutation, "
        "overexposed, underexposed, out of frame, cropped face, "
        "duplicate, tiling, bad composition, amateur photo"
    )
    # Ajouts spécifiques selon l'angle
    angle_meta = FACE_ANGLE_META.get(face_angle, {})
    angle_neg = angle_meta.get("negative_add", "")
    if angle_neg:
        base += f", {angle_neg}"

    # Pour les angles de profil : on bloque les oreilles et mâchoires mal formées
    if "Profil" in face_angle:
        base += (
            ", two ears visible, wrong ear anatomy, deformed ear, "
            "ear in wrong position, broken jawline silhouette, "
            "asymmetric profile, misaligned nose bridge in profile"
        )

    # Pour les 3/4 : on bloque les yeux mal alignés
    if "3/4" in face_angle:
        base += (
            ", misaligned eyes, wrong eye depth perspective, "
            "flat face in 3/4 view, distorted nose from 3/4 angle"
        )

    return base


def generate_consistency_prompt(persona: Dict, face_angle: str = "Face caméra (0°)") -> str:
    """
    Prompt de cohérence renforcé : ancre l'identité faciale pour toutes les générations,
    y compris en profil ou 3/4. Injecter ce prompt dans chaque nouvelle génération
    (champ "style" ou "character" selon le modèle utilisé).
    """
    desc = persona.get("physical_description", "")
    style = persona.get("style", "")
    niche = persona.get("niche", "lifestyle")
    name = persona.get("name", "the character")

    face_anchors = extract_face_anchors(desc)
    angle_meta = FACE_ANGLE_META.get(face_angle, FACE_ANGLE_META["Face caméra (0°)"])
    angle_consistency = angle_meta["consistency_boost"]

    return (
        f"CHARACTER CONSISTENCY LOCK — Always the exact same fictional character: {name}. "
        f"Physical identity: {desc}. "
        f"Face anchors (never change): {face_anchors}. "
        f"Angle-specific consistency: {angle_consistency}. "
        f"Style: {style}, {niche} aesthetic. "
        f"RULES: same eye colour in every image, same nose shape from every angle, "
        f"same jawline and chin shape even when head is turned, "
        f"same skin tone and texture, same facial proportions, "
        f"face does not morph or change when head rotates, "
        f"unique original fictional character — not based on any real individual."
    )


def get_comfyui_consistency_tip(face_angle: str) -> str:
    """
    Retourne des conseils techniques (ComfyUI / A1111) pour maximiser
    la cohérence du visage selon l'angle sélectionné.
    """
    tips = {
        "Face caméra (0°)": (
            "**Modèles recommandés :** SDXL ou SD 1.5 avec DPM++ 2M Karras, 30 steps. "
            "Seed fixe pour reproduire le même visage. CFG 7–8."
        ),
        "3/4 droite (45°)": (
            "**Recommandé :** IP-Adapter FaceID + ControlNet OpenPose. "
            "Charge ta photo de référence dans IP-Adapter (poids 0.6–0.8). "
            "Seed fixe obligatoire entre chaque génération."
        ),
        "3/4 gauche (45°)": (
            "**Recommandé :** IP-Adapter FaceID + ControlNet OpenPose. "
            "Charge ta photo de référence dans IP-Adapter (poids 0.6–0.8). "
            "Seed fixe obligatoire entre chaque génération."
        ),
        "Profil droit (90°)": (
            "**Difficile sans outil.** Recommandé : ControlNet Depth + IP-Adapter FaceID. "
            "Génère d'abord une image de face, puis utilise img2img + ControlNet pour tourner la tête. "
            "Ou utilise un modèle vidéo (Kling/Runway) pour animer la rotation depuis une image front."
        ),
        "Profil gauche (90°)": (
            "**Difficile sans outil.** Recommandé : ControlNet Depth + IP-Adapter FaceID. "
            "Génère d'abord une image de face, puis utilise img2img + ControlNet pour tourner la tête. "
            "Ou utilise un modèle vidéo (Kling/Runway) pour animer la rotation depuis une image front."
        ),
        "Légèrement baissé": (
            "**Fonctionne bien** avec SDXL. Ajoute « chin down, slight downward tilt » au prompt. "
            "CFG 7, 25–30 steps, DPM++ 2M."
        ),
        "Légèrement relevé": (
            "**Fonctionne bien** avec SDXL. Ajoute « chin up, neck elongated » au prompt. "
            "CFG 7, 25–30 steps, DPM++ 2M."
        ),
    }
    return tips.get(face_angle, "Utilise une seed fixe pour reproduire le même visage.")
