'use client';

import React from 'react';

// --- Helper for formatting numbers ---
const formatNum = (num: number) => new Intl.NumberFormat('fr-FR').format(num);

// ==========================================
// 1. Skill Popularity Chart (Horizontal Bars)
// ==========================================
interface SkillChartProps {
  skills: { skill: string; count: number }[];
}

export function SkillPopularityChart({ skills }: SkillChartProps) {
  const maxCount = skills.length > 0 ? Math.max(...skills.map(s => s.count)) : 1;

  return (
    <div className="space-y-4">
      {skills.map((item, index) => {
        const percentage = (item.count / maxCount) * 100;
        return (
          <div key={item.skill} className="space-y-1">
            <div className="flex justify-between items-center text-xs font-semibold">
              <div className="flex items-center gap-2">
                <span className="text-zinc-500 w-5 text-right font-mono">#{index + 1}</span>
                <span className="text-zinc-200 px-2 py-0.5 bg-zinc-800/80 rounded-md border border-zinc-700/50 font-mono">
                  {item.skill}
                </span>
              </div>
              <span className="text-zinc-400 font-mono">{item.count} offres</span>
            </div>
            <div className="h-2.5 w-full bg-zinc-900/60 rounded-full overflow-hidden border border-zinc-800/80 relative">
              <div 
                className="h-full bg-gradient-to-r from-violet-500 via-purple-500 to-indigo-500 rounded-full transition-all duration-1000 ease-out shadow-[0_0_12px_rgba(139,92,246,0.3)]"
                style={{ width: `${percentage}%` }}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
}

// ==========================================
// 2. City Popularity Chart (Vertical Bars)
// ==========================================
interface CityChartProps {
  cities: { city: string; count: number }[];
}

export function CityPopularityChart({ cities }: CityChartProps) {
  const maxCount = cities.length > 0 ? Math.max(...cities.map(c => c.count)) : 1;

  return (
    <div className="h-64 flex items-end justify-between gap-2 pt-6 px-2">
      {cities.map((item) => {
        const percentage = (item.count / maxCount) * 80; // Scale to max 80% height for padding
        return (
          <div key={item.city} className="flex-1 flex flex-col items-center gap-2 group h-full justify-end">
            {/* Tooltip on hover */}
            <div className="opacity-0 group-hover:opacity-100 bg-zinc-800 border border-zinc-700 text-[10px] text-zinc-200 px-2 py-1 rounded-md font-mono transition-opacity duration-200 absolute -translate-y-24 shadow-xl z-20 pointer-events-none">
              {item.count} offres
            </div>
            
            {/* Column bar */}
            <div className="w-full max-w-[32px] bg-zinc-900/60 rounded-t-lg overflow-hidden border border-zinc-800/80 flex items-end h-full">
              <div 
                className="w-full bg-gradient-to-t from-cyan-500 via-blue-500 to-violet-500 rounded-t-md transition-all duration-1000 ease-out group-hover:brightness-110 shadow-[0_0_15px_rgba(6,182,212,0.2)]"
                style={{ height: `${percentage}%` }}
              />
            </div>
            
            {/* City label */}
            <span className="text-[10px] font-semibold text-zinc-400 truncate max-w-full text-center select-none font-mono">
              {item.city}
            </span>
          </div>
        );
      })}
    </div>
  );
}

// ==========================================
// 3. Segmented Distribution Bar (Clean Pie alternative)
// ==========================================
interface DistributionChartProps {
  data: Record<string, number>;
  colors: Record<string, string>;
  labels?: Record<string, string>;
}

export function DistributionSegmentBar({ data, colors, labels }: DistributionChartProps) {
  const total = Object.values(data).reduce((acc, curr) => acc + curr, 0);

  if (total === 0) {
    return <p className="text-zinc-500 text-center text-sm py-8 font-mono">Aucune donnée disponible</p>;
  }

  // Calculate percentages
  const segments = Object.entries(data)
    .map(([key, val]) => ({
      key,
      val,
      percentage: (val / total) * 100,
    }))
    .sort((a, b) => b.val - a.val); // Sort largest to smallest

  return (
    <div className="space-y-6">
      {/* Visual Segment Bar */}
      <div className="h-6 w-full rounded-2xl overflow-hidden flex border border-zinc-800/80 shadow-inner bg-zinc-900/40">
        {segments.map((seg) => (
          <div
            key={seg.key}
            style={{ 
              width: `${seg.percentage}%`,
              backgroundColor: colors[seg.key] || '#71717a'
            }}
            className="h-full first:rounded-l-xl last:rounded-r-xl transition-all duration-500 hover:brightness-110 relative group"
          >
            {/* Quick hover tooltip */}
            <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 bg-zinc-900 border border-zinc-800 text-zinc-200 text-[10px] font-semibold px-2 py-1 rounded shadow-xl opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap z-30 pointer-events-none font-mono">
              {labels?.[seg.key] || seg.key}: {seg.val} ({seg.percentage.toFixed(1)}%)
            </div>
          </div>
        ))}
      </div>

      {/* Legend Grid */}
      <div className="grid grid-cols-2 gap-4">
        {segments.map((seg) => (
          <div key={seg.key} className="flex items-center gap-3">
            <span 
              className="h-3 w-3 rounded-full flex-shrink-0"
              style={{ backgroundColor: colors[seg.key] || '#71717a' }}
            />
            <div className="min-w-0 flex-1">
              <p className="text-xs font-semibold text-zinc-200 truncate">
                {labels?.[seg.key] || seg.key}
              </p>
              <p className="text-[10px] text-zinc-500 font-mono">
                {seg.val} ({seg.percentage.toFixed(1)}%)
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
