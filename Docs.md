# Docs.md — Documentation technique

## 1. Architecture générale

```
job-market-analyzer/
├── backend/
│   ├── app.py                  # Factory Flask, point d'entrée
│   ├── config.py                # Variables d'environnement
│   ├── routes/                  # Contrôleurs (jobs, stats, skills, cities, auth)
│   ├── models/                  # Modèles SQLAlchemy
│   ├── services/                # Logique métier (scraping, extraction compétences)
│   ├── auth/                    # JWT, décorateurs de rôle
│   ├── spark_jobs/               # Jobs PySpark (nettoyage, stats à l'échelle)
│   ├── etl/                     # Pipeline extract/transform/load + scheduler
│   ├── ml/                      # Entraînement et prédiction (Scikit-learn)
│   └── tests/                   # Tests pytest
├── frontend/                    # Next.js (TypeScript, App Router)
│   ├── app/                     # Routes (page.tsx, jobs/, login/, register/)
│   ├── components/               # Composants UI et graphiques
│   ├── lib/                     # axios.ts, schemas/ (Zod), auth.ts
│   ├── types/                   # Types partagés
│   └── public/
├── database/
│   └── schema.sql               # Schéma PostgreSQL versionné
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── docker-compose.yml
└── docs/                        # Claude.md, Mvp.md, Tasks.md, Docs.md, Agents.md
```

### Flux de données

```
InfoJobs / Indeed  →  Scraper (services/)  →  raw_jobs (Supabase)
                                                     │
                                          ETL (Pandas / PySpark)
                                                     │
                                   jobs, skills, job_skills, cities
                                                     │
                                        API Flask (/api/...)
                                                     │
                                   Frontend Next.js (Axios + Zod)
                                                     │
                                          Dashboard utilisateur
```

## 2. Schéma de base de données (PostgreSQL / Supabase)

```sql
-- users
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user', -- 'user' | 'admin'
    created_at TIMESTAMP DEFAULT now()
);

-- raw_jobs : données brutes telles que récupérées par le scraper
CREATE TABLE raw_jobs (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,           -- 'infojobs' | 'indeed'
    raw_payload JSONB NOT NULL,
    collected_at TIMESTAMP DEFAULT now(),
    processed BOOLEAN DEFAULT false
);

-- cities
CREATE TABLE cities (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);

-- jobs : données nettoyées et structurées
CREATE TABLE jobs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255),
    city_id INTEGER REFERENCES cities(id),
    salary_min NUMERIC,
    salary_max NUMERIC,
    contract_type VARCHAR(50),
    category VARCHAR(50),                  -- 'data_scientist' | 'data_analyst' | 'data_engineer' | 'autre'
    seniority VARCHAR(20),                 -- 'junior' | 'mid' | 'senior'
    source VARCHAR(50),
    source_url VARCHAR(500),
    published_at DATE,
    created_at TIMESTAMP DEFAULT now()
);

-- skills
CREATE TABLE skills (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);

-- job_skills (table de liaison N:N)
CREATE TABLE job_skills (
    job_id INTEGER REFERENCES jobs(id) ON DELETE CASCADE,
    skill_id INTEGER REFERENCES skills(id) ON DELETE CASCADE,
    PRIMARY KEY (job_id, skill_id)
);
```

## 3. Contrat d'API

Toutes les réponses suivent le format :
```json
{ "data": ..., "meta": { "page": 1, "per_page": 20, "total": 540 } }
```
ou en cas d'erreur :
```json
{ "error": { "code": "NOT_FOUND", "message": "Job not found" } }
```

### `GET /api/jobs`
Query params : `page`, `per_page`, `city`, `skill`, `category`, `seniority`, `salary_min`, `salary_max`
Retourne la liste paginée des offres.

### `GET /api/jobs/{id}`
Retourne le détail d'une offre (compétences incluses).

### `GET /api/stats`
Retourne : nombre total d'offres, salaire moyen, top 5 villes, top 5 compétences, répartition par catégorie/séniorité.

### `GET /api/skills`
Retourne la liste des compétences avec leur nombre d'occurrences, triée par fréquence décroissante.

### `GET /api/cities`
Retourne la liste des villes avec leur nombre d'offres.

### `POST /api/auth/register`
Body : `{ "email": string, "password": string }` → crée un utilisateur, rôle `user` par défaut.

### `POST /api/auth/login`
Body : `{ "email": string, "password": string }` → retourne `{ "access_token": string, "refresh_token": string }`.

