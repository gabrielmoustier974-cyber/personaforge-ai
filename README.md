# 🎭 PersonaForge AI — v1.0

> Crée des personnages fictifs et génère du contenu TikTok / Reels.
> **Usage éthique uniquement — personnages fictifs, consentement requis.**

---

## 1. Installation

### Prérequis
- macOS (compatible Apple Silicon & Intel)
- Python 3.11 ou supérieur

### Étapes

```bash
# 1. Cloner / décompresser le projet
cd ~/personaforge_ai

# 2. Créer un environnement virtuel
python3 -m venv .venv
source .venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt
```

---

## 2. Lancement

```bash
# Depuis le dossier du projet, avec le venv activé
streamlit run app.py
```

L'application s'ouvre automatiquement sur [http://localhost:8501](http://localhost:8501).

---

## 3. Utilisation

### Workflow recommandé

1. **Tableau de bord** → vérifiez vos crédits et lisez les règles éthiques
2. **Nouveau projet** → cochez le consentement, importez votre photo, créez le persona
3. **Générer du contenu** → sélectionnez les variations (cheveux, tenue, décor…)
4. **Générer les prompts** (1 crédit) → prompt image, vidéo, négatif, cohérence
5. **Générer le script** (1 crédit) → hook, texte écran, scène, caption, hashtags
6. **Exporter** (2 crédits) → Markdown ou JSON à télécharger

### Personas d'exemple

Deux personas prêts à l'emploi sont disponibles sur le tableau de bord :
- **Axelle** — fitness / lifestyle premium, brune, 26 ans
- **Lola** — mode / lifestyle, blonde, 23 ans

---

## 4. Limites éthiques

PersonaForge AI est conçu pour créer **uniquement** :

- Des personnages **entièrement fictifs**
- Des avatars basés sur une photo dont l'utilisateur **possède les droits** ou a le **consentement explicite**

### Ce qui est interdit

| Interdit | Raison |
|---|---|
| Deepfake non consenti | Atteinte à la vie privée et à la dignité |
| Usurpation d'identité | Infraction pénale |
| Copie de célébrité/influenceur | Violation du droit à l'image |
| Contenu sexualisé non consenti | Infraction pénale grave |
| Musique / marques sans licence | Violation du droit d'auteur |

### Garde-fous intégrés

- Case de consentement obligatoire avant tout traitement
- Détection de noms de personnalités publiques connues
- Détection de mots-clés à risque
- Watermark "AI generated character" obligatoire en plan Free
- Stockage 100% local — aucune donnée envoyée en ligne
- Bouton "Supprimer toutes mes données" dans les paramètres

---

## 5. Structure du projet

```
personaforge_ai/
├── app.py                  # Interface Streamlit principale
├── data/
│   ├── personas.json       # Personas sauvegardés
│   ├── projects.json       # Historique des projets
│   ├── billing.json        # Plan et crédits de l'utilisateur
│   └── uploads/            # Photos de référence (locales uniquement)
├── exports/                # Exports Markdown et JSON générés
├── src/
│   ├── config.py           # Constantes, plans, coûts
│   ├── safety.py           # Garde-fous éthiques et légaux
│   ├── storage.py          # Lecture/écriture JSON, gestion des fichiers
│   ├── billing.py          # Système freemium — crédits, plans, upgrade
│   ├── prompt_generator.py # Génération des prompts image/vidéo
│   ├── script_generator.py # Génération des scripts TikTok/Reels
│   ├── export_manager.py   # Export Markdown et JSON
│   └── utils.py            # Utilitaires image, texte, formatage
├── requirements.txt
└── README.md
```

---

## 6. Comment ajouter une API en V2

### Génération d'image (Stable Diffusion / Replicate / FAL.ai)

1. Créer un fichier `.env` à la racine (**jamais versionné**) :
   ```
   REPLICATE_API_TOKEN=r8_xxxxxx
   FAL_API_KEY=fal-xxxxxx
   ```
2. Charger dans `src/config.py` :
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   REPLICATE_TOKEN = os.getenv("REPLICATE_API_TOKEN")
   ```
3. Créer `src/image_generator.py` avec une fonction `generate_image(prompt, negative_prompt) -> bytes`
4. Appeler cette fonction dans `app.py` (coût : 5 crédits)

### Paiement Stripe (V2)

1. Créer un compte Stripe et obtenir les clés API
2. Ajouter `STRIPE_SECRET_KEY` et `STRIPE_WEBHOOK_SECRET` dans `.env`
3. Modifier `billing.py` → `upgrade_plan()` pour créer une session Stripe Checkout
4. Créer un endpoint webhook pour traiter `checkout.session.completed`

---

## 7. Sauvegarder et exporter

- **Personas** → sauvegardés automatiquement dans `data/personas.json`
- **Projets** → historique dans `data/projects.json`
- **Photos** → stockées dans `data/uploads/` (format `{project_id}.jpg`)
- **Exports** → fichiers `.md` et `.json` dans `exports/`

Pour sauvegarder tout votre travail :
```bash
# Copier le dossier complet sur un disque externe ou cloud
cp -r ~/personaforge_ai /Volumes/MonDisque/backup_personaforge/
```

---

## 8. Supprimer les données

### Supprimer un persona
→ Page **Mes personas** → Bouton **Supprimer** sur le persona concerné

### Supprimer toutes les données (droit à l'oubli)
→ Page **Paramètres** → **Supprimer TOUTES mes données** → Confirmer

Cette action supprime :
- Tous les personas et projets
- Toutes les photos de référence
- Tous les exports
- L'historique de facturation

---

## Analyse des 25 risques — Solutions intégrées

| # | Risque | Solution |
|---|---|---|
| 1 | Photo sans consentement | Case obligatoire + blocage si non cochée |
| 2 | Usurpation d'identité | Avertissement légal + détection de noms |
| 3 | Face swap non consenti | Mode fictif recommandé par défaut |
| 4 | Célébrités copiées | Liste de 100+ personnalités détectées |
| 5 | Stockage photos sensibles | Local uniquement, chiffrement V2 |
| 6 | Suppression des données | Bouton droit à l'oubli dans Paramètres |
| 7 | JSON corrompu | Backup automatique + valeur par défaut |
| 8 | Fichiers manquants | `ensure_directories()` à chaque démarrage |
| 9 | Mauvais format d'image | Validation format + message explicite |
| 10 | Image trop lourde | Limite 10 MB avec message clair |
| 11 | Prompt trop vague | Templates structurés avec tous les champs |
| 12 | Personnage incohérent | Prompt de cohérence dédié |
| 13 | Variation trop éloignée | Ancrage sur la description physique |
| 14 | Contenu trompeur | Watermark obligatoire en plan Free |
| 15 | Copyright musique/marques | Disclaimer dans tous les exports |
| 16 | Coûts futurs des APIs | Architecture freemium avec crédits |
| 17 | Sécurité clés API V2 | `.env` + dotenv, jamais versionné |
| 18 | Bugs macOS | Python standard lib, pas de dépendances système |
| 19 | Installation Python | Instructions venv dans README |
| 20 | Interface trop complexe | Streamlit, navigation par boutons |
| 21 | Export TikTok/Reels | Format 9:16 dans tous les prompts |
| 22 | Confidentialité | 0 donnée en ligne en V1 |
| 23 | Modération contenu | `detect_risky_keywords()` + blocage |
| 24 | Scalabilité V2/V3 | Architecture modulaire en `src/` |
| 25 | Maintenance du code | Fichiers séparés, commentaires clairs |

---

*PersonaForge AI — Usage éthique et légal uniquement.*
*AI generated characters — Not affiliated with any real individual.*
