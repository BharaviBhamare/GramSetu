
import { useEffect, useState } from 'react';
import {
  Bookmark,
  Search,
  ArrowRight,
  Compass,
  Trash2,
  FileText,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { useLanguage } from '../../context/LanguageContext';
import { getSavedBenefits as fetchSavedBenefitsApi, removeSavedBenefit } from '../../services/api';

const STORAGE_KEY = 'gramsetu_saved_benefits';

const translations = {
  en: {
    eyebrow: 'Your personal collection',
    title: 'Saved Benefits',
    description: 'Keep useful government schemes together and revisit them anytime.',
    savedSchemes: 'Saved schemes',
    emptyTitle: 'No saved benefits yet',
    emptyDescription: 'When you find a scheme that interests you, save it here to access its details easily later.',
    explore: 'Explore Benefits',
    benefit: 'Benefit',
    eligibility: 'Eligibility',
    documents: 'Documents',
    defaultBenefit: 'Refer to official scheme guidelines.',
    defaultEligibility: 'Check the official eligibility conditions.',
    defaultDocuments: 'Check the official document requirements.',
    savedReference: 'Saved for future reference',
    browserNote: 'Your saved list is stored in this browser.',
    remove: 'Remove',
    removeTitle: 'Remove saved benefit',
  },
  mr: {
    eyebrow: 'तुमचा वैयक्तिक संग्रह',
    title: 'जतन केलेले लाभ',
    description: 'उपयुक्त सरकारी योजना एकाच ठिकाणी ठेवा आणि कधीही पुन्हा पाहा.',
    savedSchemes: 'जतन केलेल्या योजना',
    emptyTitle: 'अद्याप कोणतेही लाभ जतन केलेले नाहीत',
    emptyDescription: 'तुम्हाला आवडणारी योजना सापडल्यास तिचे तपशील नंतर सहज पाहण्यासाठी ती येथे जतन करा.',
    explore: 'योजना शोधा',
    benefit: 'लाभ',
    eligibility: 'पात्रता',
    documents: 'कागदपत्रे',
    defaultBenefit: 'अधिकृत योजनेच्या मार्गदर्शक सूचनांचा संदर्भ घ्या.',
    defaultEligibility: 'अधिकृत पात्रता अटी तपासा.',
    defaultDocuments: 'अधिकृत कागदपत्रांची आवश्यकता तपासा.',
    savedReference: 'भविष्यातील संदर्भासाठी जतन केले',
    browserNote: 'तुमची जतन केलेली यादी या ब्राउझरमध्ये साठवली जाते.',
    remove: 'काढून टाका',
    removeTitle: 'जतन केलेला लाभ काढून टाका',
  },
  hi: {
    eyebrow: 'आपका व्यक्तिगत संग्रह',
    title: 'सेव किए गए लाभ',
    description: 'उपयोगी सरकारी योजनाओं को एक जगह रखें और कभी भी दोबारा देखें।',
    savedSchemes: 'सेव की गई योजनाएँ',
    emptyTitle: 'अभी तक कोई लाभ सेव नहीं किया गया',
    emptyDescription: 'जब आपको कोई उपयोगी योजना मिले, तो उसकी जानकारी बाद में आसानी से देखने के लिए उसे यहाँ सेव करें।',
    explore: 'योजनाएँ खोजें',
    benefit: 'लाभ',
    eligibility: 'पात्रता',
    documents: 'दस्तावेज़',
    defaultBenefit: 'योजना के आधिकारिक दिशानिर्देश देखें।',
    defaultEligibility: 'आधिकारिक पात्रता शर्तें जाँचें।',
    defaultDocuments: 'आधिकारिक दस्तावेज़ों की आवश्यकताएँ जाँचें।',
    savedReference: 'भविष्य के संदर्भ के लिए सेव किया गया',
    browserNote: 'आपकी सेव की गई सूची इस ब्राउज़र में संग्रहीत है।',
    remove: 'हटाएँ',
    removeTitle: 'सेव किया गया लाभ हटाएँ',
  },
};

function getSavedBenefits() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

export default function SavedBenefits() {
  const { language } = useLanguage();
  const t = translations[language] || translations.en;

  const [savedBenefits, setSavedBenefits] = useState(getSavedBenefits);

  useEffect(() => {
    let active = true;

    const loadAllSaved = () => {
      const localItems = getSavedBenefits();
      const token = sessionStorage.getItem('gramsetu_token');
      if (!token) {
        if (active) setSavedBenefits(localItems);
        return;
      }
      fetchSavedBenefitsApi()
        .then((res) => {
          if (!active) return;
          const serverItems = (res.saved_benefits || []).map((item) => ({
            id: item.scheme_id,
            scheme_id: item.scheme_id,
            fromServer: true,
            name: item.scheme_name,
            category: item.scheme_category || 'Scheme',
            type: (item.scheme_status || 'under_verification').replace(/_/g, ' '),
            description: item.description,
            benefit: item.benefit_amount ? `₹${item.benefit_amount}` : '',
          }));
          const seen = new Set(serverItems.map((s) => String(s.id)));
          const merged = [...serverItems, ...localItems.filter((p) => !seen.has(String(p.id)))];
          setSavedBenefits(merged);
        })
        .catch(() => {
          if (active) setSavedBenefits(localItems);
        });
    };

    loadAllSaved();
    window.addEventListener('savedBenefitsUpdated', loadAllSaved);
    window.addEventListener('storage', loadAllSaved);
    window.addEventListener('gramsetuAuthChanged', loadAllSaved);
    window.addEventListener('gramsetuAuthExpired', loadAllSaved);

    return () => {
      active = false;
      window.removeEventListener('savedBenefitsUpdated', loadAllSaved);
      window.removeEventListener('storage', loadAllSaved);
      window.removeEventListener('gramsetuAuthChanged', loadAllSaved);
      window.removeEventListener('gramsetuAuthExpired', loadAllSaved);
    };
  }, []);

  const removeBenefit = (id) => {
    const target = savedBenefits.find((b) => String(b.id) === String(id));
    const updatedBenefits = savedBenefits.filter(
      (benefit) => String(benefit.id) !== String(id)
    );

    if (target?.fromServer && sessionStorage.getItem('gramsetu_token')) {
      removeSavedBenefit(id).catch(() => {});
    }

    const remainingLocal = getSavedBenefits().filter((b) => String(b.id) !== String(id));
    localStorage.setItem(STORAGE_KEY, JSON.stringify(remainingLocal));
    setSavedBenefits(updatedBenefits);
    window.dispatchEvent(new Event('savedBenefitsUpdated'));
  };

  return (
    <div className="min-h-screen bg-[#F4EBDD] px-6 py-10 md:px-10">
      <div className="max-w-6xl mx-auto">

        <p className="text-sm uppercase tracking-[0.2em] text-[#C66B51] font-semibold">
          {t.eyebrow}
        </p>

        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mt-3">
          <div>
            <h1 className="text-4xl font-semibold text-[#202B45]">
              {t.title}
            </h1>

            <p className="mt-3 text-[#202B45]/65">
              {t.description}
            </p>
          </div>

          <div className="bg-white rounded-2xl px-5 py-3 border border-[#202B45]/10">
            <p className="text-xs text-[#202B45]/55">
              {t.savedSchemes}
            </p>

            <p className="text-2xl font-semibold text-[#202B45]">
              {savedBenefits.length}
            </p>
          </div>
        </div>

        {savedBenefits.length === 0 ? (
          <div className="mt-12 bg-white rounded-3xl border border-[#202B45]/10 p-10 md:p-16 text-center">
            <div className="w-16 h-16 rounded-2xl bg-[#F4EBDD] flex items-center justify-center mx-auto">
              <Bookmark size={30} className="text-[#C66B51]" />
            </div>

            <h2 className="text-2xl font-semibold text-[#202B45] mt-6">
              {t.emptyTitle}
            </h2>

            <p className="text-[#202B45]/60 max-w-md mx-auto mt-3 leading-relaxed">
              {t.emptyDescription}
            </p>

            <Link
              to="/schemes"
              className="inline-flex items-center gap-2 mt-7 px-6 py-3 rounded-xl bg-[#202B45] text-white hover:bg-[#C66B51] transition"
            >
              <Search size={17} />
              {t.explore}
              <ArrowRight size={17} />
            </Link>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 gap-5 mt-10">
            {savedBenefits.map((benefit) => (
              <div
                key={benefit.id}
                className="bg-white border border-[#202B45]/10 p-6 rounded-2xl"
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs uppercase tracking-wider text-[#C66B51] font-semibold">
                      {benefit.category} · {benefit.type}
                    </p>

                    <h3 className="font-semibold text-xl text-[#202B45] mt-2">
                      {benefit.name}
                    </h3>
                  </div>

                  <button
                    onClick={() => removeBenefit(benefit.id)}
                    className="p-2 rounded-xl text-[#202B45]/50 hover:bg-red-50 hover:text-red-600 transition"
                    aria-label={`${t.remove}: ${benefit.name}`}
                    title={t.removeTitle}
                  >
                    <Trash2 size={18} />
                  </button>
                </div>

                <p className="text-sm text-[#202B45]/65 mt-4 leading-relaxed">
                  {benefit.description}
                </p>

                <div className="mt-5 space-y-3 text-sm">
                  <div>
                    <p className="font-semibold text-[#202B45]">
                      {t.benefit}
                    </p>
                    <p className="text-[#202B45]/65 mt-1">
                      {benefit.benefit || t.defaultBenefit}
                    </p>
                  </div>

                  <div>
                    <p className="font-semibold text-[#202B45]">
                      {t.eligibility}
                    </p>
                    <p className="text-[#202B45]/65 mt-1">
                      {benefit.eligibility || t.defaultEligibility}
                    </p>
                  </div>

                  <div>
                    <p className="font-semibold text-[#202B45]">
                      {t.documents}
                    </p>
                    <p className="text-[#202B45]/65 mt-1">
                      {Array.isArray(benefit.documents)
                        ? benefit.documents.join(', ')
                        : (benefit.documents || t.defaultDocuments)}
                    </p>
                  </div>
                </div>

                <div className="mt-6 pt-4 border-t border-[#202B45]/10 flex items-center gap-2 text-sm text-[#202B45]/60">
                  <FileText size={16} />
                  {t.savedReference}
                </div>
              </div>
            ))}
          </div>
        )}

        <div className="mt-8 flex items-center gap-3 text-sm text-[#202B45]/55">
          <Compass size={18} />
          <span>{t.browserNote}</span>
        </div>

      </div>
    </div>
  );
}
