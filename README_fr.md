# CSEE Search

[🇬🇧 English version](README.md)

Plateforme d'auto-formation et de capitalisation du savoir pour la Compagnie des Signaux. Elle permet aux équipes de rechercher et d'alimenter un glossaire de définitions techniques (avec leurs références IN / PT / Principes et leurs dossiers d'images), et de se former en autonomie via des modules d'apprentissage avec devoirs et suivi de progression.

## Fonctionnalités

- **Définitions** : recherche par terme ou mot-clé, vue détaillée (mots-clés, références IN / PT / Principes, images), création / modification / suppression pour les utilisateurs autorisés.
- **Modules d'apprentissage** : modules avec fichiers (téléchargement protégé et affichage dans le navigateur), prérequis et ciblage par métier.
- **Devoirs et progression** : les utilisateurs soumettent des devoirs par module ; leur progression est suivie module par module.
- **Authentification** : connexion par cookie JWT HttpOnly, vérification d'email, réinitialisation du mot de passe par email.
- **Rôles** : `utilisateur`, `contributeur`, `admin`.
- **Espace admin** : gestion des utilisateurs et des rôles, des métiers, des modules, et validation des travaux soumis.

## Stack technique

| Partie   | Technologies |
|----------|--------------|
| Backend  | Python, FastAPI, SQLAlchemy, PostgreSQL, JWT (python-jose), bcrypt / passlib |
| Frontend | React 19, TypeScript, Vite, React Router 7, Tailwind CSS 4 + DaisyUI, Axios, Framer Motion |
| Emails   | SMTP Gmail ou API Brevo |

## Structure du projet

```
CSEE-Search/
├── backend/
│   ├── app/
│   │   ├── main.py          # point d'entrée FastAPI (celui à utiliser)
│   │   ├── api/             # routeurs (auth, definitions, images, modules, progress, assignments, metiers, users) + dépendances d'auth
│   │   ├── crud/            # logique d'accès à la base
│   │   └── db/              # moteur, tables (models.py), schémas Pydantic
│   ├── src/                 # données servies par l'API (ignoré par git) : Images, Learning, IN, PT, Principes
│   ├── utils/               # emails, tokens, utilitaires
│   └── requirements.txt
├── frontend/                # application React (pages dans src/features, état partagé dans src/context)
└── db_backup.sql            # dump PostgreSQL (schéma + données)
```

> `backend/app/app.py` est une ancienne version de l'API en un seul fichier. L'application se lance depuis `app/main.py`.

## Démarrage

### Prérequis

- Python 3.11+
- Node.js 20+ et npm
- PostgreSQL 17 (le dump a été fait avec la 17.5)

### 1. Base de données

```bash
createdb csee_db
psql -d csee_db -f db_backup.sql
```

### 2. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows  (Linux/macOS : source venv/bin/activate)
pip install -r requirements.txt
```

Créer `backend/.env` (ignoré par git) :

```env
DATABASE_URL=postgresql://user:password@localhost/csee_db
IMAGE_ROOT=src/Images
LEARNING_MODULES_ROOT=src/Learning

JWT_SECRET=a-changer
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

FRONTEND_URL=http://localhost:5173
APP_NAME=CSEE Search

# Emails : SMTP Gmail et/ou Brevo
EMAIL=vous@example.com
EMAIL_PASSWORD=mot-de-passe-application
BREVO_API_KEY=
```

Lancer depuis le dossier `backend/` :

```bash
uvicorn app.main:app --reload
```

L'API est disponible sur http://localhost:8000 et la documentation interactive sur http://localhost:8000/docs.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

L'application est disponible sur http://localhost:5173. L'URL de l'API est écrite en dur dans [frontend/src/services/apiClient.tsx](frontend/src/services/apiClient.tsx) (`http://localhost:8000`) ; à modifier pour un autre environnement.

Autres scripts : `npm run build`, `npm run lint`, `npm run preview`.

## Lancement avec Docker (alternative)

`compose.yml` démarre PostgreSQL, l'API et le frontend. Il faut un `.env` à la racine (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `ALLOWED_ORIGINS`) et un `backend/.env`.

```bash
docker compose --profile dev up --build    # frontend :5173, API :8000 (/docs, /healthz)
docker compose --profile prod up --build -d # nginx sert le SPA compilé sur :80
```

## Aperçu de l'API

| Préfixe | Rôle |
|---------|------|
| `/auth` | `login`, `me`, `logout` |
| `/users` | inscription, vérification d'email, réinitialisation du mot de passe, changement de rôle / métier (admin), progression |
| `/definitions` | CRUD des définitions et de leurs références, images |
| `/modules` | CRUD des modules, prérequis, métiers, fichiers |
| `/modules/{id}/assignments` | soumission et correction des devoirs |
| `/metiers` | lister / créer / supprimer les métiers |

La liste complète et à jour est dans le Swagger (`/docs`).

## Remarques

- `backend/src/`, `.env` et les fichiers `*.sql` sont ignorés par git : les dossiers de données et les valeurs du `.env` doivent être transmis séparément.
- Le cookie d'authentification est posé avec `secure=False` et le CORS autorise toutes les origines : à durcir avant toute mise en production.
