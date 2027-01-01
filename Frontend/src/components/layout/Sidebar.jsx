
import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Home,
  LayoutDashboard,
  Bookmark,
  MessageCircle,
  SlidersHorizontal,
  Search,
  Network,
  Route,
  FileText,
  ShieldCheck,
  MapPin,
  ClipboardList,
  UserRound,
  ChevronLeft,
  ChevronRight,
  Globe,
  X,
  LogIn,
  LogOut,
  UserPlus,
} from 'lucide-react';

import { useLanguage } from '../../context/LanguageContext';

const translations = {
  en: {
    home: 'Home',
    dashboard: 'Dashboard',
    saved: 'Saved Benefits',
    assistant: 'Ask GramSetu',
    schemes: 'Discover Benefits',
    eligibility: 'Eligibility Explorer',
    network: 'Benefit Network',
    journey: 'My Journey',
    documents: 'Document Studio',
    digilocker: 'DigiLocker',
    centres: 'Nearby Centres',
    applications: 'My Applications',
    profile: 'My Profile',
    menu: 'Main Menu',
    language: 'Language',
    collapse: 'Collapse sidebar',
    login: 'Sign In',
    logout: 'Sign Out',
    register: 'Create Account',
  },
  mr: {
    home: 'मुख्यपृष्ठ',
    dashboard: 'डॅशबोर्ड',
    saved: 'जतन केलेले लाभ',
    assistant: 'GramSetu ला विचारा',
    schemes: 'योजना शोधा',
    eligibility: 'पात्रता तपासा',
    network: 'योजना संबंध',
    journey: 'माझा प्रवास',
    documents: 'कागदपत्रे',
    digilocker: 'डिजिलॉकर',
    centres: 'जवळची केंद्रे',
    applications: 'माझे अर्ज',
    profile: 'माझे प्रोफाइल',
    menu: 'मुख्य मेनू',
    language: 'भाषा',
    collapse: 'साइडबार बंद करा',
    login: 'प्रवेश करा',
    logout: 'बाहेर पडा',
    register: 'खाते तयार करा',
  },
  hi: {
    home: 'होम',
    dashboard: 'डैशबोर्ड',
    saved: 'सहेजे गए लाभ',
    assistant: 'GramSetu से पूछें',
    schemes: 'योजनाएँ खोजें',
    eligibility: 'पात्रता जाँचें',
    network: 'योजना नेटवर्क',
    journey: 'मेरी यात्रा',
    documents: 'दस्तावेज़',
    digilocker: 'डिजिलॉकर',
    centres: 'नज़दीकी केंद्र',
    applications: 'मेरे आवेदन',
    profile: 'मेरी प्रोफ़ाइल',
    menu: 'मुख्य मेनू',
    language: 'भाषा',
    collapse: 'साइडबार छोटा करें',
    login: 'साइन इन करें',
    logout: 'साइन आउट करें',
    register: 'खाता बनाएँ',
  },
};

const menuItems = [
  { key: 'home', path: '/', icon: Home },
  { key: 'dashboard', path: '/dashboard', icon: LayoutDashboard },
  { key: 'saved', path: '/saved-benefits', icon: Bookmark },
  { key: 'assistant', path: '/assistant', icon: MessageCircle },
  { key: 'schemes', path: '/schemes', icon: Search },
  { key: 'eligibility', path: '/eligibility', icon: SlidersHorizontal },
  { key: 'network', path: '/benefit-network', icon: Network },
  { key: 'journey', path: '/my-journey', icon: Route },
  { key: 'documents', path: '/documents', icon: FileText },
  { key: 'digilocker', path: '/digilocker', icon: ShieldCheck },
  { key: 'centres', path: '/nearby-centres', icon: MapPin },
  { key: 'applications', path: '/my-applications', icon: ClipboardList },
  { key: 'profile', path: '/profile', icon: UserRound },
];

