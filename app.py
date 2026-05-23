"""
PersonaForge AI — Application principale Streamlit.
Crée des personnages fictifs et génère du contenu TikTok/Reels.

Lancement : streamlit run app.py
"""

import sys
from pathlib import Path

# Assure que le dossier racine du projet est dans le path Python
sys.path.insert(0, str(Path(__file__).parent))

import io
import json
from datetime import datetime

import streamlit as st

from src.billing import (
    can_generate,
    consume_credits,
    get_billing_summary,
    reset_monthly_credits_if_needed,
    upgrade_plan,
    downgrade_plan,
)
from src.config import (
    APP_VERSION,
    CREDIT_COSTS,
    CREDIT_LABELS,
    LEGAL_DISCLAIMER,
    NICHES,
    PLANS,
)
from src.export_manager import export_to_json, export_to_markdown
from src.prompt_generator import (
    generate_consistency_prompt,
    generate_image_prompt,
    generate_negative_prompt,
    generate_video_prompt,
    get_variation_options,
    get_face_angle_options,
    get_angle_difficulty_tip,
    get_comfyui_consistency_tip,
)
from src.safety import (
    check_description_for_identity,
    get_safety_guidelines,
    validate_consent,
    validate_persona_name,
)
from src.image_generator import generate_image, MODELS, check_pollinations_status
from src.script_generator import generate_script
from src.storage import (
    add_persona,
    add_project,
    delete_all_data,
    delete_persona,
    delete_project,
    ensure_directories,
    generate_id,
    get_image_info,
    load_personas,
    load_projects,
    load_project_image,
    save_uploaded_image,
    validate_image,
)
from src.utils import (
    build_example_personas,
    format_datetime,
    format_file_size,
    get_aspect_ratio_warning,
    resize_image_for_display,
    truncate_text,
)

