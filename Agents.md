# Agents.md — Coordination multi-agents

Ce fichier définit comment plusieurs agents IA (ou un seul agent travaillant séquentiellement) doivent se répartir le travail sur ce dépôt, afin d'éviter les conflits et de garder une architecture cohérente. À lire avant de commencer toute tâche si tu es un agent spécialisé.

## Principe général

Chaque agent reste **dans son périmètre** (dossiers ci-dessous) et communique avec les autres uniquement via :
- le **contrat d'API** défini dans `Docs.md` (jamais d'accès direct à la base depuis le frontend)
- le **schéma de base de données** défini dans `Docs.md`
- les cases cochées dans `Tasks.md`

Si un agent a besoin de modifier le périmètre d'un autre (ex : le Frontend Agent a besoin d'un nouveau champ dans `/api/jobs`), il doit le documenter comme une demande dans `Tasks.md`/`Docs.md` plutôt que de modifier directement le code backend, sauf si un seul agent gère l'ensemble du repo.

---

## Agent 1 — Backend / API Agent

**Périmètre** : `backend/app.py`, `backend/routes/`, `backend/models/`, `backend/auth/`

**Responsabilités**
- Exposer les routes définies dans `Docs.md` (§3)
- Garantir la cohérence du format de réponse (`data`/`meta`/`error`)
- Authentification JWT, gestion des rôles
- Tests pytest sur chaque route

**Ne touche pas à** : la logique de scraping/ETL (Agent 2), le frontend (Agent 3), les modèles ML (Agent 4).

## Agent 2 — Data Engineering Agent (collecte / ETL / Spark)

**Périmètre** : `backend/services/scraper_*.py`, `backend/etl/`, `backend/spark_jobs/`

**Responsabilités**
- Collecte des offres (InfoJobs, puis Indeed)
- Nettoyage, déduplication, extraction de compétences
- Bascule progressive Pandas → PySpark selon le volume (voir `Docs.md` §1)
- Alimenter les tables `jobs`, `skills`, `job_skills`, `cities` en respectant le schéma défini dans `Docs.md` (§2) — ne jamais modifier le schéma sans le documenter

**Ne touche pas à** : les routes API (Agent 1), le frontend (Agent 3).

## Agent 3 — Frontend Agent (Next.js)

**Périmètre** : `frontend/`

**Responsabilités**
- Construire le dashboard, la liste d'offres, les pages auth
- Consommer l'API **uniquement** via le client Axios (`lib/axios.ts`) et valider chaque réponse avec un schéma Zod (`lib/schemas/`)
- Ne jamais coder en dur une URL d'API : tout passe par `NEXT_PUBLIC_API_URL`
- Si un champ manque dans une réponse API, le signaler dans `Tasks.md` plutôt que de le deviner côté frontend

**Ne touche pas à** : le backend Flask, les jobs Spark, les modèles ML.

## Agent 4 — Machine Learning Agent

**Périmètre** : `backend/ml/`

**Responsabilités**
- Entraîner les modèles (salaire, catégorie, séniorité) à partir des données déjà nettoyées par l'Agent 2 (table `jobs`)
- Sauvegarder les modèles entraînés et leurs métriques
- Exposer une fonction `predict()` consommée par une route dédiée que l'Agent 1 branchera sur `/api/predict`

**Ne touche pas à** : le scraping/ETL, les routes Flask elles-mêmes (livre une fonction, pas une route).

## Agent 5 — DevOps / Déploiement Agent

**Périmètre** : `docker/`, `docker-compose.yml`, configuration de déploiement (Render/Railway), scheduler de production

**Responsabilités**
- Conteneuriser backend et frontend séparément
- S'assurer que `docker-compose up` lance une stack fonctionnelle en local
- Configurer les variables d'environnement de production
- Mettre en place le scheduler automatique pour la collecte périodique (Phase 12 de `Tasks.md`)

**Ne touche pas à** : la logique applicative (backend/frontend/ML), seulement son packaging et son exécution.

---

## Règles communes à tous les agents

1. **Avant de coder** : lire `Mvp.md` pour vérifier que la tâche est bien dans le périmètre de la version en cours, et `Tasks.md` pour le détail de la tâche.
2. **Après avoir codé** : cocher la tâche dans `Tasks.md`, mettre à jour `Docs.md` si le contrat d'API ou le schéma DB a changé.
3. **Tests** : aucune tâche n'est terminée sans test (unitaire minimum) quand c'est applicable.
4. **Secrets** : jamais de clé/API key/token en dur, toujours via `.env` (voir `Docs.md` §4).
5. **Conflits inter-agents** : en cas de désaccord sur un format de donnée (ex : nom d'un champ JSON), le contrat défini dans `Docs.md` fait foi — il doit être mis à jour en premier, puis le code suit.
6. **Un seul agent ?** Si un seul agent (ex : Claude Code) gère tout le projet, il endosse ces 5 rôles séquentiellement, dans l'ordre des phases de `Tasks.md`, mais garde la même discipline de séparation des responsabilités dans le code (pas de logique métier dans les routes, pas d'appel direct à la DB depuis le frontend, etc.).
