'use client';

import React, { useEffect, useState } from 'react';
import DashboardLayout from '@/components/DashboardLayout';
import { api } from '@/lib/axios';
import { 
  Briefcase, 
  MapPin, 
  Code, 
  Coins, 
  ShieldAlert, 
  Loader2,
  Sparkles,
  TrendingUp
} from 'lucide-react';
import { 
  SkillPopularityChart, 
  CityPopularityChart, 
  DistributionSegmentBar 
} from '@/components/Charts';
import { StatsData } from '@/lib/schemas';

// --- Labels and Colors definitions ---
const CATEGORY_LABELS: Record<string, string> = {
  data_scientist: 'Data Scientist',
  data_analyst: 'Data Analyst',
  data_engineer: 'Data Engineer',
  autre: 'Autres rôles / Tech'
};

const CATEGORY_COLORS: Record<string, string> = {
  data_scientist: '#a855f7', // Purple-500
  data_analyst: '#06b6d4',    // Cyan-500
  data_engineer: '#3b82f6',   // Blue-500
  autre: '#71717a'            // Zinc-500
};

const SENIORITY_LABELS: Record<string, string> = {
  junior: 'Junior',
  mid: 'Intermédiaire (Mid)',
  senior: 'Sénior / Lead'
};

const SENIORITY_COLORS: Record<string, string> = {
  junior: '#10b981',  // Emerald-500
  mid: '#f59e0b',     // Amber-500
  senior: '#ef4444'    // Rose-500
};

const formatEuro = (val: number | null) => {
  if (val === null) return 'N/D';
  return new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(val);
};

export default function DashboardPage() {
  const [stats, setStats] = useState<StatsData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchStats() {
      try {
        const response = await api.get('/stats');
        setStats(response.data.data);
      } catch (err: any) {
        console.error(err);
        setError('Impossible de charger les statistiques du marché.');
      } finally {
        setIsLoading(false);
      }
    }
    fetchStats();
  }, []);

  return (
    <DashboardLayout>
      {/* Page Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <div className="flex items-center gap-2 text-violet-400 font-semibold text-sm">
            <Sparkles className="h-4 w-4" />
            <span>Données collectées en Espagne</span>
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-zinc-100 via-zinc-300 to-zinc-400 bg-clip-text text-transparent">
            Analyse du Marché Tech
          </h1>
          <p className="text-zinc-400 text-sm mt-1">
            Indicateurs clés de performance et tendances sur les rôles Data.
          </p>
        </div>
      </div>

      {isLoading ? (
        <div className="h-96 flex flex-col items-center justify-center gap-4">
          <Loader2 className="h-10 w-10 text-violet-500 animate-spin" />
          <p className="text-zinc-500 text-sm font-mono">Calcul des métriques en cours...</p>
        </div>
      ) : error ? (
        <div className="p-6 bg-rose-500/5 border border-rose-500/15 rounded-3xl flex flex-col items-center gap-3 text-center">
          <ShieldAlert className="h-12 w-12 text-rose-500" />
          <p className="text-rose-400 font-semibold">{error}</p>
        </div>
      ) : stats ? (
        <div className="space-y-8">
          
          {/* KPI Cards Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            
            {/* Card 1: Total Jobs */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 flex items-center justify-between group hover:border-violet-500/30 transition-all duration-300">
              <div className="space-y-1">
                <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Offres analysées</span>
                <p className="text-3xl font-extrabold text-zinc-100 font-mono">{stats.total_jobs}</p>
              </div>
              <div className="p-3 bg-violet-600/10 rounded-2xl border border-violet-500/20 group-hover:scale-110 transition-transform">
                <Briefcase className="h-6 w-6 text-violet-400" />
              </div>
            </div>

            {/* Card 2: Avg Min Salary */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 flex items-center justify-between group hover:border-emerald-500/30 transition-all duration-300">
              <div className="space-y-1">
                <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Salaire min moyen</span>
                <p className="text-3xl font-extrabold text-emerald-400 font-mono">
                  {formatEuro(stats.avg_salary_min)}
                </p>
              </div>
              <div className="p-3 bg-emerald-600/10 rounded-2xl border border-emerald-500/20 group-hover:scale-110 transition-transform">
                <TrendingUp className="h-6 w-6 text-emerald-400" />
              </div>
            </div>

            {/* Card 3: Avg Max Salary */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 flex items-center justify-between group hover:border-cyan-500/30 transition-all duration-300">
              <div className="space-y-1">
                <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Salaire max moyen</span>
                <p className="text-3xl font-extrabold text-cyan-400 font-mono">
                  {formatEuro(stats.avg_salary_max)}
                </p>
              </div>
              <div className="p-3 bg-cyan-600/10 rounded-2xl border border-cyan-500/20 group-hover:scale-110 transition-transform">
                <Coins className="h-6 w-6 text-cyan-400" />
              </div>
            </div>

            {/* Card 4: Top Skill */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 flex items-center justify-between group hover:border-amber-500/30 transition-all duration-300">
              <div className="space-y-1">
                <span className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Top Compétence</span>
                <p className="text-2xl font-extrabold text-amber-400 truncate max-w-[150px]">
                  {stats.top_skills[0]?.skill || 'N/D'}
                </p>
              </div>
              <div className="p-3 bg-amber-600/10 rounded-2xl border border-amber-500/20 group-hover:scale-110 transition-transform">
                <Code className="h-6 w-6 text-amber-400" />
              </div>
            </div>

          </div>

          {/* Charts Row 1: Skills & Cities */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            
            {/* Top Skills Card */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 md:p-8 space-y-6">
              <div>
                <h3 className="text-lg font-bold text-zinc-200">Compétences les plus recherchées</h3>
                <p className="text-zinc-500 text-xs mt-0.5">Fréquence de mention dans les descriptions d'offres.</p>
              </div>
              <SkillPopularityChart skills={stats.top_skills.slice(0, 10)} />
            </div>

            {/* Top Cities Card */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 md:p-8 space-y-6 flex flex-col justify-between">
              <div>
                <h3 className="text-lg font-bold text-zinc-200">Volume d'emploi par Métropole</h3>
                <p className="text-zinc-500 text-xs mt-0.5">Top 8 des villes espagnoles les plus actives.</p>
              </div>
              <CityPopularityChart cities={stats.top_cities.slice(0, 8)} />
            </div>

          </div>

          {/* Charts Row 2: Categories & Seniority Distributions */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            
            {/* Category Distribution */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 md:p-8 space-y-6">
              <div>
                <h3 className="text-lg font-bold text-zinc-200">Répartition par Métier</h3>
                <p className="text-zinc-500 text-xs mt-0.5">Proportion des rôles Data Scientist, Analyst et Engineer.</p>
              </div>
              <DistributionSegmentBar 
                data={stats.jobs_by_category} 
                colors={CATEGORY_COLORS}
                labels={CATEGORY_LABELS}
              />
            </div>

            {/* Seniority Distribution */}
            <div className="bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl p-6 md:p-8 space-y-6">
              <div>
                <h3 className="text-lg font-bold text-zinc-200">Niveaux d'Expérience Requis</h3>
                <p className="text-zinc-500 text-xs mt-0.5">Proportion des postes Junior, Intermédiaire et Sénior.</p>
              </div>
              <DistributionSegmentBar 
                data={stats.jobs_by_seniority} 
                colors={SENIORITY_COLORS}
                labels={SENIORITY_LABELS}
              />
            </div>

          </div>

        </div>
      ) : null}
    </DashboardLayout>
  );
}
