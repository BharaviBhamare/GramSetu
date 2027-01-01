
import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  GraduationCap,
  Tractor,
  House,
  BriefcaseBusiness,
  HeartPulse,
  Users,
  ArrowRight,
  Search,
  Sparkles,
  BookOpen,
  Wallet,
  ShieldCheck,
  X,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import { getSchemes, createJourney, saveBenefit } from '../../services/api';

const translations = {
  en: {
    eyebrow: 'Explore opportunities',
    title: 'Discover benefits',
    titleAccent: ' that matter.',
    intro: "Explore government support across important areas of everyday life. Find a starting point, even if you don't know the scheme name.",
    search: 'Search education, farming, housing...',
    clear: 'Clear search',
    browse: 'Browse by need',
    categories: 'Support categories',
    categoryCount: 'categories',
    sample: 'sample schemes',
    explore: 'Explore category',
    noMatch: 'No matching category found',
    tryAgain: 'Try another keyword or clear your search.',
    quick: 'Quick discovery',
    popular: 'Popular support areas',
    personal: 'Your personal benefit guide',
    question: "Don't know which scheme is right for you?",
    answer: 'Describe your situation in simple language. GramSetu can help you explore potentially relevant government support and understand the next steps.',
    ask: 'Ask GramSetu',
    disclaimer: 'Scheme information shown in this frontend preview is illustrative. Eligibility and benefits must be verified against official sources.',
    categoriesData: [
      { title: 'Education', description: 'Scholarships, student support and educational assistance.' },
      { title: 'Agriculture', description: 'Farmer support, crop assistance and agricultural benefits.' },
      { title: 'Housing', description: 'Housing support and rural development assistance.' },
      { title: 'Employment', description: 'Skill development, livelihood and employment opportunities.' },
      { title: 'Healthcare', description: 'Healthcare access and eligible medical assistance.' },
      { title: 'Social Welfare', description: 'Public support programmes for eligible citizens.' },
    ],
    popularData: ['Student scholarships', 'Farmer assistance', 'Financial support', 'Healthcare support'],
  },
  mr: {
    eyebrow: 'संधींचा शोध घ्या',
    title: 'तुमच्यासाठी उपयुक्त',
    titleAccent: ' लाभ शोधा.',
    intro: 'दैनंदिन जीवनातील महत्त्वाच्या गरजांसाठी उपलब्ध सरकारी सहाय्य जाणून घ्या. योजनेचे नाव माहीत नसले तरी सुरुवात करा.',
    search: 'शिक्षण, शेती, घरकुल शोधा...',
    clear: 'शोध पुसून टाका',
    browse: 'गरजेनुसार शोधा',
    categories: 'सहाय्याचे प्रकार',
    categoryCount: 'प्रकार',
    sample: 'नमुना योजना',
    explore: 'प्रकार पहा',
    noMatch: 'जुळणारा प्रकार सापडला नाही',
    tryAgain: 'दुसरा शब्द वापरून पहा किंवा शोध पुसून टाका.',
    quick: 'जलद शोध',
    popular: 'लोकप्रिय सहाय्य क्षेत्रे',
    personal: 'तुमचा वैयक्तिक लाभ मार्गदर्शक',
    question: 'तुमच्यासाठी कोणती योजना योग्य आहे हे माहीत नाही?',
    answer: 'तुमची परिस्थिती सोप्या भाषेत सांगा. ग्रामसेतू तुम्हाला संबंधित सरकारी सहाय्य शोधण्यात आणि पुढील पायऱ्या समजून घेण्यात मदत करू शकते.',
    ask: 'ग्रामसेतूला विचारा',
    disclaimer: 'या फ्रंटएंड पूर्वावलोकनातील योजना माहिती उदाहरणार्थ आहे. पात्रता आणि लाभ अधिकृत स्रोतांद्वारे तपासणे आवश्यक आहे.',
    categoriesData: [
      { title: 'शिक्षण', description: 'शिष्यवृत्ती, विद्यार्थी सहाय्य आणि शैक्षणिक मदत.' },
      { title: 'शेती', description: 'शेतकरी सहाय्य, पीक मदत आणि कृषी लाभ.' },
      { title: 'घरकुल', description: 'घरबांधणी सहाय्य आणि ग्रामीण विकास मदत.' },
      { title: 'रोजगार', description: 'कौशल्य विकास, उपजीविका आणि रोजगाराच्या संधी.' },
      { title: 'आरोग्यसेवा', description: 'आरोग्य सुविधा आणि पात्र वैद्यकीय सहाय्य.' },
      { title: 'सामाजिक कल्याण', description: 'पात्र नागरिकांसाठी सार्वजनिक सहाय्य योजना.' },
    ],
    popularData: ['विद्यार्थी शिष्यवृत्ती', 'शेतकरी सहाय्य', 'आर्थिक मदत', 'आरोग्य सहाय्य'],
  },
  hi: {
    eyebrow: 'अवसरों को जानें',
    title: 'अपने लिए उपयोगी',
    titleAccent: ' लाभ खोजें।',
    intro: 'दैनिक जीवन की महत्वपूर्ण जरूरतों के लिए उपलब्ध सरकारी सहायता जानें। योजना का नाम न पता हो, तब भी शुरुआत करें।',
    search: 'शिक्षा, खेती, आवास खोजें...',
    clear: 'खोज हटाएं',
    browse: 'जरूरत के अनुसार खोजें',
    categories: 'सहायता की श्रेणियां',
    categoryCount: 'श्रेणियां',
    sample: 'नमूना योजनाएं',
    explore: 'श्रेणी देखें',
    noMatch: 'कोई मिलती-जुलती श्रेणी नहीं मिली',
    tryAgain: 'दूसरा शब्द आजमाएं या खोज हटाएं।',
    quick: 'त्वरित खोज',
    popular: 'लोकप्रिय सहायता क्षेत्र',
    personal: 'आपका व्यक्तिगत लाभ मार्गदर्शक',
    question: 'समझ नहीं आ रहा कि कौन-सी योजना आपके लिए सही है?',
    answer: 'अपनी स्थिति सरल भाषा में बताएं। ग्रामसेतु संभावित सरकारी सहायता खोजने और अगले कदम समझने में मदद कर सकता है।',
    ask: 'ग्रामसेतु से पूछें',
    disclaimer: 'इस फ्रंटएंड प्रीव्यू में दिखाई गई योजना की जानकारी उदाहरण के लिए है। पात्रता और लाभ की पुष्टि आधिकारिक स्रोतों से करें।',
    categoriesData: [
      { title: 'शिक्षा', description: 'छात्रवृत्ति, विद्यार्थी सहायता और शैक्षणिक सहयोग।' },
      { title: 'कृषि', description: 'किसान सहायता, फसल सहयोग और कृषि लाभ।' },
      { title: 'आवास', description: 'आवास सहायता और ग्रामीण विकास सहयोग।' },
      { title: 'रोजगार', description: 'कौशल विकास, आजीविका और रोजगार के अवसर।' },
      { title: 'स्वास्थ्य सेवा', description: 'स्वास्थ्य सुविधाएं और पात्र चिकित्सा सहायता।' },
      { title: 'सामाजिक कल्याण', description: 'पात्र नागरिकों के लिए सार्वजनिक सहायता योजनाएं।' },
    ],
    popularData: ['छात्रवृत्ति', 'किसान सहायता', 'वित्तीय सहायता', 'स्वास्थ्य सहायता'],
  },
};

