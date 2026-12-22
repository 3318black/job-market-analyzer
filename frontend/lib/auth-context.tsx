'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';

interface User {
  email: string;
  role: string;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  login: (token: string, email: string, role: string) => void;
  logout: () => void;
  isAuthenticated: boolean;
  isAdmin: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    // Load auth from localStorage on mount
    const savedToken = localStorage.getItem('access_token');
    const savedEmail = localStorage.getItem('user_email');
    const savedRole = localStorage.getItem('user_role');

    if (savedToken && savedEmail && savedRole) {
      setToken(savedToken);
      setUser({ email: savedEmail, role: savedRole });
    }
    setIsLoading(false);
  }, []);

  const login = (newToken: string, email: string, role: string) => {
    localStorage.setItem('access_token', newToken);
    localStorage.setItem('user_email', email);
    localStorage.setItem('user_role', role);
    setToken(newToken);
    setUser({ email, role });
    router.push('/');
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_email');
    localStorage.removeItem('user_role');
    setToken(null);
    setUser(null);
    router.push('/login');
  };

  const isAuthenticated = !!token;
  const isAdmin = user?.role === 'admin';

  // Simple client-side route guard
  useEffect(() => {
    if (isLoading) return;

    const publicPages = ['/login', '/register'];
    const isPublicPage = publicPages.includes(pathname);

    if (!isAuthenticated && !isPublicPage) {
      router.push('/login');
    } else if (isAuthenticated && isPublicPage) {
      router.push('/');
    }
  }, [isAuthenticated, pathname, isLoading, router]);

  return (
    <AuthContext.Provider value={{ user, token, isLoading, login, logout, isAuthenticated, isAdmin }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
