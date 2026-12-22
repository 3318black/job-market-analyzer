# Claude.md — Instructions pour l'agent IA

Ce fichier donne à Claude (ou tout agent IA codeur) le contexte nécessaire pour développer ce projet de façon autonome et cohérente. À lire en entier avant toute intervention.

## 1. Contexte du projet

**Job Market Analyzer** est une plateforme qui collecte automatiquement des offres d'emploi Data Science / Data Analyst / Data Engineer (et autres profils data) en Espagne, les stocke, les nettoie, en extrait les compétences demandées, puis affiche des statistiques et tendances de marché (salaires, villes, compétences, évolution mensuelle) sur un dashboard web. Une couche Machine Learning prédit le salaire estimé et le niveau de séniorité d'une offre.

Fichiers de référence à consulter systématiquement :
- `Mvp.md` — périmètre exact de ce qui doit être livré en v1
- `Tasks.md` — plan d'exécution détaillé, phase par phase, à cocher au fur et à mesure
- `Docs.md` — documentation technique : schéma de base de données, contrat d'API, variables d'environnement
- `Agents.md` — répartition des responsabilités si plusieurs agents IA travaillent en parallèle sur le repo

## 2. Stack technique (source de vérité)

| Domaine | Choix |
|---|---|
| Backend | Flask (Python), SQLAlchemy ORM, JWT (flask-jwt-extended) |
| Base de données | Supabase (PostgreSQL managé) |
| Big Data | Apache Spark (PySpark), Pandas |
| Data Engineering | ETL Python custom, scheduler (APScheduler) |
| Frontend | **Next.js 14+ (App Router, TypeScript)**, Tailwind CSS, **Axios**, **Zod** |
| Visualisation | Plotly (`react-plotly.js`), Chart.js (`react-chartjs-2`) |
| Machine Learning | Scikit-learn |
| Conteneurisation | Docker, docker-compose |
| Déploiement | Render ou Railway |

> Le frontend a été migré de HTML/CSS/Bootstrap/JS vanilla vers **Next.js**. Axios sert de client HTTP unique (instance configurée avec intercepteurs JWT). Zod valide systématiquement les réponses API côté client et les formulaires (login, register, filtres) avant tout traitement.

## 3. Rôle attendu de l'agent

- Travailler **phase par phase** en suivant strictement l'ordre de `Tasks.md`.
- Avant de coder une phase : relire la section correspondante dans `Tasks.md` et `Docs.md`.
- Après une phase terminée : cocher les cases dans `Tasks.md`, mettre à jour `Docs.md` si une route API ou une table a été ajoutée/modifiée.
- Ne jamais sauter une phase de tests.
- Committer de façon atomique, un commit = une tâche cochée, avec un message clair (`feat(api): add /api/jobs route`, `feat(etl): clean raw job data with pandas`, etc.).
- Ne jamais committer de secrets (`.env`, clés API, tokens Supabase) — toujours via `.env.example` et variables d'environnement.

## 4. Conventions de code

### Backend (Python/Flask)
- PEP8, type hints obligatoires sur les fonctions publiques, docstrings courtes.
- Architecture en couches : `routes/` (contrôleurs légers, validation des entrées) → `services/` (logique métier) → `models/` (SQLAlchemy).
- Toute route protégée utilise un décorateur JWT (`@jwt_required()`), avec vérification de rôle (`@role_required("admin")`) quand nécessaire.
- Réponses API au format JSON cohérent : `{ "data": ..., "meta": ... }` pour les succès, `{ "error": { "code": ..., "message": ... } }` pour les erreurs.

### Frontend (Next.js/TypeScript)
- TypeScript strict (`strict: true` dans `tsconfig.json`).
- Composants fonctionnels uniquement, Server Components par défaut, `"use client"` seulement quand interactivité nécessaire (formulaires, graphiques interactifs).
- Un client Axios unique dans `lib/axios.ts`, avec intercepteur ajoutant le header `Authorization: Bearer <token>`.
- Un schéma Zod par ressource API dans `lib/schemas/` (ex: `job.schema.ts`, `stats.schema.ts`), utilisé pour parser/valider toute réponse API avant de la passer aux composants.
- Pas de `any` — typer via les types inférés des schémas Zod (`z.infer<typeof jobSchema>`).

### Spark / ETL
- Tout job Spark dans `spark_jobs/` doit être idempotent (relançable sans dupliquer les données).
- Logger les volumes traités (nombre d'offres lues, nettoyées, rejetées) à chaque étape.

## 5. Commandes utiles

**Backend**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
flask run --debug
pytest tests/ -v
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
npm run build
npm run lint
```

**Docker (stack complète)**
```bash
docker-compose up --build
```

## 6. Définition de "terminé" pour une tâche

Une tâche n'est considérée terminée que si :
1. Le code fonctionne en local (testé manuellement ou via script).
2. Les tests associés (s'il y en a) passent.
3. La documentation (`Docs.md`) est à jour si l'API/le schéma a changé.
4. La case correspondante est cochée dans `Tasks.md`.
