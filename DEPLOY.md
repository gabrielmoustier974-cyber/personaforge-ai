# Déploiement PersonaForge AI — Guide complet

> Ton Mac ne fait rien tourner. Tout est dans le cloud.

---

## PARTIE 1 — Web app sur internet (15 minutes)

### Étape 1 : Mettre le code sur GitHub

Ouvre le Terminal, fais **une seule fois** :

```bash
cd ~/personaforge_ai

# Initialise Git
git init
git add .
git commit -m "PersonaForge AI v1.0"

# Va sur github.com → New repository → nom : personaforge-ai → Create
# Puis copie les 2 commandes qu'GitHub te donne, genre :
git remote add origin https://github.com/TON_PSEUDO/personaforge-ai.git
git push -u origin main
```

### Étape 2 : Déployer sur Streamlit Community Cloud (gratuit)

1. Va sur **[share.streamlit.io](https://share.streamlit.io)**
2. Connecte ton compte GitHub
3. Clique **New app**
4. Sélectionne ton repo `personaforge-ai`
5. Main file : `app.py`
6. Clique **Deploy**

→ En 2 minutes ton app est en ligne à une URL genre :
`https://personaforge-ai-XXXX.streamlit.app`

**Fonctionne directement dans Safari, sur iPhone, iPad, Mac.**
Zéro installation. Zéro processus sur ton Mac.

---

## PARTIE 2 — App iOS pour l'App Store

### Ce qu'il te faut
- Un Mac (juste pour compiler — pas de processus permanent)
- Xcode (gratuit sur l'App Store Mac)
- Un compte Apple Developer (99€/an — obligatoire pour l'App Store)

### Étape 1 : Ouvrir le projet dans Xcode

```bash
open ~/personaforge_ai/PersonaForgeApp/
```

Xcode s'ouvre. Dans le projet :
- Clique sur `PersonaForgeApp` (racine)
- Signing & Capabilities → ton Apple ID
- Bundle Identifier : `com.tonnom.personaforgeai`

### Étape 2 : Tester sur ton iPhone

- Branche ton iPhone
- Sélectionne-le dans la barre du haut
- ▶️ Run

### Étape 3 : Soumettre à l'App Store

1. Product → Archive
2. Distribute App → App Store Connect
3. Va sur [appstoreconnect.apple.com](https://appstoreconnect.apple.com)
4. Crée une fiche app
5. Soumets pour review (1-3 jours)

---

## Résumé — ce qui tourne où

| Composant | Tourne sur | Coût |
|---|---|---|
| Web app | Streamlit Cloud | Gratuit |
| Génération d'images | Pollinations.ai | Gratuit |
| App iOS | Appareil de l'utilisateur | Gratuit |
| Ton Mac | Rien | — |

**Ton Mac ne fait tourner aucun serveur.**
Tu l'utilises juste pour coder et compiler (une fois).