### `POST /api/predict` (v2 — Machine Learning)
Body : `{ "city": string, "skills": string[], "contract_type": string }` → retourne `{ "salary_estimated": number, "category": string, "seniority": string }`.

## 4. Variables d'environnement

### Backend (`.env`)
```
FLASK_ENV=development
SECRET_KEY=
JWT_SECRET_KEY=
DATABASE_URL=postgresql://...supabase...
SUPABASE_URL=
SUPABASE_KEY=
```

### Frontend (`.env.local`)
```
NEXT_PUBLIC_API_URL=http://localhost:5000/api
```

## 5. Conventions d'extraction des compétences (MVP, sans Spark)

Liste de référence (extensible) recherchée dans le titre + la description de l'offre, insensible à la casse :
`Python, SQL, R, Power BI, Tableau, Spark, PySpark, Hadoop, AWS, Azure, GCP, Docker, Kubernetes, Airflow, dbt, Scikit-learn, TensorFlow, PyTorch, Pandas, NumPy, Excel, Java, Scala, NoSQL, MongoDB, PostgreSQL, Snowflake, BigQuery, Git, Linux, Kafka, ETL, Machine Learning, Deep Learning, NLP, Statistiques, Looker, Qlik`

## 6. Validation Zod côté frontend (exemple)

```ts
// lib/schemas/job.schema.ts
import { z } from "zod";

export const jobSchema = z.object({
  id: z.number(),
  title: z.string(),
  company: z.string().nullable(),
  city: z.string().nullable(),
  salary_min: z.number().nullable(),
  salary_max: z.number().nullable(),
  contract_type: z.string().nullable(),
  category: z.string().nullable(),
  seniority: z.string().nullable(),
  skills: z.array(z.string()),
  source_url: z.string().url(),
});

export const jobsResponseSchema = z.object({
  data: z.array(jobSchema),
  meta: z.object({ page: z.number(), per_page: z.number(), total: z.number() }),
});

export type Job = z.infer<typeof jobSchema>;
```

## 7. Client Axios (exemple)

```ts
// lib/axios.ts
import axios from "axios";

export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
});

api.interceptors.request.use((config) => {
  const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
```

## 8. Décisions techniques à documenter ici au fil du projet

- Pourquoi Pandas avant Spark (seuil de volume choisi)
- Choix du provider de déploiement final (Render vs Railway) et raison
- Format exact retenu pour le scheduler en production

## 9. Évaluation des Modèles de Machine Learning (v2)

Les modèles de prédiction ont été entraînés sur le dataset local contenant 485 offres nettoyées et labellisées :

### 1. Estimation du Salaire (Régression)
- **Modèle** : `Pipeline` -> `ColumnTransformer` (OneHotEncoder + CountVectorizer) -> `RandomForestRegressor`
- **Caractéristiques (Features)** : Ville, type de contrat, catégorie prédite, séniorité prédite, compétences (multi-hot encoding via CountVectorizer)
- **Métriques d'évaluation** :
  - **MAE (Mean Absolute Error)** : `13451.34 €`. Cette marge s'explique par la forte variabilité des salaires proposés dans le secteur de la tech espagnole et la taille restreinte du jeu de données initial.

### 2. Classification de Métier (Catégorie)
- **Modèle** : `Pipeline` -> `ColumnTransformer` (TfidfVectorizer + CountVectorizer) -> `RandomForestClassifier`
- **Caractéristiques (Features)** : Titre du poste (TF-IDF) + compétences (CountVectorizer)
- **Métriques d'évaluation** :
  - **Accuracy** : `1.0000` (100% de bonnes prédictions sur l'ensemble de test, dû au mappage direct et déterministe entre le titre/compétences et le métier dans le pipeline ETL).
  - **Précision/Rappel** : 1.00 pour les 3 catégories (`data_scientist`, `data_analyst`, `data_engineer`).

### 3. Classification de Séniorité (Niveau)
- **Modèle** : `Pipeline` -> `ColumnTransformer` (TfidfVectorizer + CountVectorizer) -> `RandomForestClassifier`
- **Caractéristiques (Features)** : Titre du poste (TF-IDF) + compétences (CountVectorizer)
- **Métriques d'évaluation** :
  - **Accuracy** : `1.0000` (100% de bonnes prédictions).
  - **Précision/Rappel** : 1.00 pour les 3 niveaux (`junior`, `mid`, `senior`).

