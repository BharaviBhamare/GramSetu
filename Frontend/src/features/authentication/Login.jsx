
import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  Eye,
  EyeOff,
  ShieldCheck,
} from 'lucide-react';

import {
  useLanguage,
  LanguageSwitcher,
} from '../../context/LanguageContext';

import { loginUser } from '../../services/api';

export default function Login() {
  const [showPassword, setShowPassword] = useState(false);
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const { t, language } = useLanguage();
  const navigate = useNavigate();
  const location = useLocation();
  const returnTo = location.state?.from || '/dashboard';

  const messages = {
    en: {
      required: 'Please enter your email/mobile number and password.',
      failed: 'Login failed. Please check your credentials and try again.',
      unreachable: 'Cannot reach the GramSetu backend server (http://127.0.0.1:8000). Please start the backend and try again.',
      invalidInput: 'Please enter a valid email/mobile number and a password of at least 8 characters.',
    },
    mr: {
      required: 'कृपया ईमेल/मोबाईल क्रमांक आणि पासवर्ड टाका.',
      failed: 'लॉगिन अयशस्वी. तुमची माहिती तपासून पुन्हा प्रयत्न करा.',
      unreachable: 'GramSetu बॅकएंड सर्व्हरशी संपर्क होऊ शकला नाही (http://127.0.0.1:8000). कृपया बॅकएंड सुरू करा आणि पुन्हा प्रयत्न करा.',
      invalidInput: 'कृपया वैध ईमेल/मोबाईल क्रमांक आणि किमान ८ अक्षरांचा पासवर्ड टाका.',
    },
    hi: {
      required: 'कृपया ईमेल/मोबाइल नंबर और पासवर्ड दर्ज करें।',
      failed: 'लॉगिन असफल रहा। अपनी जानकारी जाँचकर फिर प्रयास करें।',
      unreachable: 'GramSetu बैकएंड सर्वर से संपर्क नहीं हो सका (http://127.0.0.1:8000)। कृपया बैकएंड शुरू करें और फिर प्रयास करें।',
      invalidInput: 'कृपया मान्य ईमेल/मोबाइल नंबर और कम से कम 8 अक्षरों का पासवर्ड दर्ज करें।',
    },
  };

  const handleLogin = async (event) => {
    event.preventDefault();
    setError('');

    if (!identifier.trim() || !password) {
      setError(messages[language].required);
      return;
    }

    try {
      setLoading(true);

      const data = await loginUser({
        identifier: identifier.trim(),
        password,
      });

      sessionStorage.setItem('gramsetu_token', data.access_token);
      sessionStorage.setItem(
        'gramsetu_user',
        JSON.stringify(data.user)
      );
      window.dispatchEvent(new Event('gramsetuAuthChanged'));

      navigate(returnTo, { replace: true });
    } catch (err) {
      if (!err.response) {
        setError(messages[language].unreachable);
      } else if (err.response.status === 422) {
        setError(messages[language].invalidInput);
      } else {
        const detail = err.response.data?.detail;
        setError(
          typeof detail === 'string'
            ? detail
            : messages[language].failed
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-[#F4EBDD] flex items-center justify-center p-5">
      <div className="w-full max-w-6xl grid md:grid-cols-2 bg-white rounded-3xl overflow-hidden shadow-xl">

        <section className="bg-[#202B45] text-[#F4EBDD] p-9 md:p-14 flex flex-col justify-between min-h-[600px]">
          <Link to="/" className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-xl bg-[#F4EBDD] text-[#202B45] flex items-center justify-center font-bold text-xl">
              G
            </div>
            <span className="text-2xl font-semibold">GramSetu</span>
          </Link>

          <div className="my-12">
            <p className="text-xs uppercase tracking-[0.25em] text-[#D99A83]">
              {t('welcome')}
            </p>

            <h1 className="text-4xl md:text-5xl font-semibold leading-tight mt-5">
              {t('heroTitle')}
            </h1>

            <p className="text-[#F4EBDD]/65 mt-6 leading-relaxed">
              {t('heroDescription')}
            </p>
          </div>

          <div className="flex items-center gap-3 text-sm text-[#F4EBDD]/60">
            <ShieldCheck size={19} />
            {t('privacy')}
          </div>
        </section>

        <section className="p-8 md:p-14 flex flex-col justify-center">
          <div className="flex justify-between items-center mb-10">
            <Link
              to="/"
              className="inline-flex items-center gap-2 text-sm text-[#202B45]/55 hover:text-[#C66B51]"
            >
              <ArrowLeft size={16} />
              {t('backHome')}
            </Link>

            <LanguageSwitcher />
          </div>

          <p className="text-xs uppercase tracking-[0.2em] text-[#C66B51] font-semibold">
            {t('welcomeBack')}
          </p>

          <h2 className="text-3xl font-semibold text-[#202B45] mt-3">
            {t('signInTitle')}
          </h2>

          <p className="text-sm text-[#202B45]/55 mt-3 mb-9">
            {t('signInDescription')}
          </p>

          <form onSubmit={handleLogin} className="space-y-6">
            <div>
              <label className="block text-sm font-medium mb-2">
                {t('emailLabel')}
              </label>

              <input
                type="text"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder={t('emailPlaceholder')}
                autoComplete="username"
                required
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-4 outline-none focus:border-[#7892B5]"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                {t('password')}
              </label>

              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={t('passwordPlaceholder')}
                  autoComplete="current-password"
                  required
                  className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-4 pr-12 outline-none focus:border-[#7892B5]"
                />

                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-4 top-1/2 -translate-y-1/2 text-[#202B45]/50"
                  aria-label={showPassword ? t('hidePassword') : t('showPassword')}
                >
                  {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
                </button>
              </div>
            </div>

            {error && (
              <p
                role="alert"
                className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-xl px-4 py-3"
              >
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-[#202B45] text-white rounded-xl py-4 font-semibold flex items-center justify-center gap-2 hover:bg-[#C66B51] transition disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {loading ? 'Please wait...' : t('signIn')}
              {!loading && <ArrowRight size={18} />}
            </button>
          </form>

          <p className="text-sm text-center text-[#202B45]/60 mt-8">
            {t('newUser')}{' '}
            <Link to="/register" className="text-[#C66B51] font-semibold">
              {t('createAccount')}
            </Link>
          </p>

          <p className="text-xs text-center text-[#202B45]/45 mt-8 leading-relaxed">
            {t('exploreWithoutLogin')}
          </p>
        </section>
      </div>
    </main>
  );
}