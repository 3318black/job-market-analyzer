# Job Market Analyzer — observatoire des offres d'emploi data

Une chaîne complète, de la collecte d'offres d'emploi jusqu'au tableau de bord : collecte, stockage brut, nettoyage, API, modèles de prédiction et interface web. Le périmètre visé : les postes de data scientist, data analyst et data engineer en Espagne, publiés sur InfoJobs.

> **Données de démonstration.** L'accès à l'API InfoJobs n'a pas abouti : le collecteur bascule alors sur des offres générées aléatoirement, pour que le reste de la chaîne ait de quoi travailler. Les 540 offres de la base locale sont toutes de ce type (identifiants `mock-ij-…`). Les modèles de prédiction ont donc été entraînés sur des données aléatoires : leurs scores ne disent rien du marché réel. Seule la chaîne technique est à évaluer ici.

## Ce que fait le projet

```
InfoJobs (API)  →  collecteur  →  raw_jobs (JSON brut conservé)
                                        │
                              ETL Pandas : nettoyage, villes,
                              salaires, extraction des compétences
                                        │
                          jobs · skills · job_skills · cities
                                        │
                                API Flask (/api/...)
                                        │
                     Frontend Next.js (Axios + Zod) · tableau de bord
```

- **Collecte** (`backend/services/scraper_infojobs.py`) : appel authentifié à l'API InfoJobs pour trois mots-clés, avec nouvelles tentatives, et repli sur des offres générées si l'API ne répond pas.
- **ETL** (`backend/etl/`) : extraction depuis `raw_jobs`, normalisation des villes et des salaires, extraction des compétences, chargement dans le schéma relationnel.
- **API Flask** (`backend/routes/`) : offres, statistiques, compétences, villes, prédiction, déclenchement de collecte réservé aux administrateurs. Authentification JWT avec rôles `user` et `admin`.
- **Machine learning** (`backend/ml/`) : trois pipelines scikit-learn (`RandomForest`, TF-IDF sur l'intitulé) qui prédisent le salaire, la catégorie et la séniorité d'une offre.
- **Frontend** (`frontend/`) : Next.js, App Router, TypeScript. Tableau de bord, liste des offres, inscription et connexion.

## Stack

Python · Flask · SQLAlchemy · Alembic · PostgreSQL (Supabase) · Pandas · scikit-learn · JWT · pytest · Next.js · TypeScript · Zod

## Lancer le projet

```bash
# Backend
cd backend
python -m venv .venv && .venv\Scripts\activate      # Windows
pip install -r requirements.txt
copy .env.example .env                              # puis renseigner les valeurs
flask db upgrade
python run_scraper.py      # collecte (ou génération de démonstration)
python run_etl.py          # nettoyage et chargement
flask run

# Frontend
cd frontend
npm install
npm run dev
```

## Tests

```bash
cd backend
python -m pytest
```

18 tests (santé de l'API, authentification, ETL, collecteur, routes) : tous verts au 22 décembre 2026.

## État d'avancement

Fait : collecte, ETL, schéma et migrations, API et authentification, modèles, frontend, tests.

Pas encore fait (détail dans [`Tasks.md`](Tasks.md)) :
- un accès fonctionnel à l'API InfoJobs, et donc des données réelles ;
- le passage du nettoyage à PySpark pour les gros volumes (`backend/spark_jobs/` est vide) ;
- les fichiers Docker sont des brouillons, jamais testés avec `docker-compose up` ;
- le déploiement et la collecte planifiée.

La documentation technique complète est dans [`Docs.md`](Docs.md), le périmètre du MVP dans [`Mvp.md`](Mvp.md).
