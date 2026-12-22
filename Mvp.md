# Mvp.md — Périmètre du MVP

## Objectif

Livrer une version minimale mais **fonctionnelle de bout en bout** : collecte réelle d'offres → stockage en base → nettoyage → API → dashboard affichant des chiffres réels. L'objectif du MVP n'est pas la perfection technique (Spark, ML) mais la preuve que le pipeline complet fonctionne, sur un sous-ensemble réaliste de données.

## Inclus dans le MVP (v1)

### 1. Collecte de données
- [ ] Scraper/collecteur **InfoJobs** pour les mots-clés : `data scientist`, `data analyst`, `data engineer`
- [ ] Stockage des données brutes dans Supabase (table `raw_jobs`)
- [ ] Au moins **500 offres réelles** collectées

### 2. ETL basique (sans Spark dans un premier temps)
- [ ] Nettoyage avec Pandas : suppression doublons, normalisation des villes, parsing des salaires (texte → min/max numérique)
- [ ] Extraction de compétences par dictionnaire/regex (liste de ~40 compétences clés : Python, SQL, Spark, AWS, Power BI, Docker, etc.)
- [ ] Insertion des données nettoyées dans les tables finales (`jobs`, `skills`, `job_skills`, `cities`)

### 3. Base de données (Supabase/PostgreSQL)
- [ ] Tables : `users`, `jobs`, `skills`, `job_skills`, `cities`, `raw_jobs`
- [ ] Schéma versionné dans `database/schema.sql`

### 4. API Flask
- [ ] `GET /api/jobs` (pagination, filtres : ville, compétence, type de poste, salaire min/max)
- [ ] `GET /api/jobs/{id}`
- [ ] `GET /api/stats` (nombre total d'offres, salaire moyen, top 5 villes)
- [ ] `GET /api/skills` (top compétences avec nombre d'occurrences)
- [ ] `GET /api/cities` (villes avec nombre d'offres)
- [ ] `POST /api/auth/register`
- [ ] `POST /api/auth/login` (retourne un JWT)

### 5. Authentification
- [ ] Inscription / connexion avec mot de passe hashé (bcrypt)
- [ ] JWT avec expiration
- [ ] Deux rôles : `user` (lecture seule du dashboard), `admin` (accès à des endpoints de gestion, ex: relancer une collecte)

### 6. Frontend (Next.js)
- [ ] Page d'accueil / dashboard avec KPIs : nombre d'offres, salaire moyen, ville n°1
- [ ] Graphique des compétences les plus demandées (barres)
- [ ] Tableau des offres avec filtres (ville, compétence) et pagination
- [ ] Page de connexion / inscription
- [ ] Appels API via Axios, validation des réponses via Zod

### 7. Conteneurisation locale
- [ ] `docker-compose.yml` lançant backend + frontend en local
- [ ] `.env.example` documentant toutes les variables nécessaires

## Explicitement exclu du MVP (reporté en v2+)

| Fonctionnalité | Version cible | Raison |
|---|---|---|
| Scraper Indeed España | v2 | Un seul scraper suffit pour valider le pipeline |
| Apache Spark (remplace Pandas pour le nettoyage à grande échelle) | v2 | Pandas suffit en dessous de ~10k lignes |
| Machine Learning (prédiction salaire/séniorité) | v2 | Nécessite un volume de données suffisant pour entraîner un modèle utile |
| Scheduler automatique (collecte périodique) | v1.1 | Collecte manuelle/à la demande suffit pour valider le MVP |
| Déploiement cloud (Render/Railway) | phase finale | Le MVP est validé en local/Docker d'abord |
| Rôles et permissions avancés | v2 | Le couple user/admin basique suffit |
| Évolution mensuelle des tendances | v2 | Nécessite plusieurs mois de données historiques |

## Critères de succès (Definition of Done du MVP)

1. Au moins 500 offres réelles, propres, en base.
2. Les 7 routes API listées répondent correctement et sont testées (Postman ou pytest).
3. Le dashboard Next.js affiche des données réelles et se met à jour si la base change.
4. Un utilisateur peut s'inscrire, se connecter, et accéder au dashboard avec son JWT.
5. La stack complète démarre avec une seule commande (`docker-compose up`).
