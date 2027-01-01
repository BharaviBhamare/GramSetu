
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

import { useLanguage } from '../../context/LanguageContext';
import {
  getCitizenProfile,
  createCitizenProfile,
  updateCitizenProfile,
} from '../../services/api';

const PROFILE_KEY = 'gramsetu_profile';

const LANGUAGE_TO_CODE = { English: 'en', 'मराठी': 'mr', 'हिन्दी': 'hi' };
const CODE_TO_LANGUAGE = { en: 'English', mr: 'मराठी', hi: 'हिन्दी' };

const defaultProfile = {
  name: '',
  email: '',
  mobile: '',
  state: '',
  district: '',
  occupation: '',
  annual_income: '',
  is_farmer: false,
  language: 'English',
  largerText: false,
  highContrast: false,
};

function getProfile() {
  try {
    const saved = JSON.parse(localStorage.getItem(PROFILE_KEY) || '{}');
    const user = JSON.parse(sessionStorage.getItem('gramsetu_user') || 'null');
    return {
      ...defaultProfile,
      ...saved,
      name: saved.name || user?.full_name || '',
      email: saved.email || user?.email || '',
      mobile: saved.mobile || user?.mobile_number || '',
      language: saved.language || CODE_TO_LANGUAGE[user?.preferred_language] || 'English',
    };
  } catch {
    return defaultProfile;
  }
}

