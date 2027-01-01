
import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ArrowLeft, ArrowRight, ShieldCheck } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import { registerUser } from '../../services/api';

const translations = {
  en: {
    tagline: 'One platform. Clearer possibilities.',
    headline: 'Your journey towards accessible support starts here.',
    description: 'Create your account to save useful information, organise your benefit journey and track your applications.',
    protection: 'Your information deserves careful protection.',
    back: 'Back to home',
    getStarted: 'Get started',
    title: 'Create your account',
    subtitle: 'Join GramSetu and make your next step clearer.',
    fullName: 'Full name',
    namePlaceholder: 'Enter your full name',
    mobile: 'Mobile number',
    mobilePlaceholder: 'Enter your mobile number',
    email: 'Email address',
    optional: 'Optional',
    emailPlaceholder: 'Enter your email',
    language: 'Preferred language',
    password: 'Create password',
    passwordPlaceholder: 'Create a password (minimum 8 characters)',
    terms: 'I agree to the Terms of Service and Privacy Policy.',
    create: 'Create Account',
    already: 'Already registered?',
    signIn: 'Sign in',
    required: 'Please fill all required fields.',
    termsError: 'Please accept the Terms and Privacy Policy.',
    failed: 'Account creation failed. Please try again.',
    loading: 'Creating account...',
  },
  mr: {
    tagline: 'एक व्यासपीठ. अधिक स्पष्ट संधी.',
    headline: 'सुलभ शासकीय सुविधांकडे तुमचा प्रवास येथून सुरू होतो.',
    description: 'उपयुक्त माहिती जतन करण्यासाठी, लाभांचा प्रवास व्यवस्थित ठेवण्यासाठी आणि अर्जांची स्थिती पाहण्यासाठी खाते तयार करा.',
    protection: 'तुमची माहिती सुरक्षित ठेवणे महत्त्वाचे आहे.',
    back: 'मुख्यपृष्ठावर परत जा',
    getStarted: 'सुरुवात करा',
    title: 'तुमचे खाते तयार करा',
    subtitle: 'GramSetu मध्ये सहभागी व्हा आणि तुमचे पुढील पाऊल सोपे करा.',
    fullName: 'पूर्ण नाव',
    namePlaceholder: 'तुमचे पूर्ण नाव लिहा',
    mobile: 'मोबाईल क्रमांक',
    mobilePlaceholder: 'तुमचा मोबाईल क्रमांक लिहा',
    email: 'ईमेल पत्ता',
    optional: 'ऐच्छिक',
    emailPlaceholder: 'तुमचा ईमेल लिहा',
    language: 'पसंतीची भाषा',
    password: 'पासवर्ड तयार करा',
    passwordPlaceholder: 'किमान ८ अक्षरांचा पासवर्ड तयार करा',
    terms: 'मी सेवा अटी आणि गोपनीयता धोरणाशी सहमत आहे.',
    create: 'खाते तयार करा',
    already: 'आधीपासून खाते आहे?',
    signIn: 'साइन इन करा',
    required: 'कृपया आवश्यक माहिती भरा.',
    termsError: 'कृपया सेवा अटी आणि गोपनीयता धोरण मान्य करा.',
    failed: 'खाते तयार झाले नाही. कृपया पुन्हा प्रयत्न करा.',
    loading: 'खाते तयार होत आहे...',
  },
  hi: {
    tagline: 'एक मंच। अधिक स्पष्ट संभावनाएँ।',
    headline: 'सुलभ सहायता की दिशा में आपकी यात्रा यहाँ से शुरू होती है।',
    description: 'उपयोगी जानकारी सहेजने, लाभ यात्रा व्यवस्थित रखने और आवेदनों की स्थिति देखने के लिए खाता बनाएँ।',
    protection: 'आपकी जानकारी की सुरक्षा महत्वपूर्ण है।',
    back: 'होम पर वापस जाएँ',
    getStarted: 'शुरू करें',
    title: 'अपना खाता बनाएँ',
    subtitle: 'GramSetu से जुड़ें और अपना अगला कदम आसान बनाएँ।',
    fullName: 'पूरा नाम',
    namePlaceholder: 'अपना पूरा नाम दर्ज करें',
    mobile: 'मोबाइल नंबर',
    mobilePlaceholder: 'अपना मोबाइल नंबर दर्ज करें',
    email: 'ईमेल पता',
    optional: 'वैकल्पिक',
    emailPlaceholder: 'अपना ईमेल दर्ज करें',
    language: 'पसंदीदा भाषा',
    password: 'पासवर्ड बनाएँ',
    passwordPlaceholder: 'कम से कम 8 अक्षरों का पासवर्ड बनाएँ',
    terms: 'मैं सेवा की शर्तों और गोपनीयता नीति से सहमत हूँ।',
    create: 'खाता बनाएँ',
    already: 'पहले से पंजीकृत हैं?',
    signIn: 'साइन इन करें',
    required: 'कृपया सभी आवश्यक जानकारी भरें।',
    termsError: 'कृपया सेवा की शर्तें और गोपनीयता नीति स्वीकार करें।',
    failed: 'खाता नहीं बना। कृपया फिर प्रयास करें।',
    loading: 'खाता बनाया जा रहा है...',
  },
};

