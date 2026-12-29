
import { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { Menu, Globe } from 'lucide-react';
import Sidebar from './Sidebar';
import { useLanguage } from '../../context/LanguageContext';

const translations = {
  en: {
    open: 'Open navigation',
  },
  mr: {
    open: 'नेव्हिगेशन उघडा',
  },
  hi: {
    open: 'नेविगेशन खोलें',
  },
};

export default function MainLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const { language, setLanguage } = useLanguage();
  const t = translations[language] || translations.en;

  return (
    <div className="min-h-screen bg-[#F4EBDD]">

      <Sidebar
        collapsed={collapsed}
        setCollapsed={setCollapsed}
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
      />

      {/* Mobile Header */}
      <header className="md:hidden sticky top-0 z-30 bg-[#F4EBDD] border-b border-[#202B45]/10 px-4 py-3 flex items-center justify-between">

        <div className="flex items-center gap-2">
          <img
            src="/gramsetu-logo.svg"
            alt="GramSetu"
            className="w-9 h-9"
          />
          <span className="font-bold text-lg text-[#202B45]">
            GramSetu
          </span>
        </div>

        <div className="flex items-center gap-3">

          {/* Mobile Language Selector */}
          <div className="flex items-center gap-1 text-[#202B45]">
            <Globe size={17} />

            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              aria-label="Select language"
              className="bg-transparent text-sm font-medium outline-none"
            >
              <option value="en">EN</option>
              <option value="mr">मराठी</option>
              <option value="hi">हिन्दी</option>
            </select>
          </div>

          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            className="p-2 rounded-xl hover:bg-white"
            aria-label={t.open}
          >
            <Menu size={24} />
          </button>

        </div>
      </header>

      <main
        className={`min-h-screen transition-all duration-300 ${
          collapsed ? 'md:ml-20' : 'md:ml-72'
        }`}
      >
        <Outlet />
      </main>

    </div>
  );
}
