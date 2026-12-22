'use client';

import React, { useEffect, useState } from 'react';
import DashboardLayout from '@/components/DashboardLayout';
import { api } from '@/lib/axios';
import { 
  Search, 
  MapPin, 
  Briefcase, 
  Euro, 
  Calendar, 
  ExternalLink,
  ChevronLeft,
  ChevronRight,
  Loader2,
  SlidersHorizontal,
  X,
  Code
} from 'lucide-react';
import { Job, City, Skill } from '@/lib/schemas';

export default function JobsPage() {
  // --- Data States ---
  const [jobs, setJobs] = useState<Job[]>([]);
  const [cities, setCities] = useState<City[]>([]);
  const [skills, setSkills] = useState<Skill[]>([]);
  
  // --- Pagination States ---
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const perPage = 15;

  // --- Filter States ---
  const [searchCity, setSearchCity] = useState('');
  const [searchSkill, setSearchSkill] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [selectedSeniority, setSelectedSeniority] = useState('');
  const [minSalary, setMinSalary] = useState<string>('');

  // --- UI Loading/Error States ---
  const [isLoading, setIsLoading] = useState(true);
  const [isFiltersOpen, setIsFiltersOpen] = useState(false);

  // --- Fetch filters lists ---
  useEffect(() => {
    async function fetchFilterData() {
      try {
        const [citiesRes, skillsRes] = await Promise.all([
          api.get('/cities'),
          api.get('/skills?per_page=100')
        ]);
        setCities(citiesRes.data.data);
        setSkills(skillsRes.data.data);
      } catch (err) {
        console.error('Error fetching filter data:', err);
      }
    }
    fetchFilterData();
  }, []);

  // --- Fetch Jobs ---
  const fetchJobs = async () => {
    setIsLoading(true);
    try {
      const params: Record<string, any> = {
        page,
        per_page: perPage,
      };

      if (searchCity) params.city = searchCity;
      if (searchSkill) params.skill = searchSkill;
      if (selectedCategory) params.category = selectedCategory;
      if (selectedSeniority) params.seniority = selectedSeniority;
      if (minSalary) params.salary_min = parseFloat(minSalary);

      const response = await api.get('/jobs', { params });
      setJobs(response.data.data);
      setTotal(response.data.meta.total);
    } catch (err) {
      console.error('Error fetching jobs:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchJobs();
  }, [page, searchCity, searchSkill, selectedCategory, selectedSeniority, minSalary]);

  // --- Reset all filters ---
  const handleResetFilters = () => {
    setSearchCity('');
    setSearchSkill('');
    setSelectedCategory('');
    setSelectedSeniority('');
    setMinSalary('');
    setPage(1);
  };

  const totalPages = Math.ceil(total / perPage);

  return (
    <DashboardLayout>
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight bg-gradient-to-r from-zinc-100 via-zinc-300 to-zinc-400 bg-clip-text text-transparent">
            Offres d'Emploi
          </h1>
          <p className="text-zinc-400 text-sm mt-1">
            Explorez, filtrez et analysez les postes Data en temps réel ({total} offres trouvées).
          </p>
        </div>

        {/* Action buttons */}
        <div className="flex items-center gap-3 w-full sm:w-auto">
          <button
            onClick={() => setIsFiltersOpen(!isFiltersOpen)}
            className="flex-1 sm:flex-none flex items-center justify-center gap-2 px-4 py-3 bg-zinc-900 border border-zinc-800 hover:bg-zinc-800 text-zinc-300 font-semibold rounded-2xl transition-all cursor-pointer"
          >
            <SlidersHorizontal className="h-4.5 w-4.5" />
            <span>Filtres</span>
            {(searchCity || searchSkill || selectedCategory || selectedSeniority || minSalary) && (
              <span className="h-2 w-2 rounded-full bg-violet-500 animate-pulse" />
            )}
          </button>
        </div>
      </div>

      {/* Expandable Filter Box */}
      {isFiltersOpen && (
        <div className="p-6 bg-zinc-900/40 backdrop-blur-md border border-zinc-800/60 rounded-3xl grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 relative animate-in fade-in slide-in-from-top duration-200">
          
          {/* City Filter */}
          <div className="space-y-1.5">
            <label className="text-xs font-bold uppercase text-zinc-500 tracking-wider">Ville</label>
            <select
              value={searchCity}
              onChange={(e) => { setSearchCity(e.target.value); setPage(1); }}
              className="w-full bg-zinc-950 border border-zinc-800/80 rounded-xl px-3 py-2.5 text-sm text-zinc-300 focus:outline-none focus:border-violet-500/80"
            >
              <option value="">Toutes</option>
              {cities.map((c) => (
                <option key={c.id} value={c.name}>{c.name}</option>
              ))}
            </select>
          </div>

          {/* Skill Filter */}
          <div className="space-y-1.5">
            <label className="text-xs font-bold uppercase text-zinc-500 tracking-wider">Compétence</label>
            <select
              value={searchSkill}
              onChange={(e) => { setSearchSkill(e.target.value); setPage(1); }}
              className="w-full bg-zinc-950 border border-zinc-800/80 rounded-xl px-3 py-2.5 text-sm text-zinc-300 focus:outline-none focus:border-violet-500/80"
            >
              <option value="">Toutes</option>
              {skills.map((s) => (
                <option key={s.id} value={s.name}>{s.name}</option>
              ))}
            </select>
          </div>

          {/* Category Filter */}
          <div className="space-y-1.5">
            <label className="text-xs font-bold uppercase text-zinc-500 tracking-wider">Métier</label>
            <select
              value={selectedCategory}
              onChange={(e) => { setSelectedCategory(e.target.value); setPage(1); }}
              className="w-full bg-zinc-950 border border-zinc-800/80 rounded-xl px-3 py-2.5 text-sm text-zinc-300 focus:outline-none focus:border-violet-500/80"
            >
              <option value="">Tous</option>
              <option value="data_scientist">Data Scientist</option>
              <option value="data_analyst">Data Analyst</option>
              <option value="data_engineer">Data Engineer</option>
              <option value="autre">Autre</option>
            </select>
          </div>

          {/* Seniority Filter */}
          <div className="space-y-1.5">
            <label className="text-xs font-bold uppercase text-zinc-500 tracking-wider">Séniorité</label>
            <select
              value={selectedSeniority}
              onChange={(e) => { setSelectedSeniority(e.target.value); setPage(1); }}
              className="w-full bg-zinc-950 border border-zinc-800/80 rounded-xl px-3 py-2.5 text-sm text-zinc-300 focus:outline-none focus:border-violet-500/80"
            >
              <option value="">Toutes</option>
              <option value="junior">Junior</option>
              <option value="mid">Mid-level</option>
              <option value="senior">Senior</option>
            </select>
          </div>

          {/* Min Salary Filter */}
          <div className="space-y-1.5">
            <label className="text-xs font-bold uppercase text-zinc-500 tracking-wider">Salaire Min. (€)</label>
            <input
              type="number"
              value={minSalary}
              onChange={(e) => { setMinSalary(e.target.value); setPage(1); }}
              placeholder="Ex: 40000"
              className="w-full bg-zinc-950 border border-zinc-800/80 rounded-xl px-3 py-2.5 text-sm text-zinc-300 placeholder-zinc-600 focus:outline-none focus:border-violet-500/80"
            />
          </div>

          {/* Reset button spanning columns */}
          <div className="sm:col-span-2 lg:col-span-5 flex justify-end">
            <button
              onClick={handleResetFilters}
              className="flex items-center gap-1.5 text-xs font-bold text-rose-400 hover:text-rose-300 px-3 py-2 rounded-xl hover:bg-rose-500/5 transition-all cursor-pointer"
            >
              <X className="h-4 w-4" />
              Réinitialiser
            </button>
          </div>

        </div>
      )}

      {/* Main Jobs Listing */}
      {isLoading ? (
        <div className="h-96 flex flex-col items-center justify-center gap-4">
          <Loader2 className="h-10 w-10 text-violet-500 animate-spin" />
          <p className="text-zinc-500 text-sm font-mono">Chargement des opportunités...</p>
        </div>
      ) : jobs.length === 0 ? (
        <div className="py-20 text-center space-y-3 bg-zinc-900/10 border border-dashed border-zinc-800/80 rounded-3xl">
          <Briefcase className="h-12 w-12 text-zinc-600 mx-auto" />
          <h3 className="text-lg font-bold text-zinc-300">Aucune offre trouvée</h3>
          <p className="text-zinc-500 text-sm">Essayez de modifier vos critères de filtrage.</p>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4">
            {jobs.map((job) => (
              <div 
                key={job.id} 
                className="bg-zinc-900/30 hover:bg-zinc-900/50 border border-zinc-800/80 hover:border-violet-500/25 rounded-3xl p-6 transition-all duration-300 flex flex-col md:flex-row justify-between gap-6"
              >
                {/* Left side details */}
                <div className="space-y-4 flex-1">
                  
                  {/* Job title & badges */}
                  <div className="space-y-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="text-lg font-extrabold text-zinc-100">{job.title}</h2>
                      
                      {/* Job category badge */}
                      {job.category && (
                        <span className={`
                          text-[10px] font-bold px-2 py-0.5 rounded-full border uppercase tracking-wider
                          ${job.category === 'data_scientist' && 'bg-purple-500/5 text-purple-400 border-purple-500/10'}
                          ${job.category === 'data_analyst' && 'bg-cyan-500/5 text-cyan-400 border-cyan-500/10'}
                          ${job.category === 'data_engineer' && 'bg-blue-500/5 text-blue-400 border-blue-500/10'}
                          ${job.category === 'autre' && 'bg-zinc-800 text-zinc-400 border-zinc-700/50'}
                        `}>
                          {job.category.replace('_', ' ')}
                        </span>
                      )}

                      {/* Seniority badge */}
                      {job.seniority && (
                        <span className={`
                          text-[10px] font-bold px-2 py-0.5 rounded-full border uppercase tracking-wider
                          ${job.seniority === 'junior' && 'bg-emerald-500/5 text-emerald-400 border-emerald-500/10'}
                          ${job.seniority === 'mid' && 'bg-amber-500/5 text-amber-400 border-amber-500/10'}
                          ${job.seniority === 'senior' && 'bg-rose-500/5 text-rose-400 border-rose-500/10'}
                        `}>
                          {job.seniority}
                        </span>
                      )}
                    </div>
                    
                    <p className="text-zinc-400 font-semibold text-sm flex items-center gap-1.5">
                      <Briefcase className="h-4 w-4 text-zinc-500" />
                      {job.company || 'Entreprise non spécifiée'}
                    </p>
                  </div>

                  {/* Metadata labels row */}
                  <div className="flex flex-wrap items-center gap-x-6 gap-y-2 text-xs text-zinc-500 font-medium">
                    <span className="flex items-center gap-1.5">
                      <MapPin className="h-4 w-4" />
                      {job.city || 'Espagne'}
                    </span>
                    <span className="flex items-center gap-1.5 font-mono text-zinc-400">
                      <Euro className="h-4 w-4 text-zinc-500" />
                      {job.salary_min || job.salary_max ? (
                        <>
                          {job.salary_min ? `${(job.salary_min / 1000).toFixed(0)}k` : 'N/D'} - {job.salary_max ? `${(job.salary_max / 1000).toFixed(0)}k` : 'N/D'} €
                        </>
                      ) : (
                        'Non spécifié'
                      )}
                    </span>
                    <span className="flex items-center gap-1.5">
                      <Calendar className="h-4 w-4" />
                      {job.published_at ? new Date(job.published_at).toLocaleDateString('fr-FR', { day: '2-digit', month: 'short' }) : 'Récemment'}
                    </span>
                  </div>

                  {/* Skills badges */}
                  {job.skills.length > 0 && (
                    <div className="flex flex-wrap items-center gap-1.5 pt-2">
                      <Code className="h-3.5 w-3.5 text-zinc-500 mr-1" />
                      {job.skills.map((skill) => (
                        <span 
                          key={skill} 
                          className="text-[10px] font-mono font-semibold bg-zinc-800/40 text-zinc-300 border border-zinc-800/80 px-2 py-0.5 rounded-lg"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  )}

                </div>

                {/* Right side actions */}
                <div className="flex items-center justify-end">
                  {job.source_url && (
                    <a
                      href={job.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-2 px-5 py-3.5 bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 hover:border-zinc-700 text-zinc-200 hover:text-white font-semibold text-sm rounded-2xl shadow-xl shadow-black/10 transition-all group"
                    >
                      <span>Postuler</span>
                      <ExternalLink className="h-4 w-4 text-zinc-500 group-hover:text-white group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
                    </a>
                  )}
                </div>

              </div>
            ))}
          </div>

          {/* Pagination Controls */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between border-t border-zinc-900 pt-6">
              <p className="text-xs text-zinc-500 font-semibold font-mono">
                Page {page} sur {totalPages} ({total} offres)
              </p>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setPage((p) => Math.max(p - 1, 1))}
                  disabled={page === 1}
                  className="p-2.5 bg-zinc-900 border border-zinc-800 rounded-xl hover:bg-zinc-800 text-zinc-400 hover:text-zinc-200 disabled:opacity-40 disabled:hover:bg-zinc-900 cursor-pointer disabled:cursor-not-allowed transition-all"
                >
                  <ChevronLeft className="h-5 w-5" />
                </button>
                <button
                  onClick={() => setPage((p) => Math.min(p + 1, totalPages))}
                  disabled={page === totalPages}
                  className="p-2.5 bg-zinc-900 border border-zinc-800 rounded-xl hover:bg-zinc-800 text-zinc-400 hover:text-zinc-200 disabled:opacity-40 disabled:hover:bg-zinc-900 cursor-pointer disabled:cursor-not-allowed transition-all"
                >
                  <ChevronRight className="h-5 w-5" />
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </DashboardLayout>
  );
}
