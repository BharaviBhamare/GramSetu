
import {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
} from 'react';

const STORAGE_KEY = 'gramsetu_language';

export const supportedLanguages = ['en', 'mr', 'hi'];

const getInitialLanguage = () => {
  try {
    const savedLanguage = localStorage.getItem(STORAGE_KEY);

    return supportedLanguages.includes(savedLanguage)
      ? savedLanguage
      : 'en';
  } catch {
    return 'en';
  }
};

const translations = {
  en: {
    welcome: 'Your support, connected',
    heroTitle: 'A simpler way to access the support you need.',
    heroDescription: 'Discover benefits, understand your options and move forward with clear guidance.',
    privacy: 'Your information deserves careful protection.',
    backHome: 'Back to home',
    welcomeBack: 'Welcome back',
    signInTitle: 'Sign in to GramSetu',
    signInDescription: 'Continue your journey towards accessible benefits.',
    emailLabel: 'Email or mobile number',
    emailPlaceholder: 'Enter your email or mobile number',
    password: 'Password',
    passwordPlaceholder: 'Enter your password',
    signIn: 'Sign In',
    newUser: 'New to GramSetu?',
    createAccount: 'Create an account',
    exploreWithoutLogin: 'You can explore general government scheme information without creating an account.',
    showPassword: 'Show password',
    hidePassword: 'Hide password',
    language: 'Language',
  },

  mr: {
    welcome: 'तुमच्या मदतीसाठी, एकाच ठिकाणी',
    heroTitle: 'आवश्यक सरकारी योजनांचा लाभ मिळवण्याचा सोपा मार्ग.',
    heroDescription: 'योजना शोधा, तुमचे पर्याय समजून घ्या आणि योग्य मार्गदर्शनासह पुढे जा.',
    privacy: 'तुमच्या माहितीची सुरक्षितता आमच्यासाठी महत्त्वाची आहे.',
    backHome: 'मुख्यपृष्ठावर जा',
    welcomeBack: 'पुन्हा स्वागत आहे',
    signInTitle: 'GramSetu मध्ये प्रवेश करा',
    signInDescription: 'सरकारी योजनांचा लाभ मिळवण्याचा तुमचा प्रवास पुढे सुरू ठेवा.',
    emailLabel: 'ईमेल किंवा मोबाईल क्रमांक',
    emailPlaceholder: 'ईमेल किंवा मोबाईल क्रमांक टाका',
    password: 'पासवर्ड',
    passwordPlaceholder: 'तुमचा पासवर्ड टाका',
    signIn: 'प्रवेश करा',
    newUser: 'GramSetu वर नवीन आहात?',
    createAccount: 'खाते तयार करा',
    exploreWithoutLogin: 'खाते तयार न करताही तुम्ही सरकारी योजनांची सामान्य माहिती पाहू शकता.',
    showPassword: 'पासवर्ड दाखवा',
    hidePassword: 'पासवर्ड लपवा',
    language: 'भाषा',
  },

  hi: {
    welcome: 'आपकी सहायता, एक ही जगह',
    heroTitle: 'ज़रूरी सरकारी सहायता पाने का एक आसान तरीका।',
    heroDescription: 'योजनाएँ खोजें, अपने विकल्प समझें और सही मार्गदर्शन के साथ आगे बढ़ें।',
    privacy: 'आपकी जानकारी की सुरक्षा हमारे लिए महत्वपूर्ण है।',
    backHome: 'होम पर वापस जाएँ',
    welcomeBack: 'आपका फिर से स्वागत है',
    signInTitle: 'GramSetu में साइन इन करें',
    signInDescription: 'सरकारी लाभों तक पहुँचने की अपनी यात्रा जारी रखें।',
    emailLabel: 'ईमेल या मोबाइल नंबर',
    emailPlaceholder: 'अपना ईमेल या मोबाइल नंबर दर्ज करें',
    password: 'पासवर्ड',
    passwordPlaceholder: 'अपना पासवर्ड दर्ज करें',
    signIn: 'साइन इन करें',
    newUser: 'GramSetu पर नए हैं?',
    createAccount: 'खाता बनाएँ',
    exploreWithoutLogin: 'आप बिना खाता बनाए भी सरकारी योजनाओं की सामान्य जानकारी देख सकते हैं।',
    showPassword: 'पासवर्ड दिखाएँ',
    hidePassword: 'पासवर्ड छिपाएँ',
    language: 'भाषा',
  },
};

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [language, setLanguageState] = useState(getInitialLanguage);

  const setLanguage = useCallback((newLanguage) => {
    if (!supportedLanguages.includes(newLanguage)) {
      console.warn(`Unsupported GramSetu language: ${newLanguage}`);
      return;
    }

    setLanguageState(newLanguage);
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, language);
    } catch {
      // The app can still work if browser storage is unavailable.
    }

    document.documentElement.lang = language;
  }, [language]);

  // Synchronize language changes across browser tabs.
  useEffect(() => {
    const handleStorageChange = (event) => {
      if (event.key !== STORAGE_KEY || !event.newValue) return;

      if (supportedLanguages.includes(event.newValue)) {
        setLanguageState(event.newValue);
      }
    };

    window.addEventListener('storage', handleStorageChange);

    return () => {
      window.removeEventListener('storage', handleStorageChange);
    };
  }, []);

  const t = useCallback(
    (key) => {
      return (
        translations[language]?.[key] ??
        translations.en[key] ??
        key
      );
    },
    [language]
  );

  return (
    <LanguageContext.Provider
      value={{
        language,
        setLanguage,
        t,
        supportedLanguages,
      }}
    >
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);

  if (!context) {
    throw new Error(
      'useLanguage must be used inside LanguageProvider'
    );
  }

  return context;
}

export function LanguageSwitcher() {
  const { language, setLanguage, t } = useLanguage();

  return (
    <label className="inline-flex items-center gap-2 text-sm">
      <span className="text-[#202B45]/60">
        {t('language')}:
      </span>

      <select
        value={language}
        onChange={(event) => setLanguage(event.target.value)}
        aria-label="Choose application language"
        className="bg-white border border-[#202B45]/15 rounded-lg px-3 py-2 text-[#202B45] outline-none focus:border-[#7892B5]"
      >
        <option value="en">English</option>
        <option value="mr">मराठी</option>
        <option value="hi">हिन्दी</option>
      </select>
    </label>
  );
}
