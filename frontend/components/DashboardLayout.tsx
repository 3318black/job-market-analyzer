'use client';

import React from 'react';
import { useAuth } from '@/lib/auth-context';
import Sidebar from './Sidebar';
import { Loader2 } from 'lucide-react';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen bg-zinc-950 flex flex-col items-center justify-center gap-4">
        <Loader2 className="h-10 w-10 text-violet-500 animate-spin" />
        <p className="text-zinc-400 font-medium text-sm">Chargement de votre session...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null; // Redirect is handled by AuthProvider
  }

  return (
    <div className="min-h-screen bg-zinc-950 flex flex-col md:flex-row">
      <Sidebar />
      <main className="flex-1 md:pl-64 flex flex-col overflow-y-auto">
        <div className="flex-1 p-6 md:p-10 max-w-7xl w-full mx-auto space-y-8">
          {children}
        </div>
      </main>
    </div>
  );
}