# ---------------------------------------------------------------------------
# Configuration de la page
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="PersonaForge AI",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# CSS global
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
    .main-title { font-size: 2rem; font-weight: 800; margin-bottom: 0; }
    .subtitle   { color: #888; margin-top: 0; font-size: 0.95rem; }
    .credit-bar { background: #1e1e2e; border-radius: 12px; padding: 16px; margin-bottom: 12px; }
    .plan-badge { display: inline-block; padding: 2px 10px; border-radius: 20px;
                  font-size: 0.75rem; font-weight: 700; letter-spacing: 0.05em; }
    .plan-free    { background:#374151; color:#d1d5db; }
    .plan-starter { background:#1d4ed8; color:#bfdbfe; }
    .plan-pro     { background:#7c3aed; color:#ede9fe; }
    .plan-studio  { background:#b45309; color:#fef3c7; }
    .warning-box { background:#431407; border-left:4px solid #ea580c;
                   border-radius:8px; padding:12px 16px; margin:8px 0; }
    .success-box { background:#052e16; border-left:4px solid #16a34a;
                   border-radius:8px; padding:12px 16px; margin:8px 0; }
    .info-box    { background:#1e3a5f; border-left:4px solid #3b82f6;
                   border-radius:8px; padding:12px 16px; margin:8px 0; }
    .persona-card { background:#1e1e2e; border-radius:12px; padding:16px; margin:8px 0; }
    .prompt-box  { background:#0f172a; border:1px solid #334155;
                   border-radius:8px; padding:14px; font-size:0.85rem;
                   font-family:monospace; white-space:pre-wrap; }
    div[data-testid="stExpander"] { border:1px solid #334155; border-radius:8px; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------
ensure_directories()
reset_monthly_credits_if_needed()


# ---------------------------------------------------------------------------
# Helpers d'état de session
# ---------------------------------------------------------------------------
def _ss(key: str, default=None):
    """Raccourci st.session_state avec valeur par défaut."""
    if key not in st.session_state:
        st.session_state[key] = default
    return st.session_state[key]


# ---------------------------------------------------------------------------
# Sidebar — navigation + billing widget
# ---------------------------------------------------------------------------

def render_sidebar():
    with st.sidebar:
        st.markdown("## 🎭 PersonaForge AI")
        st.markdown(f"<small style='color:#666'>v{APP_VERSION}</small>", unsafe_allow_html=True)
        st.divider()

        # Widget crédits
        billing = get_billing_summary()
        plan = billing["plan"]
        plan_info = billing["plan_info"]
        remaining = billing["credits_remaining"]
        limit = billing["credits_limit"]

        badge_class = f"plan-{plan}"
        st.markdown(
            f'<span class="plan-badge {badge_class}">{plan_info["emoji"]} {plan_info["name"]}</span>',
            unsafe_allow_html=True,
        )

        progress = min(1.0, (limit - remaining) / max(limit, 1))
        st.progress(progress)
        st.markdown(
            f"**{remaining}** / {limit} crédits restants  \n"
            f"<small style='color:#666'>Renouvellement le {billing['next_reset']}</small>",
            unsafe_allow_html=True,
        )

        if plan != "studio":
            next_plans = {"free": "starter", "starter": "pro", "pro": "studio"}
            next_p = next_plans.get(plan, "studio")
            if st.button(f"Upgrade → {PLANS[next_p]['name']} {PLANS[next_p]['emoji']}", use_container_width=True):
                st.session_state["page"] = "billing"
                st.rerun()

        st.divider()

        # Navigation
        pages = {
            "home": "🏠 Tableau de bord",
            "new_project": "➕ Nouveau projet",
            "personas": "👤 Mes personas",
            "generate": "✨ Générer du contenu",
            "export": "📦 Exporter",
            "billing": "💳 Plans & Crédits",
            "settings": "⚙️ Paramètres",
        }

        current = _ss("page", "home")
        for key, label in pages.items():
            if st.button(label, use_container_width=True, key=f"nav_{key}",
                         type="primary" if current == key else "secondary"):
                st.session_state["page"] = key
                st.rerun()

        st.divider()
        st.markdown(
            "<small style='color:#555'>Usage éthique uniquement.<br>"
            "Personnages fictifs · Consentement requis.</small>",
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Page : Tableau de bord
# ---------------------------------------------------------------------------

def page_home():
    st.markdown('<p class="main-title">🎭 PersonaForge AI</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtitle">Crée des personnages fictifs et génère du contenu TikTok / Reels</p>',
        unsafe_allow_html=True,
    )
    st.divider()

    billing = get_billing_summary()
    personas = load_personas()
    projects = load_projects()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Crédits restants", billing["credits_remaining"], f"/ {billing['credits_limit']}")
    col2.metric("Personas créés", len(personas))
    col3.metric("Projets", len(projects))
    col4.metric("Plan actuel", billing["plan_info"]["name"])

    st.divider()

    # Disclaimer légal
    with st.expander("⚖️ Règles d'utilisation éthique — à lire", expanded=False):
        st.markdown(LEGAL_DISCLAIMER)
        st.markdown(get_safety_guidelines())

    # Coûts en crédits
    st.subheader("💡 Coût des actions")
    cols = st.columns(len(CREDIT_COSTS))
    for i, (action, cost) in enumerate(CREDIT_COSTS.items()):
        cols[i].metric(CREDIT_LABELS.get(action, action), f"{cost} crédit{'s' if cost > 1 else ''}")

    st.divider()

    # Personas récents
    st.subheader("👤 Personas récents")
    if not personas:
        st.info("Aucun persona encore — commencez par créer un nouveau projet.")
        if st.button("➕ Créer mon premier persona", type="primary"):
            st.session_state["page"] = "new_project"
            st.rerun()
    else:
        display = personas[-6:][::-1]
        cols = st.columns(min(3, len(display)))
        for i, p in enumerate(display):
            with cols[i % 3]:
                st.markdown(
                    f"""<div class="persona-card">
                    <b>{p.get('name','?')}</b> · {p.get('age','?')} ans<br>
                    <small>{p.get('niche','?')} · {p.get('style','')[:50]}</small>
                    </div>""",
                    unsafe_allow_html=True,
                )

    # Personas d'exemple
    st.divider()
    st.subheader("📋 Personas d'exemple")
    st.caption("Deux personas prêts à l'emploi pour tester l'application.")
    example_btn_col1, example_btn_col2 = st.columns(2)

    examples = build_example_personas()
    for i, ex in enumerate(examples):
        col = example_btn_col1 if i == 0 else example_btn_col2
        with col:
            with st.expander(f"🎭 {ex['name']} — {ex['niche']}"):
                st.markdown(f"**Personnalité :** {ex['personality']}")
                st.markdown(f"**Style :** {ex['style']}")
                st.markdown(f"**Description :** {ex['physical_description']}")
                st.markdown(f"**Limites :** {ex['limits']}")
                if st.button(f"Utiliser {ex['name']}", key=f"use_example_{ex['id']}"):
                    st.session_state["active_persona"] = ex
                    st.session_state["page"] = "generate"
                    st.rerun()


# ---------------------------------------------------------------------------
# Page : Nouveau projet
# ---------------------------------------------------------------------------

def page_new_project():
    st.header("➕ Nouveau projet")
    st.caption("Importez une photo de référence et créez votre persona fictif.")

    billing = get_billing_summary()
    max_p = billing["max_personas"]
    personas = load_personas()
    if max_p is not None and len(personas) >= max_p:
        st.error(
            f"Vous avez atteint la limite de {max_p} personas pour le plan {billing['plan_info']['name']}. "
            "Passez à un plan supérieur pour en créer davantage."
        )
        if st.button("Voir les plans"):
            st.session_state["page"] = "billing"
            st.rerun()
        return

    st.divider()

    # === Étape 1 : Consentement ===
    st.subheader("1️⃣ Consentement obligatoire")
    st.markdown(
        '<div class="warning-box">Vous devez confirmer vos droits avant d\'importer une photo.</div>',
        unsafe_allow_html=True,
    )
    consent = st.checkbox(
        "Je confirme avoir les droits ou le consentement explicite pour utiliser cette image."
        " Je n'utiliserai pas PersonaForge AI pour copier une célébrité, "
        "un influenceur ou toute personne réelle sans accord."
    )

    ok_consent, msg_consent = validate_consent(consent)
    if not ok_consent:
        st.warning(msg_consent)
        return

    st.markdown('<div class="success-box">Consentement confirmé. Vous pouvez continuer.</div>',
                unsafe_allow_html=True)

    st.divider()

    # === Étape 2 : Photo de référence ===
    st.subheader("2️⃣ Photo de référence")
    fictional_mode = st.checkbox(
        "Créer un personnage fictif inspiré de la photo, sans copier exactement une personne réelle.",
        value=True,
        help="Recommandé : crée un avatar original inspiré de traits généraux, pas une copie conforme.",
    )

    uploaded = st.file_uploader(
        "Importer une photo JPG / PNG / WebP (max 10 MB)",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed",
    )

    image_bytes = None
    image_info = {}

    if uploaded:
        image_bytes = uploaded.read()
        valid, msg = validate_image(image_bytes, uploaded.name)
        if not valid:
            st.error(f"Image rejetée : {msg}")
            return

        image_info = get_image_info(image_bytes)
        ratio_warn = get_aspect_ratio_warning(image_info.get("width", 0), image_info.get("height", 0))

        col_img, col_meta = st.columns([1, 2])
        with col_img:
            st.image(resize_image_for_display(image_bytes), caption="Aperçu", width=200)
        with col_meta:
            st.markdown(
                f"**Fichier :** {uploaded.name}  \n"
                f"**Taille :** {format_file_size(len(image_bytes))}  \n"
                f"**Dimensions :** {image_info.get('width')}×{image_info.get('height')} px"
            )
            if ratio_warn:
                st.warning(ratio_warn)

    st.divider()

    # === Étape 3 : Fiche persona ===
    st.subheader("3️⃣ Créer le persona fictif")

    with st.form("form_persona"):
        col_a, col_b = st.columns(2)
        with col_a:
            p_name = st.text_input("Nom fictif du persona *", placeholder="Ex : Axelle, Lola, Zara…")
            p_age = st.number_input("Âge fictif", min_value=18, max_value=80, value=24)
            p_niche = st.selectbox("Niche / thématique", NICHES)
        with col_b:
            p_personality = st.text_area(
                "Personnalité", height=80,
                placeholder="Ex : Déterminée, inspirante, authentique, bienveillante…"
            )
            p_style = st.text_area(
                "Style vestimentaire", height=80,
                placeholder="Ex : Athleisure premium, tons neutres, tenues techniques…"
            )

        p_desc = st.text_area(
            "Description physique générale *",
            placeholder=(
                "Ex : Femme fictive, cheveux bruns longs, teint lumineux, "
                "carrure athlétique, regard intense…\n"
                "Ne mentionnez aucune vraie personne."
            ),
            height=100,
        )
        p_limits = st.text_area(
            "Limites à respecter pour ce persona",
            value="Personnage entièrement fictif. Contenu positif et éthique uniquement.",
            height=70,
        )

        submitted = st.form_submit_button("Créer le persona", type="primary", use_container_width=True)

    if submitted:
        # Validations
        errors = []

        if not p_name.strip():
            errors.append("Le nom du persona est obligatoire.")
        else:
            valid_name, name_err = validate_persona_name(p_name)
            if not valid_name:
                errors.append(name_err)

        if not p_desc.strip():
            errors.append("La description physique est obligatoire.")
        else:
            has_warn, warn_msg = check_description_for_identity(p_desc)
            if has_warn:
                errors.append(warn_msg)

        if p_personality:
            has_w, w_msg = check_description_for_identity(p_personality)
            if has_w:
                errors.append(w_msg)

        if errors:
            for e in errors:
                st.error(e)
        else:
            project_id = generate_id()

            # Sauvegarde de l'image si fournie
            if image_bytes:
                save_uploaded_image(image_bytes, uploaded.name, project_id)

            persona = {
                "id": generate_id(),
                "project_id": project_id,
                "name": p_name.strip(),
                "age": int(p_age),
                "niche": p_niche,
                "personality": p_personality.strip(),
                "style": p_style.strip(),
                "physical_description": p_desc.strip(),
                "limits": p_limits.strip(),
                "is_fictional": fictional_mode,
                "watermark_required": billing["watermark_required"],
                "created_at": datetime.now().isoformat(),
            }

            project = {
                "id": project_id,
                "persona_id": persona["id"],
                "persona_name": persona["name"],
                "has_image": image_bytes is not None,
                "niche": p_niche,
                "created_at": datetime.now().isoformat(),
            }

            add_persona(persona)
            add_project(project)

            st.success(f"Persona **{p_name}** créé avec succès !")
            st.session_state["active_persona"] = persona
            st.session_state["page"] = "generate"
            st.rerun()


# ---------------------------------------------------------------------------
# Page : Mes personas
# ---------------------------------------------------------------------------

def page_personas():
    st.header("👤 Mes personas")

    personas = load_personas()
    examples = build_example_personas()

    all_personas = personas + [e for e in examples if not any(p.get("id") == e["id"] for p in personas)]

    if not all_personas:
        st.info("Aucun persona. Créez-en un depuis « Nouveau projet ».")
        return

    for p in reversed(all_personas):
        is_example = p.get("id", "").startswith("example_")
        with st.expander(
            f"{'📋' if is_example else '👤'} **{p.get('name','?')}** "
            f"· {p.get('age','?')} ans · {p.get('niche','?')}"
            f"{'  _(exemple)_' if is_example else ''}",
            expanded=False,
        ):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**Personnalité :** {p.get('personality', '—')}")
                st.markdown(f"**Style :** {p.get('style', '—')}")
                st.markdown(f"**Description :** {p.get('physical_description', '—')}")
                st.markdown(f"**Limites :** {p.get('limits', '—')}")
                st.markdown(f"**Fictif :** {'Oui' if p.get('is_fictional') else 'Non (avec consentement)'}")
                if p.get("created_at"):
                    st.caption(f"Créé le {format_datetime(p['created_at'])}")

                # Image de référence
                img = load_project_image(p.get("project_id", ""))
                if img:
                    st.image(resize_image_for_display(img, max_width=180), caption="Photo de référence")

            with col2:
                if st.button("Utiliser ce persona", key=f"use_{p['id']}"):
                    st.session_state["active_persona"] = p
                    st.session_state["page"] = "generate"
                    st.rerun()

                if not is_example:
                    if st.button("Supprimer", key=f"del_{p['id']}", type="secondary"):
                        st.session_state[f"confirm_del_{p['id']}"] = True

                    if st.session_state.get(f"confirm_del_{p['id']}"):
                        st.warning("Confirmer la suppression ?")
                        col_yes, col_no = st.columns(2)
                        if col_yes.button("Oui, supprimer", key=f"yes_{p['id']}"):
                            delete_persona(p["id"])
                            if p.get("project_id"):
                                delete_project(p["project_id"])
                            st.session_state.pop(f"confirm_del_{p['id']}", None)
                            st.rerun()
                        if col_no.button("Annuler", key=f"no_{p['id']}"):
                            st.session_state.pop(f"confirm_del_{p['id']}", None)
                            st.rerun()


# ---------------------------------------------------------------------------
# Page : Générer du contenu
# ---------------------------------------------------------------------------

def page_generate():
    st.header("✨ Générer du contenu")

    billing = get_billing_summary()
    remaining = billing["credits_remaining"]

    # Sélection du persona
    personas = load_personas()
    examples = build_example_personas()
    all_personas = personas + [e for e in examples if not any(p.get("id") == e["id"] for p in personas)]

    if not all_personas:
        st.warning("Créez d'abord un persona depuis « Nouveau projet ».")
        return

    # Persona actif
    active = st.session_state.get("active_persona")
    persona_names = [f"{p['name']} ({p['niche']})" for p in all_personas]
    active_idx = 0
    if active:
        for i, p in enumerate(all_personas):
            if p.get("id") == active.get("id"):
                active_idx = i
                break

    selected_idx = st.selectbox("Persona à utiliser", range(len(all_personas)),
                                format_func=lambda i: persona_names[i], index=active_idx)
    persona = all_personas[selected_idx]
    st.session_state["active_persona"] = persona

    st.markdown(
        f'<div class="persona-card"><b>{persona["name"]}</b> · {persona["age"]} ans · {persona["niche"]}<br>'
        f'<small>{persona.get("physical_description","")}</small></div>',
        unsafe_allow_html=True,
    )

    st.divider()

    # === Variation ===
    st.subheader("🎨 Configurer la variation")
    opts = get_variation_options()
    angle_opts = get_face_angle_options()

    col1, col2, col3 = st.columns(3)
    with col1:
        hair = st.selectbox("Cheveux", opts["hair"])
        outfit = st.selectbox("Tenue", opts["outfit"])
        makeup = st.selectbox("Maquillage", opts["makeup"])
    with col2:
        setting = st.selectbox("Décor", opts["setting"])
        pose = st.selectbox("Pose", opts["pose"])
        action = st.selectbox("Action", opts["action"])
    with col3:
        lighting = st.selectbox("Lumière", opts["lighting"])
        tiktok_style = st.selectbox("Style TikTok/Reels", opts["tiktok_style"])
        face_angle = st.selectbox(
            "Angle de tête",
            angle_opts,
            help="Choisir l'angle du visage dans l'image ou la vidéo générée.",
        )

    topic = st.text_input(
        "Thème ou sujet du contenu (optionnel)",
        placeholder="Ex : journée en salle de sport",
    )

    # Conseil contextuel selon l'angle
    difficulty_tip = get_angle_difficulty_tip(face_angle)
    if difficulty_tip:
        st.markdown(
            f'<div class="warning-box">⚠️ {difficulty_tip}</div>',
            unsafe_allow_html=True,
        )

    variation = {
        "hair": hair,
        "outfit": outfit,
        "makeup": makeup,
        "setting": setting,
        "pose": pose,
        "action": action,
        "lighting": lighting,
        "tiktok_style": tiktok_style,
        "face_angle": face_angle,
    }

    st.divider()

    # === Génération des prompts ===
    st.subheader("🖼️ Générer les prompts image & vidéo")
    st.caption(f"Coût : **{CREDIT_COSTS['image_prompt']} crédit** · Reste : {remaining}")

    if st.button("Générer les prompts", type="primary", disabled=remaining < CREDIT_COSTS["image_prompt"]):
        ok, msg = can_generate(CREDIT_COSTS["image_prompt"])
        if not ok:
            st.error(msg)
        else:
            ok2, msg2 = consume_credits(CREDIT_COSTS["image_prompt"], "image_prompt")
            if ok2:
                angle = variation.get("face_angle", "Face caméra (0°)")
                prompts = {
                    "image_prompt": generate_image_prompt(persona, variation),
                    "video_prompt": generate_video_prompt(persona, variation),
                    "negative_prompt": generate_negative_prompt(angle),
                    "consistency_prompt": generate_consistency_prompt(persona, angle),
                    "face_angle": angle,
                    "comfyui_tip": get_comfyui_consistency_tip(angle),
                }
                st.session_state["last_prompts"] = prompts
                st.session_state["last_variation"] = variation
                st.success(msg2)
                st.rerun()
            else:
                st.error(msg2)

    if remaining < CREDIT_COSTS["image_prompt"]:
        st.warning(f"Crédits insuffisants. Il vous reste {remaining} crédit(s).")

    if "last_prompts" in st.session_state:
        prompts = st.session_state["last_prompts"]
        tabs = st.tabs(["🖼️ Image", "🎬 Vidéo", "🚫 Negative", "🔗 Cohérence"])
        with tabs[0]:
            st.markdown('<div class="prompt-box">' + prompts["image_prompt"].replace("\n", "<br>") + "</div>",
                        unsafe_allow_html=True)
            st.download_button("Copier / Télécharger", prompts["image_prompt"], file_name="prompt_image.txt")
        with tabs[1]:
            st.markdown('<div class="prompt-box">' + prompts["video_prompt"].replace("\n", "<br>") + "</div>",
                        unsafe_allow_html=True)
            st.download_button("Copier / Télécharger", prompts["video_prompt"], file_name="prompt_video.txt")
        with tabs[2]:
            st.markdown('<div class="prompt-box">' + prompts["negative_prompt"] + "</div>",
                        unsafe_allow_html=True)
            st.download_button("Copier / Télécharger", prompts["negative_prompt"], file_name="prompt_negative.txt")
        with tabs[3]:
            st.markdown('<div class="prompt-box">' + prompts["consistency_prompt"] + "</div>",
                        unsafe_allow_html=True)
            st.download_button("Copier / Télécharger", prompts["consistency_prompt"], file_name="prompt_consistency.txt")
            if prompts.get("comfyui_tip"):
                st.markdown("---")
                st.markdown("**Conseil technique pour cet angle :**")
                st.markdown(
                    f'<div class="info-box">{prompts["comfyui_tip"]}</div>',
                    unsafe_allow_html=True,
                )

    st.divider()

    # === Script TikTok ===
    st.subheader("🎵 Générer le script TikTok / Reels")
    st.caption(f"Coût : **{CREDIT_COSTS['tiktok_script']} crédit** · Reste : {remaining}")

    billing_now = get_billing_summary()
    remaining_now = billing_now["credits_remaining"]

    if st.button("Générer le script", type="primary", disabled=remaining_now < CREDIT_COSTS["tiktok_script"]):
        ok, msg = can_generate(CREDIT_COSTS["tiktok_script"])
        if not ok:
            st.error(msg)
        else:
            ok2, msg2 = consume_credits(CREDIT_COSTS["tiktok_script"], "tiktok_script")
            if ok2:
                var = st.session_state.get("last_variation", variation)
                script = generate_script(persona, var, topic)
                st.session_state["last_script"] = script
                st.success(msg2)
                st.rerun()
            else:
                st.error(msg2)

    if remaining_now < CREDIT_COSTS["tiktok_script"]:
        st.warning(f"Crédits insuffisants. Il vous reste {remaining_now} crédit(s).")

    if "last_script" in st.session_state:
        script = st.session_state["last_script"]
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.markdown(f"**Hook :** {script['hook']}")
            st.markdown(f"**Texte écran :** {script['screen_text']}")
            st.markdown(f"**Format :** {script['format']} · {script['estimated_duration']}")
        with col_s2:
            st.markdown(f"**Caption :**\n\n{script['caption']}")
            st.markdown(f"**Hashtags :** {' '.join(script['hashtags'])}")

        st.markdown("---")
        st.markdown("**Déroulé de la scène :**")
        st.markdown(script["scene"])

    st.divider()

    # === Génération d'image réelle (Pollinations.ai) ===
    st.subheader("🖼️ Générer l'image (Pollinations.ai — gratuit)")
    st.caption(
        "Génération directe dans l'app — aucune clé API, 100% gratuit. "
        "Coût : **5 crédits**"
    )

    if "last_prompts" not in st.session_state:
        st.info("Générez d'abord les prompts ci-dessus (1 crédit) pour débloquer la génération d'image.")
    else:
        billing_img = get_billing_summary()
        remaining_img = billing_img["credits_remaining"]

        col_model, col_seed_toggle = st.columns(2)
        with col_model:
            selected_model = st.selectbox("Modèle", list(MODELS.keys()),
                                          format_func=lambda k: MODELS[k])
        with col_seed_toggle:
            custom_seed = st.number_input("Seed (0 = aléatoire)", min_value=0,
                                          max_value=999999, value=0)

        n_variations = st.radio("Nombre de variations", [1, 2, 4], horizontal=True, index=0)

        if st.button("🎨 Générer l'image", type="primary",
                     disabled=remaining_img < CREDIT_COSTS["ai_image_generation"]):
            cost = CREDIT_COSTS["ai_image_generation"] * n_variations
            ok, msg = can_generate(cost)
            if not ok:
                st.error(msg)
            else:
                with st.spinner("Pollinations.ai génère votre image… (10–30 secondes)"):
                    img_prompt = st.session_state["last_prompts"]["image_prompt"]
                    seed_val = int(custom_seed) if custom_seed > 0 else None
                    generated_images = []

                    for i in range(n_variations):
                        img_bytes, url, used_seed = generate_image(
                            img_prompt, seed=seed_val, model=selected_model
                        )
                        if img_bytes:
                            generated_images.append((img_bytes, used_seed))
                            seed_val = None  # variations aléatoires suivantes
                        else:
                            st.error(f"Erreur variation {i+1} : {url}")

                    if generated_images:
                        consume_credits(cost, "ai_image_generation")
                        st.session_state["generated_images"] = generated_images
                        st.success(f"{len(generated_images)} image(s) générée(s) !")

        if remaining_img < CREDIT_COSTS["ai_image_generation"]:
            st.warning(f"Crédits insuffisants ({remaining_img} restant).")

        # Affichage des images générées
        if st.session_state.get("generated_images"):
            imgs = st.session_state["generated_images"]
            cols = st.columns(len(imgs))
            for i, (img_bytes, seed) in enumerate(imgs):
                with cols[i]:
                    st.image(img_bytes, caption=f"Seed : {seed}", use_column_width=True)
                    st.download_button(
                        f"Télécharger",
                        img_bytes,
                        file_name=f"personaforge_{persona.get('name','img')}_{seed}.png",
                        mime="image/png",
                        key=f"dl_img_{i}",
                    )

    st.divider()

    # === Raccourci export ===
    if "last_prompts" in st.session_state and "last_script" in st.session_state:
        st.subheader("📦 Exporter ce pack")
        st.caption(f"Coût : **{CREDIT_COSTS['export_pack']} crédits**")
        if st.button("Aller à l'export", type="secondary"):
            st.session_state["page"] = "export"
            st.rerun()


# ---------------------------------------------------------------------------
# Page : Export
# ---------------------------------------------------------------------------

def page_export():
    st.header("📦 Exporter un pack contenu")

    billing = get_billing_summary()
    remaining = billing["credits_remaining"]
    wm_required = billing["watermark_required"]

    # Persona actif
    persona = st.session_state.get("active_persona")
    if not persona:
        st.warning("Sélectionnez d'abord un persona depuis « Générer du contenu ».")
        if st.button("Aller à Générer"):
            st.session_state["page"] = "generate"
            st.rerun()
        return

    prompts = st.session_state.get("last_prompts", {})
    script = st.session_state.get("last_script", {})
    variation = st.session_state.get("last_variation", {})

    if not prompts or not script:
        st.warning("Générez d'abord des prompts et un script depuis « Générer du contenu ».")
        return

    st.markdown(f"Persona sélectionné : **{persona.get('name')}** · {persona.get('niche')}")

    if wm_required:
        st.markdown(
            '<div class="warning-box">Plan FREE — le watermark « AI generated character » '
            "est obligatoire sur tous vos exports.</div>",
            unsafe_allow_html=True,
        )

    st.divider()
    st.caption(f"Coût de l'export pack : **{CREDIT_COSTS['export_pack']} crédits** · Reste : {remaining}")

    col_md, col_json = st.columns(2)

    with col_md:
        st.markdown("#### Export Markdown (.md)")
        st.caption("Document structuré, idéal pour Notion, Obsidian, etc.")
        if st.button("Exporter en Markdown", type="primary",
                     disabled=remaining < CREDIT_COSTS["export_pack"]):
            ok, msg = consume_credits(CREDIT_COSTS["export_pack"], "export_pack")
            if ok:
                project_id = persona.get("project_id", generate_id())
                path = export_to_markdown(persona, variation, script, prompts, project_id, wm_required)
                content = path.read_text(encoding="utf-8")
                st.success(f"Export créé : `{path.name}`")
                st.download_button(
                    "Télécharger le fichier .md",
                    content,
                    file_name=path.name,
                    mime="text/markdown",
                )
            else:
                st.error(msg)

    with col_json:
        st.markdown("#### Export JSON (.json)")
        st.caption("Format structuré pour intégration future avec une API ou pipeline IA.")
        if st.button("Exporter en JSON", type="primary",
                     disabled=remaining < CREDIT_COSTS["export_pack"]):
            ok, msg = consume_credits(CREDIT_COSTS["export_pack"], "export_pack")
            if ok:
                project_id = persona.get("project_id", generate_id())
                path = export_to_json(persona, variation, script, prompts, project_id, wm_required)
                content = path.read_text(encoding="utf-8")
                st.success(f"Export créé : `{path.name}`")
                st.download_button(
                    "Télécharger le fichier .json",
                    content,
                    file_name=path.name,
                    mime="application/json",
                )
            else:
                st.error(msg)

    if remaining < CREDIT_COSTS["export_pack"]:
        st.warning(f"Crédits insuffisants ({remaining} restant). Passez à un plan supérieur.")

    st.divider()

    # Aperçu du pack
    with st.expander("Aperçu du pack avant export"):
        st.markdown(f"**Persona :** {persona.get('name')} · {persona.get('niche')}")
        if prompts:
            st.markdown("**Prompt image (extrait) :**")
            st.code(truncate_text(prompts.get("image_prompt", ""), 300), language=None)
        if script:
            st.markdown(f"**Hook :** {script.get('hook', '—')}")
            st.markdown(f"**Caption :** {truncate_text(script.get('caption', ''), 150)}")


# ---------------------------------------------------------------------------
# Page : Plans & Crédits
# ---------------------------------------------------------------------------

def page_billing():
    st.header("💳 Plans & Crédits")

    billing = get_billing_summary()
    current_plan = billing["plan"]

    # Résumé du plan actuel
    st.markdown(
        f"**Plan actuel :** {billing['plan_info']['emoji']} **{billing['plan_info']['name']}** "
        f"· {billing['credits_remaining']} crédits restants / {billing['credits_limit']} "
        f"· Renouvellement le {billing['next_reset']}"
    )

    progress = min(1.0, billing["credits_used"] / max(billing["credits_limit"], 1))
    st.progress(progress, text=f"{billing['credits_used']} utilisés / {billing['credits_limit']} total")

    st.divider()

    # Cartes des plans
    st.subheader("Choisir un plan")
    st.caption("Simulation locale — aucun paiement réel en V1. Intégration Stripe prévue en V2.")

    cols = st.columns(4)
    plan_keys = ["free", "starter", "pro", "studio"]

    for i, (col, pk) in enumerate(zip(cols, plan_keys)):
        p = PLANS[pk]
        is_current = pk == current_plan
        with col:
            st.markdown(
                f"### {p['emoji']} {p['name']}\n**{p['price']}**",
            )
            st.markdown(f"**{p['credits_per_month']}** crédits/mois")
            for feat in p["features"]:
                st.markdown(f"- {feat}")

            if is_current:
                st.success("Plan actuel")
            else:
                if pk != "free":
                    if st.button(f"Passer à {p['name']}", key=f"upgrade_{pk}", type="primary"):
                        ok, msg = upgrade_plan(pk)
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
                else:
                    if st.button("Revenir au Free", key=f"downgrade_{pk}"):
                        ok, msg = downgrade_plan(pk)
                        if ok:
                            st.info(msg)
                            st.rerun()
                        else:
                            st.error(msg)

    st.divider()

    # Tableau des coûts
    st.subheader("Coût des actions en crédits")
    data = {
        "Action": [CREDIT_LABELS[k] for k in CREDIT_COSTS],
        "Crédits": [f"{v} crédit{'s' if v > 1 else ''}" for v in CREDIT_COSTS.values()],
        "Disponible dès": ["Free", "Free", "Free", "V2 — API", "V2 — API"],
    }
    col_h1, col_h2, col_h3 = st.columns([3, 1, 2])
    col_h1.markdown("**Action**")
    col_h2.markdown("**Crédits**")
    col_h3.markdown("**Disponible**")
    for action, cost, avail in zip(data["Action"], data["Crédits"], data["Disponible dès"]):
        c1, c2, c3 = st.columns([3, 1, 2])
        c1.markdown(action)
        c2.markdown(cost)
        c3.markdown(avail)

    st.divider()

    # Historique
    st.subheader("Historique des 10 dernières actions")
    history = billing.get("history", [])
    if not history:
        st.caption("Aucune action enregistrée.")
    else:
        for entry in reversed(history):
            st.markdown(
                f"- `{format_datetime(entry.get('date',''))}` — "
                f"**{entry.get('action','?')}** "
                f"({entry.get('credits_consumed', 0)} crédit(s) · "
                f"reste : {entry.get('credits_remaining', '?')})"
            )

    st.divider()

    # Info V2
    with st.expander("Roadmap intégration paiement (V2)"):
        st.markdown(
            """
**Architecture Stripe prévue pour la V2 :**

1. `billing.py` → `upgrade_plan()` déclenche une session Stripe Checkout
2. Webhook Stripe `checkout.session.completed` → mise à jour locale du plan
3. Clé API Stripe stockée dans `.env` (jamais versionné dans Git)
4. Abonnements mensuels avec renouvellement automatique
5. Portail client Stripe pour gérer/annuler l'abonnement

En V1, tout est simulé localement — aucune donnée financière n'est collectée.
"""
        )


# ---------------------------------------------------------------------------
# Page : Paramètres
# ---------------------------------------------------------------------------

def page_settings():
    st.header("⚙️ Paramètres & Données")

    st.subheader("Informations")
    st.markdown(
        f"- **Version :** PersonaForge AI {APP_VERSION}\n"
        "- **Stockage :** local uniquement (votre machine)\n"
        "- **APIs externes :** aucune en V1\n"
        "- **Données personnelles :** aucune collecte, aucun envoi en ligne"
    )

    st.divider()

    personas = load_personas()
    projects = load_projects()
    billing = get_billing_summary()

    st.subheader("Statistiques locales")
    col1, col2, col3 = st.columns(3)
    col1.metric("Personas", len(personas))
    col2.metric("Projets", len(projects))
    col3.metric("Crédits utilisés ce mois", billing["credits_used"])

    st.divider()
    st.subheader("Règles éthiques")
    with st.expander("Voir les garde-fous intégrés"):
        st.markdown(get_safety_guidelines())

    st.divider()
    st.subheader("Gestion des données")
    st.markdown(
        "Vous pouvez supprimer un projet ou persona individuellement depuis « Mes personas »."
    )

    st.warning(
        "**Suppression totale** — Cette action supprime définitivement tous vos personas, "
        "projets, photos et exports. Elle est irréversible."
    )

    if st.button("Supprimer TOUTES mes données", type="secondary"):
        st.session_state["confirm_delete_all"] = True

    if st.session_state.get("confirm_delete_all"):
        st.error("Êtes-vous sûr(e) ? Cette action est irréversible.")
        col_yes, col_no = st.columns(2)
        if col_yes.button("Oui, tout supprimer définitivement"):
            ok = delete_all_data()
            if ok:
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.success("Toutes les données ont été supprimées.")
                st.rerun()
            else:
                st.error("Erreur lors de la suppression.")
        if col_no.button("Annuler"):
            st.session_state["confirm_delete_all"] = False
            st.rerun()

    st.divider()

    with st.expander("Guide — Comment ajouter une API en V2"):
        st.markdown(
            """
**Intégration API image (ex : Stable Diffusion, Replicate, FAL.ai) :**

1. Créer un fichier `.env` à la racine du projet :
   ```
   SD_API_KEY=sk-...
   REPLICATE_API_TOKEN=r8_...
   ```
2. Charger la clé dans `src/config.py` :
   ```python
   from dotenv import load_dotenv; load_dotenv()
   SD_API_KEY = os.getenv("SD_API_KEY")
   ```
3. Créer `src/image_generator.py` avec une fonction `generate_image(prompt, negative_prompt)`
4. Dans `app.py`, ajouter un bouton « Générer l'image (5 crédits) » qui appelle cette fonction
5. Le fichier `.env` ne doit **jamais** être versionné dans Git — ajouter au `.gitignore`

**Variables d'environnement à prévoir :**
- `SD_API_KEY` — Stable Diffusion / Replicate
- `OPENAI_API_KEY` — DALL·E (si besoin)
- `RUNWAY_API_KEY` — génération vidéo
- `STRIPE_SECRET_KEY` — paiement V2
"""
        )


# ---------------------------------------------------------------------------
# Routeur principal
# ---------------------------------------------------------------------------

def main():
    render_sidebar()

    page = st.session_state.get("page", "home")

    if page == "home":
        page_home()
    elif page == "new_project":
        page_new_project()
    elif page == "personas":
        page_personas()
    elif page == "generate":
        page_generate()
    elif page == "export":
        page_export()
    elif page == "billing":
        page_billing()
    elif page == "settings":
        page_settings()
    else:
        page_home()


if __name__ == "__main__":
    main()
