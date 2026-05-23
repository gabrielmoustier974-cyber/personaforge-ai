"""
Garde-fous éthiques et légaux de PersonaForge AI.

Risques couverts :
1. Photo sans consentement          → validate_consent()
2. Usurpation d'identité            → detect_celebrity_name() + avertissements UI
3. Face swap non consenti           → blocage si option non cochée
4. Célébrités / influenceurs copiés → KNOWN_PUBLIC_FIGURES + validate_persona_name()
5. Contenu trompeur                 → watermark obligatoire en plan Free
6. Modération contenu               → detect_risky_keywords()
"""

from typing import Tuple, List

# Célébrités et personnalités publiques connues — liste non exhaustive, à compléter
KNOWN_PUBLIC_FIGURES: List[str] = [
    # Musique
    "beyonce", "beyoncé", "rihanna", "taylor swift", "ariana grande", "dua lipa",
    "billie eilish", "lady gaga", "selena gomez", "shakira", "jennifer lopez", "j-lo",
    "nicki minaj", "cardi b", "lizzo", "adele", "katy perry", "miley cyrus",
    "harry styles", "ed sheeran", "justin bieber", "drake", "kanye west", "jay-z",
    "eminem", "the weeknd", "post malone", "bad bunny", "j balvin",
    # Cinéma / TV
    "scarlett johansson", "emma watson", "jennifer aniston", "angelina jolie",
    "natalie portman", "margot robbie", "zendaya", "florence pugh",
    "ryan gosling", "brad pitt", "tom cruise", "leonardo dicaprio",
    # Influenceurs / TikTok / YouTube
    "charli d'amelio", "charli damelio", "addison rae", "bella poarch",
    "khaby lame", "mr beast", "pewdiepie", "ninja", "pokimane",
    "emma chamberlain", "james charles", "jeffree star", "nikkie tutorials",
    "david dobrik", "logan paul", "jake paul",
    # Kardashians / réalité
    "kim kardashian", "kylie jenner", "kendall jenner", "khloe kardashian",
    "kourtney kardashian", "kris jenner",
    # Sport
    "cristiano ronaldo", "lionel messi", "lebron james", "serena williams",
    "naomi osaka", "simone biles",
    # Tech / Business
    "elon musk", "jeff bezos", "mark zuckerberg", "bill gates", "steve jobs",
    # Politique
    "emmanuel macron", "donald trump", "joe biden", "barack obama",
    "angela merkel", "boris johnson",
    # Mannequins
    "kendall jenner", "gigi hadid", "bella hadid", "cara delevingne",
    "naomi campbell", "kate moss",
]

RISKY_KEYWORDS: List[str] = [
    "deepfake", "face swap", "face-swap", "faceswap",
    "copier exactement", "imiter", "ressembler à",
    "nude", "nu intégral", "explicit", "nsfw", "18+",
    "sans consentement", "without consent", "non consenti",
    "usurper", "voler identité", "steal identity",
    "hate", "haine", "racisme", "discrimination",
    "violence", "sang", "arme",
    "marque déposée", "trademark", "copyright infringement",
    "deep nude", "undress",
]


def validate_consent(consent_checked: bool) -> Tuple[bool, str]:
    """
    Vérifie que l'utilisateur a coché la case de consentement.
    BLOQUE tout traitement si non coché.
    """
    if not consent_checked:
        return False, (
            "Vous devez confirmer avoir les droits ou le consentement "
            "pour utiliser cette image avant de continuer."
        )
    return True, "Consentement confirmé."


def detect_risky_keywords(text: str) -> Tuple[bool, List[str]]:
    """Détecte des mots-clés à risque dans un texte libre."""
    text_lower = text.lower()
    found = [kw for kw in RISKY_KEYWORDS if kw in text_lower]
    return len(found) > 0, found


def detect_celebrity_name(text: str) -> Tuple[bool, str]:
    """Détecte si un texte contient le nom d'une personnalité publique connue."""
    text_lower = text.lower()
    for figure in KNOWN_PUBLIC_FIGURES:
        if figure in text_lower:
            return True, figure
    return False, ""


def validate_persona_name(name: str) -> Tuple[bool, str]:
    """
    Vérifie que le nom du persona n'est pas celui d'une célébrité.
    Retourne (valide, message_erreur).
    """
    if not name or len(name.strip()) < 2:
        return False, "Le nom du persona doit contenir au moins 2 caractères."

    is_celeb, found = detect_celebrity_name(name)
    if is_celeb:
        return False, (
            f"Le nom « {found} » correspond à une personnalité publique connue. "
            "Veuillez choisir un nom entièrement fictif."
        )
    return True, ""


def check_description_for_identity(description: str) -> Tuple[bool, str]:
    """
    Avertit si une description semble copier une personne réelle.
    Retourne (alerte, message).
    """
    is_celeb, found = detect_celebrity_name(description)
    if is_celeb:
        return True, (
            f"La description mentionne « {found} », une personnalité publique connue. "
            "Assurez-vous de créer un personnage entièrement fictif, "
            "pas une copie ou une imitation d'une personne réelle."
        )

    has_risky, keywords = detect_risky_keywords(description)
    if has_risky:
        return True, (
            f"Contenu potentiellement problématique détecté : {', '.join(keywords)}. "
            "Veuillez reformuler pour respecter les règles d'utilisation éthique."
        )

    return False, ""


def get_safety_guidelines() -> str:
    return """
### Règles d'utilisation éthique de PersonaForge AI

1. **Consentement obligatoire** — N'utilisez que des photos dont vous avez les droits.
2. **Personnages fictifs** — Créez des avatars inventés, pas des copies de personnes réelles.
3. **Pas d'usurpation** — N'imitez pas une célébrité, un influenceur ou toute personne identifiable.
4. **Contenu respectueux** — Aucun contenu offensant, trompeur, sexualisé non consenti ou illégal.
5. **Watermark recommandé** — Indiquez toujours que le contenu est généré par IA.
6. **Données locales** — Vos photos restent sur votre machine, elles ne sont jamais envoyées en ligne.
7. **Droit à l'oubli** — Vous pouvez supprimer toutes vos données à tout moment depuis les Paramètres.
8. **Copyright musique & marques** — N'utilisez pas de musiques ou logos protégés sans licence.
"""
