
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  UserRound,
  Languages,
  Settings,
  ShieldCheck,
  FileText,
  ChevronRight,
  Save,
  CheckCircle,
} from 'lucide-react';

const PROFILE_KEY = 'gramsetu_profile';

const defaultProfile = {
  name: '',
  email: '',
  mobile: '',
  language: 'English',
  largerText: false,
  highContrast: false,
};

function getProfile() {
  try {
    return {
      ...defaultProfile,
      ...JSON.parse(localStorage.getItem(PROFILE_KEY) || '{}'),
    };
  } catch {
    return defaultProfile;
  }
}

export default function Profile() {
  const [profile, setProfile] = useState(getProfile);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
  }, [profile]);

  const updateField = (field, value) => {
    setProfile((previous) => ({
      ...previous,
      [field]: value,
    }));
    setSaved(false);
  };

  const handleSave = (event) => {
    event.preventDefault();
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
    setSaved(true);
  };

  const completedFields = [
    profile.name.trim(),
    profile.language,
  ].filter(Boolean).length;

  const completion = Math.round((completedFields / 2) * 100);

  return (
    <main className={`min-h-screen bg-[#F4EBDD] text-[#202B45] ${
      profile.largerText ? 'text-lg' : ''
    } ${profile.highContrast ? 'contrast-125' : ''}`}>
      <header className="px-6 py-5 border-b border-[#202B45]/10">
        <div className="max-w-5xl mx-auto">
          <Link to="/dashboard" className="flex items-center gap-2 text-sm">
            <ArrowLeft size={18} /> Dashboard
          </Link>
        </div>
      </header>

      <section className="max-w-5xl mx-auto px-6 py-14">

        {/* Heading */}
        <p className="text-sm uppercase tracking-widest text-[#C66B51] font-semibold">
          Account
        </p>

        <h1 className="text-4xl md:text-5xl font-semibold mt-4">
          Your Profile
        </h1>

        <p className="text-[#202B45]/60 mt-3">
          Manage your account details and personal preferences.
        </p>

        {/* Profile overview */}
        <section className="mt-10 bg-white/80 border border-[#202B45]/10 rounded-3xl p-8">
          <div className="flex items-center gap-5">
            <div className="w-16 h-16 rounded-full bg-[#7892B5]/15 text-[#7892B5] flex items-center justify-center">
              <UserRound size={30} />
            </div>

            <div>
              <h2 className="text-xl font-semibold">
                {profile.name.trim() || 'Welcome to GramSetu'}
              </h2>

              <p className="text-sm text-[#202B45]/55 mt-1">
                Citizen profile
              </p>
            </div>
          </div>

          <div className="mt-8">
            <div className="flex justify-between text-sm mb-2">
              <span className="font-medium">Profile completion</span>
              <span className="text-[#C66B51] font-semibold">
                {completion}%
              </span>
            </div>

            <div className="w-full h-2 bg-[#F4EBDD] rounded-full overflow-hidden">
              <div
                className="h-full bg-[#C66B51] rounded-full transition-all"
                style={{ width: `${completion}%` }}
              />
            </div>
          </div>
        </section>

        {/* Personal information */}
        <form onSubmit={handleSave}>
          <section className="mt-10 bg-white/80 border border-[#202B45]/10 rounded-3xl p-8">
            <h2 className="text-2xl font-semibold">
              Personal Information
            </h2>

            <p className="text-sm text-[#202B45]/55 mt-2 mb-7">
              Add or update your basic profile details.
            </p>

            <div className="grid md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-semibold mb-2">
                  Full Name
                </label>
                <input
                  type="text"
                  value={profile.name}
                  onChange={(e) => updateField('name', e.target.value)}
                  placeholder="Enter your name"
                  className="w-full px-4 py-3 rounded-xl bg-[#F4EBDD] border border-[#202B45]/10 outline-none focus:border-[#C66B51]"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">
                  Email Address
                </label>
                <input
                  type="email"
                  value={profile.email}
                  onChange={(e) => updateField('email', e.target.value)}
                  placeholder="Enter your email"
                  className="w-full px-4 py-3 rounded-xl bg-[#F4EBDD] border border-[#202B45]/10 outline-none focus:border-[#C66B51]"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">
                  Mobile Number
                </label>
                <input
                  type="tel"
                  value={profile.mobile}
                  onChange={(e) => updateField('mobile', e.target.value)}
                  placeholder="Enter mobile number"
                  className="w-full px-4 py-3 rounded-xl bg-[#F4EBDD] border border-[#202B45]/10 outline-none focus:border-[#C66B51]"
                />
                <p className="text-xs text-[#202B45]/45 mt-2">
                  Optional. No verification is performed in this demo.
                </p>
              </div>
            </div>
          </section>

          {/* Language */}
          <section id="language" className="mt-8 bg-white/80 border border-[#202B45]/10 rounded-3xl p-8">
            <div className="flex items-center gap-3">
              <Languages className="text-[#C66B51]" size={24} />
              <h2 className="text-2xl font-semibold">
                Language Preference
              </h2>
            </div>

            <p className="text-sm text-[#202B45]/55 mt-3 mb-6">
              Choose your preferred language for GramSetu.
            </p>

            <div className="grid sm:grid-cols-3 gap-4">
              {['English', 'मराठी', 'हिन्दी'].map((language) => (
                <button
                  key={language}
                  type="button"
                  onClick={() => updateField('language', language)}
                  className={`p-4 rounded-2xl border font-semibold transition ${
                    profile.language === language
                      ? 'border-[#C66B51] bg-[#C66B51]/10 text-[#C66B51]'
                      : 'border-[#202B45]/10 hover:bg-[#F4EBDD]'
                  }`}
                >
                  {language}
                  {profile.language === language && (
                    <CheckCircle size={17} className="inline ml-2" />
                  )}
                </button>
              ))}
            </div>
          </section>

          {/* Accessibility */}
          <section id="accessibility" className="mt-8 bg-white/80 border border-[#202B45]/10 rounded-3xl p-8">
            <div className="flex items-center gap-3">
              <Settings className="text-[#C66B51]" size={24} />
              <h2 className="text-2xl font-semibold">
                Accessibility
              </h2>
            </div>

            <p className="text-sm text-[#202B45]/55 mt-3 mb-6">
              Adjust the interface for a more comfortable experience.
            </p>

            <label className="flex items-center justify-between gap-4 py-4 border-b border-[#202B45]/10">
              <div>
                <p className="font-semibold">Larger text</p>
                <p className="text-sm text-[#202B45]/55 mt-1">
                  Increase the text size on this page.
                </p>
              </div>

              <input
                type="checkbox"
                checked={profile.largerText}
                onChange={(e) => updateField('largerText', e.target.checked)}
                className="w-5 h-5 accent-[#C66B51]"
              />
            </label>

            <label className="flex items-center justify-between gap-4 pt-4">
              <div>
                <p className="font-semibold">Higher contrast</p>
                <p className="text-sm text-[#202B45]/55 mt-1">
                  Increase visual contrast on this page.
                </p>
              </div>

              <input
                type="checkbox"
                checked={profile.highContrast}
                onChange={(e) => updateField('highContrast', e.target.checked)}
                className="w-5 h-5 accent-[#C66B51]"
              />
            </label>
          </section>

          {/* Save */}
          <div className="mt-8 flex flex-wrap items-center gap-4">
            <button
              type="submit"
              className="inline-flex items-center gap-2 bg-[#202B45] text-white px-7 py-3 rounded-xl hover:bg-[#C66B51] transition"
            >
              <Save size={18} />
              Save Profile
            </button>

            {saved && (
              <span className="inline-flex items-center gap-2 text-sm font-semibold text-green-700">
                <CheckCircle size={18} />
                Changes saved successfully.
              </span>
            )}
          </div>
        </form>

        {/* Privacy */}
        <section id="privacy" className="mt-10 bg-white/80 border border-[#202B45]/10 rounded-3xl p-8">
          <div className="flex items-center gap-3">
            <ShieldCheck size={24} className="text-[#7892B5]" />
            <h2 className="text-xl font-semibold">
              Privacy and Security
            </h2>
          </div>

          <p className="text-sm text-[#202B45]/60 mt-4 leading-relaxed">
            Your profile details are currently stored in this browser
            for demonstration purposes. This is not secure account
            authentication or cloud storage. Avoid entering sensitive
            identity information in this demo.
          </p>
        </section>

        {/* Dashboard */}
        <div className="mt-10 bg-[#202B45] text-white rounded-3xl p-8">
          <div className="flex items-center gap-3">
            <FileText size={22} className="text-[#C66B51]" />
            <h2 className="text-xl font-semibold">
              Your GramSetu Activity
            </h2>
          </div>

          <p className="text-sm text-white/60 mt-3">
            Access your applications, documents and benefit journey
            from one place.
          </p>

          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 mt-6 bg-[#C66B51] px-5 py-3 rounded-xl text-sm font-medium"
          >
            Open Dashboard <ChevronRight size={17} />
          </Link>
        </div>

      </section>
    </main>
  );
}