export default function Profile() {
  const { setLanguage } = useLanguage();
  const [profile, setProfile] = useState(getProfile);
  const [saved, setSaved] = useState(false);
  const [hasServerProfile, setHasServerProfile] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const isGuest = !sessionStorage.getItem('gramsetu_token');

  useEffect(() => {
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
  }, [profile]);

  // Hydrate profile from authenticated backend session
  useEffect(() => {
    const token = sessionStorage.getItem('gramsetu_token');
    if (!token) return;
    let active = true;

    getCitizenProfile()
      .then((serverProfile) => {
        if (!active || !serverProfile) return;
        setHasServerProfile(true);
        setProfile((prev) => ({
          ...prev,
          name: serverProfile.full_name || prev.name,
          state: serverProfile.state || prev.state,
          district: serverProfile.district || prev.district,
          occupation: serverProfile.occupation || prev.occupation,
          annual_income:
            serverProfile.annual_income != null
              ? String(serverProfile.annual_income)
              : prev.annual_income,
          is_farmer: Boolean(serverProfile.is_farmer),
        }));
      })
      .catch(() => {
        // 404 means user hasn't created citizen_profile yet — keep local state
      });

    return () => {
      active = false;
    };
  }, []);

  const updateField = (field, value) => {
    setProfile((previous) => ({
      ...previous,
      [field]: value,
    }));
    if (field === 'language' && LANGUAGE_TO_CODE[value]) {
      setLanguage(LANGUAGE_TO_CODE[value]);
    }
    setSaved(false);
    setError('');
  };

  const handleSave = async (event) => {
    event.preventDefault();
    setError('');
    setSaved(false);
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));

    const token = sessionStorage.getItem('gramsetu_token');
    if (!token) {
      setError('Please sign in to save your personal profile to your account.');
      return;
    }
    if (!profile.name.trim()) {
      setError('Please enter your full name before saving.');
      return;
    }

    setSaving(true);
    try {
      const payload = {
        full_name: profile.name.trim(),
        state: profile.state.trim() || null,
        district: profile.district.trim() || null,
        occupation: profile.occupation.trim() || null,
        annual_income:
          profile.annual_income !== '' && !Number.isNaN(Number(profile.annual_income))
            ? Number(profile.annual_income)
            : null,
        is_farmer: Boolean(profile.is_farmer),
      };
      if (hasServerProfile) {
        await updateCitizenProfile(payload);
      } else {
        await createCitizenProfile(payload);
        setHasServerProfile(true);
      }
      setSaved(true);
    } catch (err) {
      if (err.response?.status === 409) {
        try {
          await updateCitizenProfile({
            full_name: profile.name.trim(),
            state: profile.state.trim() || null,
            district: profile.district.trim() || null,
            occupation: profile.occupation.trim() || null,
            annual_income:
              profile.annual_income !== '' && !Number.isNaN(Number(profile.annual_income))
                ? Number(profile.annual_income)
                : null,
            is_farmer: Boolean(profile.is_farmer),
          });
          setHasServerProfile(true);
          setSaved(true);
        } catch {
          setError('Saved locally, but could not sync profile with server.');
        }
      } else {
        setError('Saved locally, but could not sync profile with server.');
      }
    } finally {
      setSaving(false);
    }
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

        {isGuest && (
          <div className="mt-8 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#7892B5]/25 bg-white/80 px-5 py-4">
            <p className="text-sm text-[#202B45]/75">
              You are viewing Profile in Guest Mode. Sign in or create an account to save your personal information securely.
            </p>
            <div className="flex gap-2">
              <Link
                to="/login"
                state={{ from: '/profile' }}
                className="rounded-xl bg-[#202B45] px-4 py-2 text-xs font-semibold text-white hover:bg-[#C66B51] transition"
              >
                Sign In
              </Link>
              <Link
                to="/register"
                state={{ from: '/profile' }}
                className="rounded-xl border border-[#202B45]/15 bg-white px-4 py-2 text-xs font-semibold text-[#202B45] hover:border-[#C66B51] transition"
              >
                Create Account
              </Link>
            </div>
          </div>
        )}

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
                  Used for sign-in and account recovery.
                </p>
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">
                  State
                </label>
                <input
                  type="text"
                  value={profile.state}
                  onChange={(e) => updateField('state', e.target.value)}
                  placeholder="e.g. Maharashtra"
                  className="w-full px-4 py-3 rounded-xl bg-[#F4EBDD] border border-[#202B45]/10 outline-none focus:border-[#C66B51]"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">
                  District
                </label>
                <input
                  type="text"
                  value={profile.district}
                  onChange={(e) => updateField('district', e.target.value)}
                  placeholder="e.g. Pune"
                  className="w-full px-4 py-3 rounded-xl bg-[#F4EBDD] border border-[#202B45]/10 outline-none focus:border-[#C66B51]"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">
                  Occupation
                </label>
                <input
                  type="text"
                  value={profile.occupation}
                  onChange={(e) => updateField('occupation', e.target.value)}
                  placeholder="e.g. farmer, student"
                  className="w-full px-4 py-3 rounded-xl bg-[#F4EBDD] border border-[#202B45]/10 outline-none focus:border-[#C66B51]"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold mb-2">
                  Annual Income (INR)
                </label>
                <input
                  type="number"
                  min="0"
                  value={profile.annual_income}
                  onChange={(e) => updateField('annual_income', e.target.value)}
                  placeholder="e.g. 150000"
                  className="w-full px-4 py-3 rounded-xl bg-[#F4EBDD] border border-[#202B45]/10 outline-none focus:border-[#C66B51]"
                />
              </div>

              <label className="flex items-center gap-3 pt-2">
                <input
                  type="checkbox"
                  checked={Boolean(profile.is_farmer)}
                  onChange={(e) => updateField('is_farmer', e.target.checked)}
                  className="w-5 h-5 accent-[#C66B51]"
                />
                <span className="text-sm font-medium">I am a farmer</span>
              </label>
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
              disabled={saving}
              className="inline-flex items-center gap-2 bg-[#202B45] text-white px-7 py-3 rounded-xl hover:bg-[#C66B51] transition disabled:opacity-50"
            >
              <Save size={18} />
              {saving ? 'Saving...' : 'Save Profile'}
            </button>

            {saved && (
              <span className="inline-flex items-center gap-2 text-sm font-semibold text-green-700">
                <CheckCircle size={18} />
                Changes saved successfully.
              </span>
            )}

            {error && (
              <span className="text-sm text-[#C66B51]">
                {error}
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
            When signed in, your profile details are synced securely to your
            GramSetu PostgreSQL account. Do not enter Aadhaar, PAN, or OTP
            credentials on unverified third-party portals.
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