export default function Sidebar({
  collapsed,
  setCollapsed,
  mobileOpen,
  setMobileOpen,
}) {
  const location = useLocation();
  const navigate = useNavigate();
  const { language, setLanguage } = useLanguage();

  const labels = translations[language] || translations.en;
  const [isLoggedIn, setIsLoggedIn] = useState(() =>
    Boolean(sessionStorage.getItem('gramsetu_token'))
  );

  useEffect(() => {
    const syncAuth = () =>
      setIsLoggedIn(Boolean(sessionStorage.getItem('gramsetu_token')));
    syncAuth();
    window.addEventListener('gramsetuAuthChanged', syncAuth);
    window.addEventListener('gramsetuAuthExpired', syncAuth);
    window.addEventListener('storage', syncAuth);
    return () => {
      window.removeEventListener('gramsetuAuthChanged', syncAuth);
      window.removeEventListener('gramsetuAuthExpired', syncAuth);
      window.removeEventListener('storage', syncAuth);
    };
  }, [location.pathname]);

  const closeMobile = () => setMobileOpen(false);

  const handleLogout = () => {
    try {
      sessionStorage.removeItem('gramsetu_token');
      sessionStorage.removeItem('gramsetu_user');
    } catch {
      // ignore
    }
    window.dispatchEvent(new Event('gramsetuAuthExpired'));
    closeMobile();
    navigate('/login', { replace: true });
  };

  return (
    <>
      {mobileOpen && (
        <button
          type="button"
          aria-label="Close navigation"
          onClick={closeMobile}
          className="md:hidden fixed inset-0 bg-black/40 z-40"
        />
      )}

      <aside
        className={`
          fixed left-0 top-0 h-screen z-50
          bg-[#202B45] text-white
          flex flex-col
          transition-all duration-300
          ${collapsed ? 'md:w-20' : 'md:w-72'}
          w-72
          ${mobileOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'}
        `}
      >
        {/* Branding */}
        <div className="flex items-center justify-between px-5 py-6 border-b border-white/10">
          <Link
            to="/"
            onClick={closeMobile}
            className="flex items-center gap-3"
          >
            <img
              src="/gramsetu-logo.svg"
              alt="GramSetu"
              className="w-10 h-10 object-contain shrink-0"
            />

            {!collapsed && (
              <div>
                <h1 className="text-xl font-bold">GramSetu</h1>
                <p className="text-[9px] tracking-widest uppercase text-[#B9C9DF]">
                  Citizen Benefit Platform
                </p>
              </div>
            )}
          </Link>

          <button
            type="button"
            onClick={closeMobile}
            className="md:hidden p-2 rounded-lg hover:bg-white/10"
            aria-label="Close menu"
          >
            <X size={21} />
          </button>
        </div>

        {/* Main Navigation */}
        <div className="flex-1 overflow-y-auto px-3 py-6">
          {!collapsed && (
            <p className="text-[10px] uppercase tracking-[0.2em] text-white/40 px-3 mb-4">
              {labels.menu}
            </p>
          )}

          <div className="space-y-1">
            {menuItems.map((item) => {
              const Icon = item.icon;
              const active =
                item.path === '/'
                  ? location.pathname === '/'
                  : location.pathname.startsWith(item.path);

              return (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={closeMobile}
                  title={collapsed ? labels[item.key] : ''}
                  className={`
                    flex items-center gap-3 px-3 py-3 rounded-xl
                    text-sm transition
                    ${active
                      ? 'bg-[#C66B51] text-white shadow-sm'
                      : 'text-white/70 hover:bg-white/10 hover:text-white'
                    }
                    ${collapsed ? 'md:justify-center' : ''}
                  `}
                >
                  <Icon size={19} className="shrink-0" />

                  {!collapsed && (
                    <span className="font-medium">
                      {labels[item.key]}
                    </span>
                  )}
                </Link>
              );
            })}
          </div>
        </div>

        {/* Account and Language */}
        <div className="p-4 border-t border-white/10 space-y-2">

          {isLoggedIn ? (
            <button
              type="button"
              onClick={handleLogout}
              title={collapsed ? labels.logout : ''}
              className="flex w-full items-center gap-3 px-3 py-3 rounded-xl bg-[#C66B51] text-white hover:bg-[#D17D63] transition text-sm"
            >
              <LogOut size={19} />
              {!collapsed && <span>{labels.logout}</span>}
            </button>
          ) : (
            <>
              <Link
                to="/login"
                onClick={closeMobile}
                title={collapsed ? labels.login : ''}
                className="flex items-center gap-3 px-3 py-3 rounded-xl bg-[#C66B51] text-white hover:bg-[#D17D63] transition text-sm"
              >
                <LogIn size={19} />
                {!collapsed && <span>{labels.login}</span>}
              </Link>

              <Link
                to="/register"
                onClick={closeMobile}
                title={collapsed ? labels.register : ''}
                className="flex items-center gap-3 px-3 py-3 rounded-xl text-white/75 hover:bg-white/10 transition text-sm"
              >
                <UserPlus size={19} />
                {!collapsed && <span>{labels.register}</span>}
              </Link>
            </>
          )}

          {!collapsed && (
            <div className="pt-3 px-2">
              <label className="flex items-center gap-2 text-xs text-white/60 mb-2">
                <Globe size={16} />
                {labels.language}
              </label>

              <select
                value={language}
                onChange={(event) => setLanguage(event.target.value)}
                className="w-full bg-white/10 border border-white/15 rounded-xl px-3 py-3 text-sm text-white outline-none focus:border-[#D99A83]"
                aria-label="Select application language"
              >
                <option value="en" className="text-[#202B45]">
                  English
                </option>
                <option value="mr" className="text-[#202B45]">
                  मराठी
                </option>
                <option value="hi" className="text-[#202B45]">
                  हिन्दी
                </option>
              </select>
            </div>
          )}

          <button
            type="button"
            onClick={() => setCollapsed(!collapsed)}
            className="hidden md:flex w-full items-center justify-center gap-2 p-3 rounded-xl text-white/70 hover:bg-white/10 transition"
          >
            {collapsed
              ? <ChevronRight size={19} />
              : <ChevronLeft size={19} />
            }

            {!collapsed && (
              <span className="text-xs">{labels.collapse}</span>
            )}
          </button>
        </div>
      </aside>
    </>
  );
}
