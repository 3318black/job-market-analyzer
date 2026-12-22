'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useAuth } from '@/lib/auth-context';
import { 
  LayoutDashboard, 
  Briefcase, 
  Database, 
  LogOut, 
  Menu, 
  X,
  TrendingUp
} from 'lucide-react';
import { api } from '@/lib/axios';

export default function Sidebar() {
  const pathname = usePathname();
  const { user, logout, isAdmin } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const [isCollecting, setIsCollecting] = useState(false);
  const [collectMessage, setCollectMessage] = useState<string | null>(null);

  const navItems = [
    { name: 'Dashboard', href: '/', icon: LayoutDashboard },
    { name: 'Offres d\'emploi', href: '/jobs', icon: Briefcase },
  ];

  const handleCollect = async () => {
    if (isCollecting) return;
    setIsCollecting(true);
    setCollectMessage('Collecte & ETL en cours...');
    try {
      // Trigger collect raw jobs
      const collectRes = await api.post('/admin/collect');
      const jobsCollected = collectRes.data.data?.jobs_collected || 0;
      
      // Trigger ETL process
      const etlRes = await api.post('/admin/etl');
      const jobsLoaded = etlRes.data.data?.jobs_loaded || 0;

      setCollectMessage(`Succès: ${jobsCollected} collectés, ${jobsLoaded} traités!`);
      // Reload stats after 2s
      setTimeout(() => {
        setCollectMessage(null);
        window.location.reload();
      }, 3000);
    } catch (error: any) {
      setCollectMessage(error.response?.data?.error?.message || 'Erreur lors de la collecte.');
      setTimeout(() => setCollectMessage(null), 3000);
    } finally {
      setIsCollecting(false);
    }
  };

  return (
    <>
      {/* Mobile Header */}
      <header className="md:hidden flex items-center justify-between p-4 bg-zinc-900/50 backdrop-blur-md border-b border-zinc-800/80 sticky top-0 z-50">
        <div className="flex items-center gap-2">
          <TrendingUp className="h-6 w-6 text-violet-500" />
          <span className="font-bold text-lg bg-gradient-to-r from-violet-400 to-indigo-300 bg-clip-text text-transparent">Taff Analyzer</span>
        </div>
        <button 
          onClick={() => setIsOpen(!isOpen)}
          className="p-1 text-zinc-400 hover:text-zinc-100 transition-colors"
        >
          {isOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </header>

      {/* Sidebar container */}
      <aside className={`
        fixed inset-y-0 left-0 z-40 w-64 bg-zinc-900/60 backdrop-blur-xl border-r border-zinc-800/60 flex flex-col justify-between p-6 transition-transform duration-300 ease-in-out md:translate-x-0
        ${isOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'}
        ${isOpen ? 'top-[65px] md:top-0' : 'top-0'}
      `}>
        <div className="space-y-8">
          {/* Logo */}
          <div className="hidden md:flex items-center gap-3 px-2">
            <div className="p-2 bg-violet-600/10 rounded-xl border border-violet-500/20">
              <TrendingUp className="h-6 w-6 text-violet-400" />
            </div>
            <div>
              <span className="font-extrabold text-xl bg-gradient-to-r from-violet-400 via-indigo-300 to-cyan-300 bg-clip-text text-transparent">
                Taff Analyzer
              </span>
              <p className="text-[10px] text-zinc-500 font-semibold uppercase tracking-wider">Marché Data</p>
            </div>
          </div>

          {/* Navigation */}
          <nav className="space-y-1.5">
            {navItems.map((item) => {
              const isActive = pathname === item.href;
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setIsOpen(false)}
                  className={`
                    flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 group
                    ${isActive 
                      ? 'bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-lg shadow-violet-600/15 border border-violet-500/20' 
                      : 'text-zinc-400 hover:text-zinc-200 hover:bg-zinc-800/40 border border-transparent'
                    }
                  `}
                >
                  <Icon className={`h-5 w-5 transition-transform duration-300 group-hover:scale-110 ${isActive ? 'text-white' : 'text-zinc-400 group-hover:text-zinc-300'}`} />
                  {item.name}
                </Link>
              );
            })}

            {/* Admin Collector Action */}
            {isAdmin && (
              <div className="pt-6 border-t border-zinc-800/60 mt-6 space-y-2">
                <p className="px-4 text-[10px] text-zinc-500 font-bold uppercase tracking-wider">Administration</p>
                <button
                  onClick={handleCollect}
                  disabled={isCollecting}
                  className={`
                    w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 border border-transparent text-left
                    ${isCollecting 
                      ? 'bg-amber-600/10 text-amber-400 border-amber-500/20 animate-pulse cursor-not-allowed'
                      : 'text-zinc-400 hover:text-zinc-200 hover:bg-zinc-800/40'
                    }
                  `}
                >
                  <Database className={`h-5 w-5 ${isCollecting ? 'text-amber-400 animate-spin' : 'text-zinc-400'}`} />
                  <span>Lancer Collecte</span>
                </button>
                {collectMessage && (
                  <p className="px-4 text-xs font-semibold text-amber-400 bg-amber-500/5 py-2 rounded-lg border border-amber-500/10 transition-all">
                    {collectMessage}
                  </p>
                )}
              </div>
            )}
          </nav>
        </div>

        {/* Footer info & Logout */}
        <div className="space-y-4 pt-6 border-t border-zinc-800/60">
          {user && (
            <div className="px-2">
              <p className="text-xs font-medium text-zinc-300 truncate">{user.email}</p>
              <p className="text-[10px] font-bold uppercase text-violet-400 tracking-wider">
                {user.role === 'admin' ? 'Administrateur' : 'Utilisateur'}
              </p>
            </div>
          )}
          <button
            onClick={logout}
            className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-rose-400 hover:text-rose-300 hover:bg-rose-500/5 border border-transparent hover:border-rose-500/10 transition-all duration-200"
          >
            <LogOut className="h-5 w-5" />
            Déconnexion
          </button>
        </div>
      </aside>

      {/* Overlay to close sidebar on mobile */}
      {isOpen && (
        <div 
          onClick={() => setIsOpen(false)}
          className="fixed inset-0 bg-black/40 backdrop-blur-sm z-30 md:hidden"
        />
      )}
    </>
  );
}
