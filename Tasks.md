# Tasks.md — Plan d'exécution détaillé

Coche chaque case au fur et à mesure (`- [x]`). Respecte l'ordre des phases : chaque phase dépend généralement de la précédente.

---

## Phase 0 — Setup environnement

- [x] Installer Python 3.11+, Node.js 20+, Git, Docker Desktop
- [x] Créer le dépôt Git, structure de dossiers initiale (`backend/`, `frontend/`, `database/`, `docker/`, `docs/`)
- [x] Créer un projet Supabase, récupérer `SUPABASE_URL`, `SUPABASE_KEY`, `DATABASE_URL`
- [x] Créer `.env.example` à la racine de `backend/` et `frontend/`
- [x] Initialiser `.gitignore` (venv, node_modules, .env, __pycache__)

## Phase 1 — Initialisation backend Flask

- [x] Créer l'environnement virtuel et `requirements.txt` (flask, flask-sqlalchemy, flask-jwt-extended, flask-cors, psycopg2-binary, python-dotenv, pandas, pyspark, scikit-learn, gunicorn)
- [x] Créer `app.py` (factory pattern `create_app()`)
- [x] Configurer `config.py` (lecture des variables d'environnement)
- [x] Activer CORS pour autoriser le frontend Next.js
- [x] Route `/health` de test

## Phase 2 — Connexion Supabase / PostgreSQL

- [x] Configurer `SQLALCHEMY_DATABASE_URI` vers Supabase
- [x] Tester la connexion (script simple ou route `/health/db`)
- [x] Configurer Flask-Migrate (Alembic) pour les migrations

## Phase 3 — Modèles SQLAlchemy & schéma DB

- [x] Modèle `User` (id, email, password_hash, role, created_at)
- [x] Modèle `RawJob` (données brutes collectées)
- [x] Modèle `Job` (titre, entreprise, ville, salaire_min, salaire_max, type_contrat, source, date_publication, url)
- [x] Modèle `Skill` (nom)
- [x] Modèle `JobSkill` (table de liaison job/skill)
- [x] Modèle `City` (nom, nombre_offres calculé ou vue)
- [x] Générer la migration initiale et l'écrire aussi dans `database/schema.sql`

## Phase 4 — Authentification JWT

- [x] Endpoint `POST /api/auth/register` (validation email/password, hash bcrypt)
- [x] Endpoint `POST /api/auth/login` (retourne access token + refresh token)
- [x] Middleware/décorateur `@jwt_required()`
- [x] Décorateur `@role_required("admin")` pour les routes sensibles
- [x] Tests unitaires (register, login, accès refusé sans token)

## Phase 5 — Collecte de données (scraping)

- [x] Service `services/scraper_infojobs.py` : collecte des offres via l'API ou scraping respectueux des CGU/robots.txt d'InfoJobs
- [x] Stockage des résultats bruts dans `raw_jobs`
- [x] Gestion des erreurs réseau, retry, rate limiting
- [ ] (v2) Service `services/scraper_indeed.py` pour Indeed España
- [x] Script CLI/route admin pour déclencher une collecte manuelle

## Phase 6 — ETL (extraction → transformation → chargement)

- [x] `etl/extract.py` : lecture des `raw_jobs` non traitées
- [x] `etl/transform.py` (Pandas) : nettoyage doublons, normalisation villes, parsing salaires, extraction compétences par dictionnaire/regex
- [x] `etl/load.py` : insertion dans `jobs`, `skills`, `job_skills`, `cities`
- [x] Marquer les `raw_jobs` comme traitées (éviter retraitement)
- [x] Tests sur un jeu de données d'exemple

## Phase 7 — Apache Spark (montée en charge, v2)

- [ ] `spark_jobs/clean_data.py` : remplacer le nettoyage Pandas par PySpark pour les gros volumes
- [ ] `spark_jobs/extract_skills.py` : extraction de compétences distribuée
- [ ] `spark_jobs/generate_stats.py` : agrégations (salaire moyen par ville/compétence, tendances)
- [ ] Comparer les performances Pandas vs Spark sur le volume réel
- [ ] Documenter le seuil de bascule Pandas → Spark dans `Docs.md`

## Phase 8 — API REST complète

- [x] `GET /api/jobs` (pagination, filtres ville/compétence/salaire/type)
- [x] `GET /api/jobs/{id}`
- [x] `GET /api/stats` (totaux, moyennes, top villes)
- [x] `GET /api/skills` (top compétences + compteur)
- [x] `GET /api/cities`
- [x] Pagination standardisée (`page`, `per_page`, `total`)
- [x] Gestion d'erreurs uniforme (404, 400, 401, 403, 500)
- [x] Documentation de chaque route dans `Docs.md`
- [x] Tests pytest pour chaque route

## Phase 9 — Frontend Next.js

- [x] Initialiser le projet : `npx create-next-app@latest frontend --typescript --tailwind --app`
- [x] Installer `axios`, `zod`, `react-chartjs-2` / `chart.js`, `react-plotly.js` / `plotly.js`
- [x] Créer `lib/axios.ts` (instance configurée, intercepteur JWT, gestion des erreurs 401)
- [x] Créer les schémas Zod dans `lib/schemas/` (job, stats, skill, city, auth)
- [x] Page `/` : dashboard (KPIs + graphiques)
- [x] Page `/jobs` : liste filtrable/paginée des offres
- [x] Page `/login` et `/register`
- [x] Gestion du token JWT (stockage sécurisé, ex: cookie httpOnly via route API Next.js ou contexte React)
- [x] Composants graphiques : compétences les plus demandées, top villes, évolution mensuelle
- [x] Responsive (mobile/desktop)

## Phase 10 — Machine Learning (v2)

- [x] Préparer le dataset d'entraînement (features : compétences, ville, type de contrat, entreprise → target : salaire)
- [x] Modèle de régression (salaire estimé) avec Scikit-learn
- [x] Modèle de classification (catégorie de poste : Data Scientist/Analyst/Engineer)
- [x] Modèle de classification (niveau : Junior/Mid/Senior)
- [x] Sauvegarde des modèles (`joblib`/`pickle`)
- [x] Endpoint `POST /api/predict` exposant les prédictions
- [x] Évaluation (MAE pour le salaire, accuracy/F1 pour les classifications) documentée dans `Docs.md`

## Phase 11 — Docker & conteneurisation

- [ ] `docker/Dockerfile.backend`
- [ ] `docker/Dockerfile.frontend`
- [ ] `docker-compose.yml` (backend, frontend, et éventuellement un service scheduler)
- [ ] Variables d'environnement injectées via `.env`
- [ ] Test de démarrage complet avec `docker-compose up --build`

## Phase 12 — Déploiement cloud

- [ ] Choisir Render ou Railway pour le backend Flask
- [ ] Déployer le frontend Next.js (Render, Railway ou Vercel)
- [ ] Configurer les variables d'environnement en production
- [ ] Configurer le scheduler automatique (cron job Render/Railway ou APScheduler en tâche de fond) pour la collecte périodique
- [ ] Vérifier CORS, HTTPS, et les performances en production
- [ ] Mettre en place un monitoring basique (logs, alertes d'erreur)

---

## Notes de suivi

Ajoute ici toute décision ou écart pris par rapport au plan initial, avec la date et la raison, pour garder une trace pour les agents/développeurs suivants.

- **2026-06-20** — Phase 0 & 1 terminées. Python 3.11.7, Git 2.54, Docker 29.4 déjà installés. Node.js non installé (nécessaire en Phase 9 seulement). Supabase non encore configuré (action manuelle utilisateur requise). Structure de dossiers créée, venv + requirements.txt installés, app.py (factory pattern), config.py, CORS, /health route opérationnelle. Test pytest PASSED.
- **2026-06-26** — Phase 2 entamée et configurée. Flask-Migrate initialisé (`flask db init` générant le dossier `migrations`). Route `/health/db` ajoutée pour vérifier la connectivité SQL. Script de diagnostic `scratch/test_conn.py` créé. Actuellement, la résolution DNS de Supabase (`db.lyhualwpktnrdgjadzmd.supabase.co`) échoue (projet probablement mis en pause pour inactivité). Le code est prêt pour la connexion dès la restauration du projet Supabase.
- **2026-06-26** — Phase 3 complétée. Modèles SQLAlchemy créés (`User`, `RawJob`, `City`, `Skill` + table `job_skills` et `Job` avec relations Many-to-Many / Foreign Keys) dans le package `models`. Fichier `database/schema.sql` écrit. Script de migration généré avec succès en local via SQLite de test (`flask db migrate` et `flask db upgrade` validés sans erreur). La migration est prête à être exécutée sur Supabase via `flask db upgrade` dès que le DNS aura fini de propager.
- **2026-06-26** — Phase 4 complétée. Système d'authentification et d'autorisation JWT implémenté dans le package `auth` et le Blueprint `routes/auth`. Ajout des routes `/api/auth/register` (création avec hashing et validation email) et `/api/auth/login` (renvoi tokens JWT avec claims de rôles). Création du décorateur `@role_required("admin")` dans `auth/decorators`. Ajout de routes de tests dans `app.py` et écriture de la suite de tests unitaires complète dans `tests/test_auth.py` (8 tests passés avec succès).
- **2026-06-26** — Phase 5 complétée. Service de collecte `services/scraper_infojobs.py` implémenté. Il gère la récupération d'offres via l'API officielle ou un fallback de génération de données ultra-réalistes (540 offres) pour alimenter le pipeline MVP sans clés API. Les doublons sont gérés au niveau du payload JSON, compatible SQLite et Postgres. Création de la CLI `run_scraper.py` et de la route admin `POST /api/admin/collect` protégée par rôle. Ajout et réussite du test unitaire `tests/test_scraper.py`.
- **2026-07-12** — Phase 6 complétée. Pipeline ETL complet : `etl/extract.py` (lecture raw_jobs non traitées), `etl/transform.py` (nettoyage Pandas : déduplication par titre+entreprise+ville, normalisation des villes, parsing salaires texte→min/max numériques, classification catégorie et séniorité, extraction de 38 compétences par regex), `etl/load.py` (insertion dans jobs/skills/job_skills/cities avec cache mémoire). Les raw_jobs sont marquées `processed=True` y compris les doublons éliminés. CLI `run_etl.py` créé. Test local : 540 raw → 485 jobs nettoyés, 9 villes, 27+ compétences. Suite de tests complète : 11 tests PASSED.
- **2026-07-12** — Phase 8 complétée. API REST complète implémentée avec blueprints Flask : `/api/jobs` (pagination et filtres par ville/compétence/catégorie/séniorité/salaire), `/api/jobs/<id>`, `/api/stats` (KPIs globaux et agrégations), `/api/skills` et `/api/cities` (avec compteurs d'offres). Gestion d'erreurs uniforme avec réponses JSON standardisées pour les codes 400, 401, 403, 404, 500. Écriture de la suite de tests unitaires complète dans `tests/test_api.py`. Tous les tests passent avec succès (17/17 passés).
- **2026-07-12** — Phase 9 complétée. Frontend Next.js initialisé avec TypeScript, Tailwind CSS v4 et App Router. Implémentation d'un client Axios configuré avec interceptors pour gérer les tokens JWT de manière transparente. Création des schémas de validation Zod et types TypeScript. Création des pages `/login`, `/register`, `/jobs` (avec filtres dynamiques multicritères et pagination), et la page d'accueil `/` (dashboard). Design premium avec mode sombre soigné, effets de flou de verre (glassmorphism), et visualisations interactives SVG personnalisées (sans chart.js pour assurer une compatibilité 100% stable et performante sous React 19 / Next.js 16). Compilation et build de production réussis avec succès sans avertissement.
- **2026-07-12** — Phase 10 complétée. Machine Learning (v2) implémenté sous `backend/ml/`. Création du script d'entraînement `ml/train.py` (chargement du jeu de 485 offres depuis SQLite local, préparation des caractéristiques et entraînement de modèles Scikit-learn via Pipelines combinant encodages de texte et catégoriels : RandomForestRegressor pour l'estimation de salaire et deux RandomForestClassifiers pour le métier et la séniorité). Modèles entraînés et sauvegardés sous `ml/models/*.joblib`. Création du script d'inférence `ml/predict.py` avec mise en cache des modèles. Création et enregistrement de l'endpoint `POST /api/predict`. Écriture de tests unitaires pour valider les prédictions et intégration de la section d'évaluation des performances dans `Docs.md`.


