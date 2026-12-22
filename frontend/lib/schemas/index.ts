import { z } from 'zod';

// --- Auth Schemas ---
export const loginSchema = z.object({
  email: z.string().email({ message: "Veuillez entrer une adresse email valide." }),
  password: z.string().min(6, { message: "Le mot de passe doit faire au moins 6 caractères." }),
});

export const registerSchema = z.object({
  email: z.string().email({ message: "Veuillez entrer une adresse email valide." }),
  password: z.string().min(6, { message: "Le mot de passe doit faire au moins 6 caractères." }),
  confirmPassword: z.string(),
}).refine((data) => data.password === data.confirmPassword, {
  message: "Les mots de passe ne correspondent pas.",
  path: ["confirmPassword"],
});

// --- Job Schema ---
export const jobSchema = z.object({
  id: z.number(),
  title: z.string(),
  company: z.string().nullable().optional(),
  city: z.string().nullable().optional(),
  salary_min: z.number().nullable().optional(),
  salary_max: z.number().nullable().optional(),
  contract_type: z.string().nullable().optional(),
  category: z.enum(['data_scientist', 'data_analyst', 'data_engineer', 'autre']).nullable().optional(),
  seniority: z.enum(['junior', 'mid', 'senior']).nullable().optional(),
  source: z.string().nullable().optional(),
  source_url: z.string().nullable().optional(),
  published_at: z.string().nullable().optional(),
  skills: z.array(z.string()),
  created_at: z.string().nullable().optional(),
});

export const jobsResponseSchema = z.object({
  data: z.array(jobSchema),
  meta: z.object({
    page: z.number(),
    per_page: z.number(),
    total: z.number(),
  }),
});

// --- City & Skill Schemas ---
export const citySchema = z.object({
  id: z.number(),
  name: z.string(),
  job_count: z.number(),
});

export const citiesResponseSchema = z.object({
  data: z.array(citySchema),
});

export const skillSchema = z.object({
  id: z.number(),
  name: z.string(),
  job_count: z.number(),
});

export const skillsResponseSchema = z.object({
  data: z.array(skillSchema),
  meta: z.object({
    page: z.number(),
    per_page: z.number(),
    total: z.number(),
  }),
});

// --- Stats Schema ---
export const statsSchema = z.object({
  data: z.object({
    total_jobs: z.number(),
    total_cities: z.number(),
    total_skills: z.number(),
    avg_salary_min: z.number().nullable(),
    avg_salary_max: z.number().nullable(),
    jobs_by_category: z.record(z.string(), z.number()),
    jobs_by_seniority: z.record(z.string(), z.number()),
    top_cities: z.array(z.object({
      city: z.string(),
      count: z.number(),
    })),
    top_skills: z.array(z.object({
      skill: z.string(),
      count: z.number(),
    })),
  }),
});

// --- Types ---
export type LoginInput = z.infer<typeof loginSchema>;
export type RegisterInput = z.infer<typeof registerSchema>;
export type Job = z.infer<typeof jobSchema>;
export type JobsResponse = z.infer<typeof jobsResponseSchema>;
export type City = z.infer<typeof citySchema>;
export type Skill = z.infer<typeof skillSchema>;
export type Stats = z.infer<typeof statsSchema>;
export type StatsData = z.infer<typeof statsSchema>['data'];
export type SkillsResponse = z.infer<typeof skillsResponseSchema>;
export type CitiesResponse = z.infer<typeof citiesResponseSchema>;
