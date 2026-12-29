
import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Globe,
  Menu,
  X,
  ArrowUpRight,
  ChevronDown,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const translations = {
  en: {
    tagline: 'Citizen Benefit Platform',
    home: 'Home',
    benefits: 'Discover Benefits',
    network: 'Benefit Network',
    journey: 'My Journey',
    documents: 'Documents',
    centres: 'Nearby Centres',
    dashboard: 'My Dashboard',
    profile: 'My Profile',
    signIn: 'Sign in',
    open: 'Open menu',
    close: 'Close menu',
  },
  mr: {
    tagline: 'नागरिक लाभ व्यासपीठ',
    home: 'मुख्यपृष्ठ',
    benefits: 'शासकीय लाभ शोधा',
    network: 'लाभ जोडणी',
    journey: 'माझा प्रवास',
    documents: 'कागदपत्रे',
    centres: 'जवळची केंद्रे',
    dashboard: 'माझे डॅशबोर्ड',
    profile: 'माझे प्रोफाइल',
    signIn: 'साइन इन',
    open: 'मेनू उघडा',
    close: 'मेनू बंद करा',
  },
  hi: {
    tagline: 'नागरिक लाभ मंच',
    home: 'होम',
    benefits: 'लाभ खोजें',
    network: 'लाभ नेटवर्क',
    journey: 'मेरी यात्रा',
    documents: 'दस्तावेज़',
    centres: 'नज़दीकी केंद्र',
    dashboard: 'मेरा डैशबोर्ड',
    profile: 'मेरी प्रोफ़ाइल',
    signIn: 'साइन इन',
    open: 'मेनू खोलें',
    close: 'मेनू बंद करें',
  },
};

export default function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const location = useLocation();
  const { language, setLanguage } = useLanguage();

  const t = translations[language] || translations.en;

  const navLinks = [
    { label: t.home, path: '/' },
    { label: t.benefits, path: '/schemes' },
    { label: t.network, path: '/benefit-network' },
    { label: t.journey, path: '/my-journey' },
    { label: t.documents, path: '/documents' },
    { label: t.centres, path: '/nearby-centres' },
  ];

  const isActive = (path) =>
    path === '/'
      ? location.pathname === '/'
      : location.pathname.startsWith(path);

  const handleLanguageChange = (e) => {
    setLanguage(e.target.value);
  };

  return (
    <header className="sticky top-0 z-50 w-full bg-[#F4EBDD]/95 backdrop-blur-md border-b border-[#202B45]/10">
      <nav className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">

        {/* Branding */}
        <Link
          to="/"
          onClick={() => setMenuOpen(false)}
          className="flex items-center gap-3 shrink-0"
        >
          <img
            src="/gramsetu-logo.svg"
            alt="GramSetu Logo"
            className="w-12 h-12 object-contain"
          />

          <div>
            <h1 className="text-xl font-bold tracking-tight text-[#202B45]">
              GramSetu
            </h1>
            <p className="text-[10px] tracking-[0.18em] uppercase text-[#7892B5]">
              {t.tagline}
            </p>
          </div>
        </Link>

        {/* Desktop Navigation */}
        <div className="hidden xl:flex items-center gap-6 text-sm font-medium text-[#202B45]/75">
          {navLinks.map((link) => (
            <Link
              key={link.path}
              to={link.path}
              className={`transition hover:text-[#C66B51] ${
                isActive(link.path)
                  ? 'text-[#C66B51] font-semibold'
                  : ''
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>

        {/* Actions */}
        <div className="flex items-center gap-3">

          <div className="hidden sm:flex items-center gap-2 text-sm font-medium text-[#202B45]">
            <Globe size={17} />

            <select
              value={language}
              onChange={handleLanguageChange}
              aria-label="Select language"
              className="bg-transparent outline-none cursor-pointer"
            >
              <option value="en">English</option>
              <option value="mr">मराठी</option>
              <option value="hi">हिन्दी</option>
            </select>

            <ChevronDown size={14} className="pointer-events-none -ml-1" />
          </div>

          <Link
            to="/login"
            className="hidden sm:flex items-center gap-2 bg-[#202B45] text-white px-5 py-3 rounded-full text-sm hover:bg-[#C66B51] transition"
          >
            {t.signIn} <ArrowUpRight size={16} />
          </Link>

          {/* Mobile Menu Button */}
          <button
            type="button"
            onClick={() => setMenuOpen(!menuOpen)}
            className="xl:hidden p-2 rounded-xl hover:bg-white/60"
            aria-label={menuOpen ? t.close : t.open}
          >
            {menuOpen ? <X size={23} /> : <Menu size={23} />}
          </button>
        </div>
      </nav>

      {/* Mobile Navigation */}
      {menuOpen && (
        <div className="xl:hidden border-t border-[#202B45]/10 bg-[#F4EBDD] px-6 py-5">
          <div className="flex flex-col gap-1">

            {navLinks.map((link) => (
              <Link
                key={link.path}
                to={link.path}
                onClick={() => setMenuOpen(false)}
                className={`px-4 py-3 rounded-xl text-sm font-medium transition ${
                  isActive(link.path)
                    ? 'bg-white text-[#C66B51]'
                    : 'text-[#202B45] hover:bg-white/60'
                }`}
              >
                {link.label}
              </Link>
            ))}

            <Link
              to="/dashboard"
              onClick={() => setMenuOpen(false)}
              className="px-4 py-3 rounded-xl text-sm font-medium hover:bg-white/60"
            >
              {t.dashboard}
            </Link>

            <Link
              to="/profile"
              onClick={() => setMenuOpen(false)}
              className="px-4 py-3 rounded-xl text-sm font-medium hover:bg-white/60"
            >
              {t.profile}
            </Link>

            {/* Mobile Language Selector */}
            <div className="flex items-center gap-3 px-4 py-3 mt-2 border-t border-[#202B45]/10">
              <Globe size={18} />

              <select
                value={language}
                onChange={handleLanguageChange}
                aria-label="Select language"
                className="flex-1 bg-transparent text-sm font-medium outline-none"
              >
                <option value="en">English</option>
                <option value="mr">मराठी</option>
                <option value="hi">हिन्दी</option>
              </select>
            </div>

            <Link
              to="/login"
              onClick={() => setMenuOpen(false)}
              className="mt-3 bg-[#202B45] text-white text-center px-5 py-3 rounded-xl text-sm"
            >
              {t.signIn}
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
