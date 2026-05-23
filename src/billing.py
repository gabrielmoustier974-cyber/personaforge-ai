"""
Système freemium — crédits mensuels, plans, upgrade simulé (V1 local, sans paiement réel).

Plans :
  free    —  10 crédits/mois — 0€
  starter — 150 crédits/mois — 7,99€/mois
  pro     — 600 crédits/mois — 19,99€/mois
  studio  — 2500 crédits/mois — 49€/mois

Architecture V2 : remplacer upgrade_plan() par un webhook Stripe.
Les clés API seront stockées dans un fichier .env jamais versionné.
"""

from datetime import date, datetime
from typing import Dict, Optional, Tuple

from .config import BILLING_FILE, CREDIT_COSTS, PLANS
from .storage import load_json, save_json

_DEFAULT_BILLING: Dict = {
    "plan": "free",
    "credits_used": 0,
    "last_reset": date.today().isoformat(),
    "history": [],
}


# ---------------------------------------------------------------------------
# Chargement / sauvegarde
# ---------------------------------------------------------------------------

def _load() -> Dict:
    data = load_json(BILLING_FILE, _DEFAULT_BILLING.copy())
    for k, v in _DEFAULT_BILLING.items():
        if k not in data:
            data[k] = v
    return data


def _save(data: Dict) -> bool:
    return save_json(BILLING_FILE, data)


# ---------------------------------------------------------------------------
# Réinitialisation mensuelle
# ---------------------------------------------------------------------------

def reset_monthly_credits_if_needed() -> bool:
    """
    Réinitialise les crédits si on est dans un nouveau mois calendaire.
    Retourne True si une réinitialisation a eu lieu.
    """
    data = _load()
    last_reset = date.fromisoformat(data["last_reset"])
    today = date.today()

    if today.year == last_reset.year and today.month == last_reset.month:
        return False

    plan_info = PLANS.get(data["plan"], PLANS["free"])
    data["credits_used"] = 0
    data["last_reset"] = today.isoformat()
    _save(data)
    return True


# ---------------------------------------------------------------------------
# Lecture du plan et des crédits
# ---------------------------------------------------------------------------

def get_user_plan() -> str:
    return _load().get("plan", "free")


def get_plan_info(plan: Optional[str] = None) -> Dict:
    if plan is None:
        plan = get_user_plan()
    return PLANS.get(plan, PLANS["free"])


def get_remaining_credits() -> int:
    reset_monthly_credits_if_needed()
    data = _load()
    limit = PLANS.get(data["plan"], PLANS["free"])["credits_per_month"]
    used = data.get("credits_used", 0)
    return max(0, limit - used)


def get_next_reset_date() -> str:
    data = _load()
    last = date.fromisoformat(data["last_reset"])
    if last.month == 12:
        nxt = date(last.year + 1, 1, 1)
    else:
        nxt = date(last.year, last.month + 1, 1)
    return nxt.strftime("%d/%m/%Y")


def get_billing_summary() -> Dict:
    reset_monthly_credits_if_needed()
    data = _load()
    plan = data.get("plan", "free")
    plan_info = PLANS.get(plan, PLANS["free"])
    limit = plan_info["credits_per_month"]
    used = data.get("credits_used", 0)
    remaining = max(0, limit - used)
    return {
        "plan": plan,
        "plan_info": plan_info,
        "credits_used": used,
        "credits_limit": limit,
        "credits_remaining": remaining,
        "next_reset": get_next_reset_date(),
        "watermark_required": plan_info.get("watermark_required", True),
        "max_personas": plan_info.get("max_personas"),
        "history": data.get("history", [])[-10:],
    }


# ---------------------------------------------------------------------------
# Consommation de crédits
# ---------------------------------------------------------------------------

def can_generate(cost: int) -> Tuple[bool, str]:
    """
    Vérifie si l'utilisateur peut se permettre le coût demandé.
    Retourne (ok, message_upgrade).
    """
    remaining = get_remaining_credits()
    if remaining >= cost:
        return True, ""

    plan = get_user_plan()
    upgrade_hints = {
        "free": "Passez à **STARTER** (7,99€/mois) pour 150 crédits/mois.",
        "starter": "Passez à **PRO** (19,99€/mois) pour 600 crédits/mois.",
        "pro": "Passez à **STUDIO** (49€/mois) pour 2500 crédits/mois.",
        "studio": "Contactez-nous pour un plan personnalisé.",
    }
    msg = (
        f"Crédits insuffisants — il vous reste **{remaining}** crédit(s) "
        f"et cette action en coûte **{cost}**. "
        f"{upgrade_hints.get(plan, '')}"
    )
    return False, msg


def consume_credits(amount: int, action: str = "") -> Tuple[bool, str]:
    """
    Débite des crédits après vérification.
    Retourne (succès, message).
    """
    ok, msg = can_generate(amount)
    if not ok:
        return False, msg

    data = _load()
    data["credits_used"] = data.get("credits_used", 0) + amount

    remaining_after = max(0, PLANS.get(data["plan"], PLANS["free"])["credits_per_month"] - data["credits_used"])
    data["history"].append({
        "date": datetime.now().isoformat(),
        "action": action,
        "credits_consumed": amount,
        "credits_remaining": remaining_after,
    })
    data["history"] = data["history"][-200:]

    _save(data)
    return True, f"{amount} crédit(s) utilisé(s). Reste : {remaining_after}."


# ---------------------------------------------------------------------------
# Upgrade de plan (simulation V1 — sans paiement réel)
# ---------------------------------------------------------------------------

def upgrade_plan(new_plan: str) -> Tuple[bool, str]:
    """
    Simule un changement de plan localement.
    En V2 : déclencher une session Stripe Checkout ici.
    """
    if new_plan not in PLANS:
        return False, f"Plan inconnu : {new_plan}"
    data = _load()
    old_plan = data.get("plan", "free")
    if old_plan == new_plan:
        return False, "Vous êtes déjà sur ce plan."
    data["plan"] = new_plan
    data["credits_used"] = 0
    data["last_reset"] = date.today().isoformat()
    data["history"].append({
        "date": datetime.now().isoformat(),
        "action": f"upgrade: {old_plan} → {new_plan}",
        "credits_consumed": 0,
        "credits_remaining": PLANS[new_plan]["credits_per_month"],
    })
    _save(data)
    return True, f"Plan mis à jour : {PLANS[new_plan]['name']} ({PLANS[new_plan]['price']})"


def downgrade_plan(new_plan: str) -> Tuple[bool, str]:
    """Rétrogradation de plan."""
    return upgrade_plan(new_plan)