const categories = [
  { slug: 'education', keywords: 'school college scholarship students fees', count: 2, icon: GraduationCap, color: '#7892B5' },
  { slug: 'agriculture', keywords: 'farm farmers crops kisan insurance', count: 2, icon: Tractor, color: '#789276' },
  { slug: 'housing', keywords: 'home house rural shelter', count: 1, icon: House, color: '#C66B51' },
  { slug: 'employment', keywords: 'jobs work livelihood skills wages', count: 1, icon: BriefcaseBusiness, color: '#A18AB5' },
  { slug: 'healthcare', keywords: 'health hospital treatment medical', count: 1, icon: HeartPulse, color: '#C47F7F' },
  { slug: 'social-welfare', keywords: 'pension social security welfare assistance', count: 1, icon: Users, color: '#B28C5C' },
];

const popularAreas = [
  { icon: BookOpen, category: 'education' },
  { icon: Tractor, category: 'agriculture' },
  { icon: Wallet, category: 'social-welfare' },
  { icon: ShieldCheck, category: 'healthcare' },
];

export default function Schemes() {
  const [search, setSearch] = useState('');
  const [dbSchemes, setDbSchemes] = useState([]);
  const [fromCache, setFromCache] = useState(false);
  const [actionMessage, setActionMessage] = useState('');
  const [savedIds, setSavedIds] = useState(() => {
    try {
      const items = JSON.parse(localStorage.getItem('gramsetu_saved_benefits') || '[]');
      return new Set(Array.isArray(items) ? items.map((i) => String(i.id)) : []);
    } catch {
      return new Set();
    }
  });
  const { language } = useLanguage();
  const t = translations[language] || translations.en;

  useEffect(() => {
    const syncSaved = () => {
      try {
        const items = JSON.parse(localStorage.getItem('gramsetu_saved_benefits') || '[]');
        setSavedIds(new Set(Array.isArray(items) ? items.map((i) => String(i.id)) : []));
      } catch {
        setSavedIds(new Set());
      }
    };
    window.addEventListener('savedBenefitsUpdated', syncSaved);
    window.addEventListener('storage', syncSaved);
    return () => {
      window.removeEventListener('savedBenefitsUpdated', syncSaved);
      window.removeEventListener('storage', syncSaved);
    };
  }, []);

  useEffect(() => {
    let active = true;
    getSchemes({ search: search.trim() || undefined, include_unverified: true, limit: 20 })
      .then((res) => {
        if (!active) return;
        const rows = res.schemes || [];
        setDbSchemes(rows);
        setFromCache(false);
        if (!search.trim() && rows.length > 0) {
          try {
            localStorage.setItem('gramsetu_cache_schemes', JSON.stringify(rows));
          } catch {
            // ignore storage errors
          }
        }
      })
      .catch(() => {
        if (!active) return;
        try {
          const cached = JSON.parse(localStorage.getItem('gramsetu_cache_schemes') || '[]');
          if (Array.isArray(cached) && cached.length > 0) {
            setDbSchemes(cached);
            setFromCache(true);
            return;
          }
        } catch {
          // ignore
        }
        setDbSchemes([]);
        setFromCache(false);
      });
    return () => {
      active = false;
    };
  }, [search]);

  const handleSaveScheme = async (scheme) => {
    const schemeId = typeof scheme === 'object' ? scheme.scheme_id : scheme;
    // Always persist locally so Guest Mode & Saved Benefits page reflect it immediately
    if (typeof scheme === 'object') {
      try {
        const existing = JSON.parse(localStorage.getItem('gramsetu_saved_benefits') || '[]');
        const list = Array.isArray(existing) ? existing : [];
        if (!list.some((item) => String(item.id) === String(schemeId))) {
          const updated = [
            {
              id: schemeId,
              scheme_id: schemeId,
              name: scheme.scheme_name,
              category: scheme.scheme_category || 'Scheme',
              type: (scheme.scheme_status || 'under_verification').replace(/_/g, ' '),
              description: scheme.description,
              benefit: scheme.benefit_amount ? `₹${scheme.benefit_amount}` : '',
              application_url: scheme.application_url || null,
            },
            ...list,
          ];
          localStorage.setItem('gramsetu_saved_benefits', JSON.stringify(updated));
        }
      } catch {
        // ignore storage errors
      }
      window.dispatchEvent(new Event('savedBenefitsUpdated'));
    }

    if (sessionStorage.getItem('gramsetu_token')) {
      try {
        await saveBenefit(schemeId);
        setActionMessage(
          language === 'mr'
            ? 'तुमच्या खात्यात आणि जतन केलेल्या लाभांमध्ये जतन केले.'
            : language === 'hi'
            ? 'आपके खाते और सहेजे गए लाभ में सहेजा गया।'
            : 'Saved to your account and Saved Benefits.'
        );
      } catch {
        setActionMessage(
          language === 'mr'
            ? 'जतन केलेल्या लाभांमध्ये जतन केले.'
            : language === 'hi'
            ? 'सहेजे गए लाभ में सहेजा गया।'
            : 'Saved to Saved Benefits on this browser.'
        );
      }
    } else {
      setActionMessage(
        language === 'mr'
          ? 'जतन केलेल्या लाभांमध्ये जतन केले (या ब्राउझरमध्ये).'
          : language === 'hi'
          ? 'सहेजे गए लाभ में सहेजा गया (इस ब्राउज़र में)।'
          : 'Saved to Saved Benefits (sign in anytime to sync to your account).'
      );
    }
  };

  const handleStartJourney = async (schemeId) => {
    try {
      await createJourney(schemeId);
      setActionMessage('Benefit journey ready under My Journey.');
    } catch {
      setActionMessage('Sign in to start a personalized benefit journey.');
    }
  };

  const localizedCategories = categories.map((category, index) => ({
    ...category,
    title: t.categoriesData[index].title,
    description: t.categoriesData[index].description,
  }));

  const filteredCategories = useMemo(() => {
    const query = search.trim().toLowerCase();

    if (!query) return localizedCategories;

    return localizedCategories.filter((category) =>
      `${category.title} ${category.description} ${category.keywords}`
        .toLowerCase()
        .includes(query)
    );
  }, [search, language]);

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <section className="mx-auto max-w-6xl px-6 pb-16 pt-14">
        <div className="mb-12">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-[#C66B51]">
            {t.eyebrow}
          </p>

          <h1 className="mt-4 max-w-3xl text-4xl font-semibold leading-tight md:text-6xl">
            {t.title}
            <span className="text-[#C66B51]">{t.titleAccent}</span>
          </h1>

          <p className="mt-5 max-w-2xl text-base leading-relaxed text-[#202B45]/65 md:text-lg">
            {t.intro}
          </p>
        </div>

        <div className="max-w-2xl rounded-2xl border border-[#202B45]/10 bg-white px-5 py-4 shadow-sm">
          <div className="flex items-center gap-3">
            <Search size={21} className="shrink-0 text-[#C66B51]" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={t.search}
              className="w-full bg-transparent text-sm outline-none placeholder:text-[#202B45]/40"
            />

            {search && (
              <button
                onClick={() => setSearch('')}
                aria-label={t.clear}
                className="rounded-lg p-1 hover:bg-[#F4EBDD]"
              >
                <X size={18} />
              </button>
            )}
          </div>
        </div>

        <div className="mb-5 mt-12 flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="text-sm text-[#C66B51]">{t.browse}</p>
            <h2 className="mt-1 text-2xl font-semibold">{t.categories}</h2>
          </div>

          <p className="text-sm text-[#202B45]/50">
            {filteredCategories.length} {t.categoryCount}
          </p>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {filteredCategories.map((category) => {
            const Icon = category.icon;

            return (
              <Link
                to={`/schemes/${category.slug}`}
                key={category.slug}
                className="group rounded-3xl border border-[#202B45]/10 bg-white/80 p-7 transition duration-300 hover:-translate-y-1 hover:border-[#C66B51]/40 hover:shadow-lg"
              >
                <div className="flex items-start justify-between">
                  <div
                    className="flex h-12 w-12 items-center justify-center rounded-2xl"
                    style={{
                      backgroundColor: `${category.color}20`,
                      color: category.color,
                    }}
                  >
                    <Icon size={24} />
                  </div>

                  <span className="rounded-full bg-[#F4EBDD] px-3 py-1 text-xs text-[#202B45]/60">
                    {category.count} {t.sample}
                  </span>
                </div>

                <h3 className="mt-6 text-xl font-semibold">{category.title}</h3>

                <p className="mt-3 min-h-12 text-sm leading-relaxed text-[#202B45]/60">
                  {category.description}
                </p>

                <div className="mt-7 flex items-center justify-between border-t border-[#202B45]/10 pt-5 text-sm font-semibold text-[#C66B51]">
                  {t.explore}
                  <ArrowRight
                    size={18}
                    className="transition-transform group-hover:translate-x-1"
                  />
                </div>
              </Link>
            );
          })}
        </div>

        {filteredCategories.length === 0 && (
          <div className="rounded-3xl border border-[#202B45]/10 bg-white p-10 text-center">
            <Search size={30} className="mx-auto text-[#C66B51]" />
            <h3 className="mt-4 text-xl font-semibold">{t.noMatch}</h3>
            <p className="mt-2 text-sm text-[#202B45]/60">{t.tryAgain}</p>
            <button
              onClick={() => setSearch('')}
              className="mt-5 font-semibold text-[#C66B51]"
            >
              {t.clear}
            </button>
          </div>
        )}

        <section className="mt-14">
          <p className="text-sm font-semibold uppercase tracking-widest text-[#C66B51]">
            {t.quick}
          </p>
          <h2 className="mt-2 text-2xl font-semibold">{t.popular}</h2>

          <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {popularAreas.map((area, index) => {
              const Icon = area.icon;

              return (
                <Link
                  key={area.category}
                  to={`/schemes/${area.category}`}
                  className="flex items-center gap-3 rounded-2xl border border-[#202B45]/10 bg-white/70 p-4 transition hover:border-[#C66B51]/40"
                >
                  <Icon size={21} className="shrink-0 text-[#C66B51]" />
                  <span className="text-sm font-medium">
                    {t.popularData[index]}
                  </span>
                  <ArrowRight size={16} className="ml-auto shrink-0 text-[#202B45]/40" />
                </Link>
              );
            })}
          </div>
        </section>

        {dbSchemes.length > 0 ? (
          <section className="mt-14">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-2xl font-semibold">Live Scheme Records</h2>
              {fromCache && (
                <span className="rounded-full bg-[#F4EBDD] px-3 py-1 text-xs font-medium text-[#C66B51]">
                  Offline cached copy
                </span>
              )}
            </div>
            {actionMessage && (
              <p className="mt-2 text-sm text-[#C66B51]">{actionMessage}</p>
            )}
            <div className="mt-6 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
              {dbSchemes.map((s) => (
                <article
                  key={s.scheme_id}
                  className="rounded-3xl border border-[#202B45]/10 bg-white/80 p-6"
                >
                  <p className="text-xs font-semibold uppercase tracking-widest text-[#C66B51]">
                    {s.government_level} • {s.scheme_status.replace(/_/g, ' ')}
                  </p>
                  <h3 className="mt-2 text-lg font-semibold">{s.scheme_name}</h3>
                  <p className="mt-2 text-sm text-[#202B45]/60 line-clamp-3">{s.description}</p>
                  <div className="mt-5 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => handleSaveScheme(s)}
                      className={`rounded-xl border px-3 py-2 text-xs font-semibold transition ${
                        savedIds.has(String(s.scheme_id))
                          ? 'border-[#789276]/40 bg-[#789276]/10 text-[#789276]'
                          : 'border-[#202B45]/15 hover:border-[#C66B51]'
                      }`}
                    >
                      {savedIds.has(String(s.scheme_id))
                        ? language === 'mr' ? 'जतन केले' : language === 'hi' ? 'सहेजा गया' : 'Saved'
                        : language === 'mr' ? 'जतन करा' : language === 'hi' ? 'सहेजें' : 'Save'}
                    </button>
                    <button
                      type="button"
                      onClick={() => handleStartJourney(s.scheme_id)}
                      className="rounded-xl bg-[#202B45] px-3 py-2 text-xs font-semibold text-white hover:bg-[#C66B51]"
                    >
                      Start Journey
                    </button>
                    {s.application_url && (
                      <a
                        href={s.application_url}
                        target="_blank"
                        rel="noreferrer"
                        className="rounded-xl border border-[#202B45]/15 px-3 py-2 text-xs font-semibold hover:border-[#C66B51]"
                      >
                        Official Portal
                      </a>
                    )}
                  </div>
                </article>
              ))}
            </div>
          </section>
        ) : (
          <section className="mt-14 rounded-3xl border border-[#202B45]/10 bg-white/75 p-6">
            <p className="text-sm font-semibold text-[#202B45]">
              Live Scheme Database Status
            </p>
            <p className="mt-1 text-xs text-[#202B45]/60">
              No verified government scheme records are currently loaded in the database. Category previews above remain available for exploration.
            </p>
          </section>
        )}

        <section className="relative mt-14 overflow-hidden rounded-[2rem] bg-[#202B45] p-8 text-white md:p-12">
          <div className="relative z-10 max-w-2xl">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10">
              <Sparkles size={24} className="text-[#E6A18B]" />
            </div>

            <p className="mt-7 text-sm font-semibold uppercase tracking-widest text-[#E6A18B]">
              {t.personal}
            </p>

            <h2 className="mt-3 text-3xl font-semibold leading-tight md:text-4xl">
              {t.question}
            </h2>

            <p className="mt-4 max-w-xl leading-relaxed text-white/65">
              {t.answer}
            </p>

            <Link
              to="/assistant"
              state={{
                initialMessage:
                  language === 'mr'
                    ? 'माझ्या गरजांनुसार सरकारी योजना शोधण्यात मला मदत करा.'
                    : language === 'hi'
                      ? 'मेरी जरूरतों के अनुसार सरकारी योजनाएं खोजने में मेरी मदद करें।'
                      : 'Help me discover government schemes based on my needs.',
              }}
              className="mt-7 inline-flex items-center gap-3 rounded-xl bg-[#C66B51] px-6 py-3 font-semibold transition hover:bg-[#D47B60]"
            >
              {t.ask}
              <ArrowRight size={18} />
            </Link>
          </div>

          <Sparkles
            size={180}
            className="absolute -bottom-12 -right-8 text-white/[0.04]"
          />
        </section>

        <p className="mt-8 text-center text-xs leading-relaxed text-[#202B45]/45">
          {t.disclaimer}
        </p>
      </section>
    </main>
  );
}
