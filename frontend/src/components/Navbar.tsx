import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { 
  Home, LayoutDashboard, Search, MessageSquare, LogOut, 
  Menu, X, Globe, ChevronDown, Shield, User, Brain, FileText, Database
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLang } from '../context/LangContext';

const LANGUAGES = [
  { code: 'en', label: 'English' },
  { code: 'hi', label: 'हिंदी' },
  { code: 'mr', label: 'मराठी' },
];

export default function Navbar() {
  const { isAuthenticated, user, logout, loginDemo } = useAuth();
  const { language, setLanguage, t } = useLang();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [langOpen, setLangOpen] = useState(false);

  const navLinks = isAuthenticated
    ? [
        { to: '/dashboard', label: t('nav.dashboard'), icon: LayoutDashboard },
        { to: '/profile', label: t('nav.step1'), icon: User },
        { to: '/workflow', label: t('nav.step2'), icon: Brain },
        { to: '/schemes', label: t('nav.step3'), icon: Search },
        { to: '/documents', label: t('nav.step4'), icon: FileText },
        { to: '/assistant', label: t('nav.step5'), icon: MessageSquare },
        ...(user?.is_admin ? [{ to: '/admin', label: t('nav.admin'), icon: Database }] : []),
      ]
    : [
        { to: '/', label: t('nav.home'), icon: Home },
        { to: '/schemes', label: t('nav.schemes'), icon: Search },
        { to: '/demo', label: t('nav.demo'), icon: Brain },
      ];

  return (
    <nav className="bg-navy-800 text-white shadow-lg sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 gap-3">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2.5 group shrink-0">
            <div className="w-9 h-9 bg-saffron-500 rounded-lg flex items-center justify-center group-hover:bg-saffron-400 transition-colors">
              <Shield className="w-5 h-5 text-white" />
            </div>
            <div className="leading-tight">
              <span className="text-lg sm:text-xl font-bold text-white tracking-tight block">SchemeSaarthi</span>
              <span className="hidden xl:block text-[11px] text-navy-200 leading-none mt-0.5">
                Right Scheme. Right Citizen.
              </span>
            </div>
          </Link>

          {/* Desktop nav */}
          <div className={`${isAuthenticated ? 'hidden lg:flex' : 'hidden md:flex'} items-center justify-center gap-1 xl:gap-1.5 flex-1`}>
            {navLinks.map(({ to, label, icon: Icon }) => (
              <Link
                key={to}
                to={to}
                className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs xl:text-sm font-medium whitespace-nowrap transition-colors
                  ${location.pathname === to
                    ? 'bg-navy-600 text-white shadow-sm'
                    : 'text-navy-200 hover:text-white hover:bg-navy-700'
                  }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{label}</span>
              </Link>
            ))}
          </div>

          {/* Right side */}
          <div className="flex items-center gap-2 shrink-0">
            {/* Language picker */}
            <div className="relative">
              <button
                onClick={() => setLangOpen(!langOpen)}
                className="flex items-center gap-1 px-3 py-2 rounded-lg text-navy-200 hover:text-white hover:bg-navy-700 text-sm transition-colors"
              >
                <Globe className="w-4 h-4" />
                <span className="hidden sm:inline">{LANGUAGES.find(l => l.code === language)?.label}</span>
                <ChevronDown className="w-3 h-3" />
              </button>
              {langOpen && (
                <div className="absolute right-0 mt-2 w-36 bg-white rounded-xl shadow-lg border border-gray-100 py-1 z-50">
                  {LANGUAGES.map(lang => (
                    <button
                      key={lang.code}
                      onClick={() => { setLanguage(lang.code as any); setLangOpen(false); }}
                      className={`w-full text-left px-4 py-2 text-sm transition-colors
                        ${language === lang.code
                          ? 'bg-navy-50 text-navy-700 font-semibold'
                          : 'text-gray-700 hover:bg-gray-50'
                        }`}
                    >
                      {lang.label}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {isAuthenticated ? (
              <div className="flex items-center gap-2">
                {user?.is_admin && (
                  <span className="hidden sm:inline badge bg-teal-500 text-white text-[11px] font-semibold">ADMIN</span>
                )}
                {user?.is_demo && (
                  <span className="hidden sm:inline badge bg-saffron-500 text-white text-[11px] font-semibold">DEMO</span>
                )}
                <span className="hidden xl:inline text-navy-200 text-xs xl:text-sm max-w-[120px] truncate">
                  {user?.full_name || user?.email}
                </span>
                <button
                  onClick={() => { logout(); navigate('/'); }}
                  className="flex items-center gap-1.5 px-2.5 py-2 rounded-lg text-navy-200 hover:text-white hover:bg-navy-700 text-xs sm:text-sm whitespace-nowrap transition-colors"
                >
                  <LogOut className="w-4 h-4 shrink-0" />
                  <span className="hidden sm:inline">{t('nav.logout')}</span>
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-1.5 sm:gap-2">
                <button
                  onClick={async () => { await loginDemo('citizen'); navigate('/dashboard'); }}
                  className="px-2.5 sm:px-3 py-2 bg-teal-600 hover:bg-teal-500 text-white rounded-lg text-xs sm:text-sm font-semibold whitespace-nowrap transition-colors"
                >
                  Citizen Demo
                </button>
                <button
                  onClick={async () => { await loginDemo('admin'); navigate('/admin'); }}
                  className="px-2.5 sm:px-3 py-2 bg-navy-700 hover:bg-navy-600 text-white border border-navy-500 rounded-lg text-xs sm:text-sm font-semibold whitespace-nowrap transition-colors"
                >
                  Admin Demo
                </button>
              </div>
            )}

            {/* Mobile menu toggle */}
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              aria-label="Toggle navigation menu"
              className={`${isAuthenticated ? 'lg:hidden' : 'md:hidden'} p-2 rounded-lg text-navy-200 hover:text-white hover:bg-navy-700 transition-colors`}
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile menu */}
      {mobileOpen && (
        <div className={`${isAuthenticated ? 'lg:hidden' : 'md:hidden'} border-t border-navy-700 bg-navy-800 px-4 py-3 space-y-1`}>
          {navLinks.map(({ to, label, icon: Icon }) => (
            <Link
              key={to}
              to={to}
              onClick={() => setMobileOpen(false)}
              className={`flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                location.pathname === to
                  ? 'bg-navy-600 text-white'
                  : 'text-navy-200 hover:text-white hover:bg-navy-700'
              }`}
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{label}</span>
            </Link>
          ))}
        </div>
      )}
    </nav>
  );
}