export default function Register() {
  const { language, setLanguage } = useLanguage();
  const t = translations[language] || translations.en;
  const navigate = useNavigate();
  const location = useLocation();
  const returnTo = location.state?.from || '/dashboard';

  const [fullName, setFullName] = useState('');
  const [mobile, setMobile] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [acceptedTerms, setAcceptedTerms] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleRegister = async (event) => {
    event.preventDefault();
    setError('');

    if (!fullName.trim() || !mobile.trim() || !password) {
      setError(t.required);
      return;
    }

    if (!acceptedTerms) {
      setError(t.termsError);
      return;
    }

    if (password.length < 8) {
      setError(t.failed);
      return;
    }

    try {
      setLoading(true);

      const data = await registerUser({
        full_name: fullName.trim(),
        mobile_number: mobile.trim(),
        email: email.trim() || null,
        password,
        preferred_language: language,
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
        setError('Cannot reach the GramSetu backend server (http://127.0.0.1:8000). Please make sure the backend is running.');
      } else if (err.response.status === 422) {
        setError('Please check your name, mobile/email, and password (minimum 8 characters).');
      } else {
        const detail = err.response?.data?.detail;
        setError(
          typeof detail === 'string' ? detail : t.failed
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-[#F4EBDD] flex items-center justify-center p-5">
      <div className="w-full max-w-5xl grid md:grid-cols-2 bg-white rounded-3xl overflow-hidden shadow-xl">

        <section className="bg-[#202B45] text-[#F4EBDD] p-9 md:p-12 flex flex-col justify-between">
          <Link to="/" className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-xl bg-[#F4EBDD] text-[#202B45] flex items-center justify-center font-bold text-xl">
              G
            </div>
            <span className="text-2xl font-semibold">GramSetu</span>
          </Link>

          <div className="py-12">
            <p className="text-xs uppercase tracking-[0.2em] text-[#D99A83]">
              {t.tagline}
            </p>
            <h1 className="text-4xl font-semibold leading-tight mt-5">
              {t.headline}
            </h1>
            <p className="mt-6 text-[#F4EBDD]/65 leading-relaxed">
              {t.description}
            </p>
          </div>

          <div className="flex items-center gap-3 text-sm text-[#F4EBDD]/60">
            <ShieldCheck size={20} />
            {t.protection}
          </div>
        </section>

        <section className="p-8 md:p-12">
          <div className="flex justify-between items-center mb-8">
            <Link
              to="/"
              className="inline-flex items-center gap-2 text-sm text-[#202B45]/55 hover:text-[#C66B51]"
            >
              <ArrowLeft size={16} />
              {t.back}
            </Link>

            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              aria-label="Choose language"
              className="bg-white border border-[#202B45]/15 rounded-lg px-3 py-2 text-sm"
            >
              <option value="en">English</option>
              <option value="mr">मराठी</option>
              <option value="hi">हिन्दी</option>
            </select>
          </div>

          <p className="text-xs uppercase tracking-[0.2em] text-[#C66B51] font-semibold">
            {t.getStarted}
          </p>

          <h2 className="text-3xl font-semibold mt-3">
            {t.title}
          </h2>

          <p className="text-sm text-[#202B45]/55 mt-2 mb-7">
            {t.subtitle}
          </p>

          <form onSubmit={handleRegister} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-2">
                {t.fullName}
              </label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder={t.namePlaceholder}
                autoComplete="name"
                required
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 outline-none focus:border-[#7892B5]"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                {t.mobile}
              </label>
              <input
                type="tel"
                value={mobile}
                onChange={(e) => setMobile(e.target.value)}
                placeholder={t.mobilePlaceholder}
                autoComplete="tel"
                required
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 outline-none focus:border-[#7892B5]"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                {t.email}{' '}
                <span className="text-[#202B45]/40">
                  ({t.optional})
                </span>
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder={t.emailPlaceholder}
                autoComplete="email"
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 outline-none focus:border-[#7892B5]"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                {t.language}
              </label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 outline-none focus:border-[#7892B5]"
              >
                <option value="mr">मराठी</option>
                <option value="hi">हिन्दी</option>
                <option value="en">English</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">
                {t.password}
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={t.passwordPlaceholder}
                autoComplete="new-password"
                minLength={8}
                required
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 outline-none focus:border-[#7892B5]"
              />
            </div>

            <label className="flex items-start gap-3 text-xs text-[#202B45]/65 leading-relaxed">
              <input
                type="checkbox"
                checked={acceptedTerms}
                onChange={(e) => setAcceptedTerms(e.target.checked)}
                required
                className="mt-1 accent-[#C66B51]"
              />
              {t.terms}
            </label>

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
              {loading ? t.loading : t.create}
              {!loading && <ArrowRight size={18} />}
            </button>
          </form>

          <p className="text-sm text-center text-[#202B45]/60 mt-6">
            {t.already}{' '}
            <Link to="/login" className="text-[#C66B51] font-semibold">
              {t.signIn}
            </Link>
          </p>
        </section>
      </div>
    </main>
  );
}
