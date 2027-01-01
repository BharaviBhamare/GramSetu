
import { useEffect, useState } from 'react';
import {
  ArrowRight,
  ClipboardList,
  Compass,
  FileCheck,
  MapPin,
  Sparkles,
  Wallet,
  Network,
  ShieldCheck,
  Clock,
} from 'lucide-react';

import { Link } from 'react-router-dom';
import { useLanguage } from '../../context/LanguageContext';
import { getSavedBenefits, getApplications, getJourneys } from '../../services/api';

const dashboardContent = {
  en: {
    personalSpace: 'Your personal space',
    heading: 'Your journey to better benefits starts here.',
    description:
      'Discover government schemes, understand your eligibility, organise documents and connect with nearby assistance — all in one place.',
    viewProfile: 'View Profile',
    nextStep: 'Your next step',
    startNeeds: 'Start with your needs',
    startDescription:
      'Tell GramSetu what kind of support you are looking for.',
    askGramSetu: 'Ask GramSetu',
    savedBenefits: 'Saved Benefits',
    oneScheme: 'One scheme saved for future reference.',
    multipleSchemes: (count) =>
      `${count} schemes saved for future reference.`,
    viewSaved: 'View saved benefits',
    applications: 'Applications',
    oneApplication: 'One application being tracked.',
    multipleApplications: (count) =>
      `${count} applications being tracked.`,
    viewApplications: 'View applications',
    explore: 'Explore GramSetu',
    whatToDo: 'What would you like to do?',
    recentActivity: 'Recent Activity',
    activityDescription:
      'Your recent GramSetu activity is synced when you are signed in.',
    activityNote: 'Synced with your authenticated GramSetu account.',
    actions: [
      {
        title: 'Discover Benefits',
        description: 'Explore government support based on your needs.',
        label: 'Explore schemes',
      },
      {
        title: 'Benefit Network',
        description:
          'Understand how different support programmes may work together.',
        label: 'Explore network',
      },
      {
        title: 'My Benefit Journey',
        description:
          'Review the steps in your benefit application journey.',
        label: 'View journey',
      },
      {
        title: 'Document Studio',
        description:
          'Review document requirements and prepare for applications.',
        label: 'Manage documents',
      },
      {
        title: 'Nearby Assistance',
        description: 'Find Aadhaar centres and Common Service Centres.',
        label: 'Find centres',
      },
      {
        title: 'DigiLocker',
        description: 'Explore secure access to your digital documents.',
        label: 'Explore DigiLocker',
      },
    ],
  },

  mr: {
    personalSpace: 'तुमचे वैयक्तिक दालन',
    heading: 'अधिक चांगल्या शासकीय लाभांकडे जाणारा तुमचा प्रवास इथून सुरू होतो.',
    description:
      'शासकीय योजना शोधा, तुमची पात्रता समजून घ्या, कागदपत्रे व्यवस्थित ठेवा आणि जवळच्या सहाय्य केंद्रांशी संपर्क साधा — हे सर्व एकाच ठिकाणी.',
    viewProfile: 'प्रोफाइल पहा',
    nextStep: 'तुमची पुढील पायरी',
    startNeeds: 'तुमच्या गरजांपासून सुरुवात करा',
    startDescription:
      'तुम्हाला कोणत्या प्रकारच्या मदतीची आवश्यकता आहे ते GramSetu ला सांगा.',
    askGramSetu: 'GramSetu ला विचारा',
    savedBenefits: 'जतन केलेले लाभ',
    oneScheme: 'एक योजना भविष्यातील संदर्भासाठी जतन केली आहे.',
    multipleSchemes: (count) =>
      `${count} योजना भविष्यातील संदर्भासाठी जतन केल्या आहेत.`,
    viewSaved: 'जतन केलेले लाभ पहा',
    applications: 'अर्ज',
    oneApplication: 'एका अर्जाचा मागोवा घेतला जात आहे.',
    multipleApplications: (count) =>
      `${count} अर्जांचा मागोवा घेतला जात आहे.`,
    viewApplications: 'अर्ज पहा',
    explore: 'GramSetu एक्सप्लोर करा',
    whatToDo: 'तुम्हाला काय करायचे आहे?',
    recentActivity: 'अलीकडील क्रियाकलाप',
    activityDescription:
      'क्रियाकलाप ट्रॅकिंग सुरू झाल्यानंतर तुमच्या अलीकडील GramSetu वरील कृती येथे दिसतील.',
    activityNote:
      'बॅकएंड इंटिग्रेशनदरम्यान क्रियाकलाप ट्रॅकिंग जोडले जाईल.',
    actions: [
      {
        title: 'लाभ शोधा',
        description: 'तुमच्या गरजांनुसार शासकीय मदत शोधा.',
        label: 'योजना एक्सप्लोर करा',
      },
      {
        title: 'लाभ नेटवर्क',
        description: 'विविध शासकीय योजना एकत्रितपणे कशा उपयोगी ठरू शकतात ते समजून घ्या.',
        label: 'नेटवर्क पहा',
      },
      {
        title: 'माझा लाभ प्रवास',
        description: 'लाभ मिळवण्याच्या प्रक्रियेतील टप्पे तपासा.',
        label: 'प्रवास पहा',
      },
      {
        title: 'कागदपत्र केंद्र',
        description: 'आवश्यक कागदपत्रे तपासा आणि अर्जासाठी तयारी करा.',
        label: 'कागदपत्रे व्यवस्थापित करा',
      },
      {
        title: 'जवळील सहाय्य केंद्रे',
        description: 'आधार केंद्रे आणि सामायिक सेवा केंद्रे शोधा.',
        label: 'केंद्रे शोधा',
      },
      {
        title: 'डिजिलॉकर',
        description: 'तुमच्या डिजिटल कागदपत्रांच्या सुरक्षित उपलब्धतेबद्दल जाणून घ्या.',
        label: 'डिजिलॉकर पहा',
      },
    ],
  },

  hi: {
    personalSpace: 'आपका व्यक्तिगत स्थान',
    heading: 'बेहतर सरकारी लाभों की ओर आपकी यात्रा यहाँ से शुरू होती है।',
    description:
      'सरकारी योजनाएँ खोजें, अपनी पात्रता समझें, दस्तावेज़ व्यवस्थित करें और नज़दीकी सहायता केंद्रों से जुड़ें — सब कुछ एक ही जगह पर।',
    viewProfile: 'प्रोफ़ाइल देखें',
    nextStep: 'आपका अगला कदम',
    startNeeds: 'अपनी ज़रूरतों से शुरुआत करें',
    startDescription:
      'GramSetu को बताएँ कि आपको किस प्रकार की सहायता चाहिए।',
    askGramSetu: 'GramSetu से पूछें',
    savedBenefits: 'सहेजे गए लाभ',
    oneScheme: 'एक योजना भविष्य के संदर्भ के लिए सहेजी गई है।',
    multipleSchemes: (count) =>
      `${count} योजनाएँ भविष्य के संदर्भ के लिए सहेजी गई हैं।`,
    viewSaved: 'सहेजे गए लाभ देखें',
    applications: 'आवेदन',
    oneApplication: 'एक आवेदन की स्थिति ट्रैक की जा रही है।',
    multipleApplications: (count) =>
      `${count} आवेदनों की स्थिति ट्रैक की जा रही है।`,
    viewApplications: 'आवेदन देखें',
    explore: 'GramSetu एक्सप्लोर करें',
    whatToDo: 'आप क्या करना चाहेंगे?',
    recentActivity: 'हाल की गतिविधियाँ',
    activityDescription:
      'गतिविधि ट्रैकिंग शुरू होने के बाद आपकी हाल की GramSetu गतिविधियाँ यहाँ दिखाई देंगी।',
    activityNote:
      'बैकएंड इंटीग्रेशन के दौरान गतिविधि ट्रैकिंग जोड़ी जाएगी।',
    actions: [
      {
        title: 'लाभ खोजें',
        description: 'अपनी ज़रूरतों के अनुसार सरकारी सहायता खोजें।',
        label: 'योजनाएँ देखें',
      },
      {
        title: 'लाभ नेटवर्क',
        description: 'समझें कि अलग-अलग सरकारी योजनाएँ एक साथ कैसे काम कर सकती हैं।',
        label: 'नेटवर्क देखें',
      },
      {
        title: 'मेरी लाभ यात्रा',
        description: 'लाभ आवेदन प्रक्रिया के विभिन्न चरणों को देखें।',
        label: 'यात्रा देखें',
      },
      {
        title: 'दस्तावेज़ केंद्र',
        description: 'ज़रूरी दस्तावेज़ों की जानकारी लें और आवेदन की तैयारी करें।',
        label: 'दस्तावेज़ व्यवस्थित करें',
      },
      {
        title: 'नज़दीकी सहायता केंद्र',
        description: 'आधार केंद्र और कॉमन सर्विस सेंटर खोजें।',
        label: 'केंद्र खोजें',
      },
      {
        title: 'डिजिलॉकर',
        description: 'अपने डिजिटल दस्तावेज़ों की सुरक्षित उपलब्धता के बारे में जानें।',
        label: 'डिजिलॉकर देखें',
      },
    ],
  },
};

const actionIcons = [
  Compass,
  Network,
  ClipboardList,
  FileCheck,
  MapPin,
  ShieldCheck,
];

const actionLinks = [
  '/schemes',
  '/benefit-network',
  '/my-journey',
  '/documents',
  '/nearby-centres',
  '/digilocker',
];

function getSavedCount() {
  try {
    const saved = JSON.parse(
      localStorage.getItem('gramsetu_saved_benefits') || '[]'
    );
    return Array.isArray(saved) ? saved.length : 0;
  } catch {
    return 0;
  }
}

function getApplicationCount() {
  try {
    const applications = JSON.parse(
      localStorage.getItem('gramsetu_applications') || '[]'
    );
    return Array.isArray(applications) ? applications.length : 0;
  } catch {
    return 0;
  }
}

export default function Dashboard() {
  const { language } = useLanguage();

  const content =
    dashboardContent[language] || dashboardContent.en;

  const [savedCount, setSavedCount] = useState(getSavedCount);
  const [applicationCount, setApplicationCount] =
    useState(getApplicationCount);
  const [activeJourneyCount, setActiveJourneyCount] = useState(0);
  const isGuest = !sessionStorage.getItem('gramsetu_token');

  useEffect(() => {
    const updateCounts = () => {
      setSavedCount(getSavedCount());
      setApplicationCount(getApplicationCount());
    };

    const syncFromBackend = async () => {
      const token = sessionStorage.getItem('gramsetu_token');
      if (!token) return;
      try {
        const [savedRes, appRes, journeyRes] = await Promise.allSettled([
          getSavedBenefits(),
          getApplications(),
          getJourneys(),
        ]);
        if (savedRes.status === 'fulfilled' && typeof savedRes.value?.total === 'number') {
          setSavedCount((prev) => Math.max(prev, savedRes.value.total));
        }
        if (appRes.status === 'fulfilled' && typeof appRes.value?.total === 'number') {
          setApplicationCount((prev) => Math.max(prev, appRes.value.total));
        }
        if (journeyRes.status === 'fulfilled' && typeof journeyRes.value?.total === 'number') {
          setActiveJourneyCount(journeyRes.value.total);
        }
      } catch {
        // Keep local counts if backend unreachable
      }
    };

    syncFromBackend();

    window.addEventListener('savedBenefitsUpdated', updateCounts);
    window.addEventListener('applicationsUpdated', updateCounts);
    window.addEventListener('storage', updateCounts);

    return () => {
      window.removeEventListener('savedBenefitsUpdated', updateCounts);
      window.removeEventListener('applicationsUpdated', updateCounts);
      window.removeEventListener('storage', updateCounts);
    };
  }, []);

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <div className="max-w-7xl mx-auto px-6 py-12 md:py-16">

        {/* Welcome */}
        <section>
          <p className="text-sm uppercase tracking-[0.2em] text-[#C66B51] font-semibold">
            {content.personalSpace}
          </p>

          <div className="flex flex-col lg:flex-row lg:items-end lg:justify-between gap-5 mt-4">
            <div>
              <h1 className="text-4xl md:text-5xl font-semibold leading-tight max-w-3xl">
                {content.heading}
              </h1>

              <p className="text-[#202B45]/60 mt-4 max-w-2xl leading-relaxed">
                {content.description}
              </p>
            </div>

            <Link
              to="/profile"
              className="inline-flex items-center gap-2 text-sm font-semibold text-[#C66B51]"
            >
              {content.viewProfile}
              <ArrowRight size={16} />
            </Link>
          </div>
        </section>

        {/* Guest mode notice */}
        {isGuest && (
          <div className="mt-8 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#7892B5]/25 bg-white/80 px-5 py-4">
            <p className="text-sm text-[#202B45]/75">
              You are browsing in Guest Mode. Sign in to sync personal journeys, documents, saved benefits, and applications across devices.
            </p>
            <Link
              to="/login"
              state={{ from: '/dashboard' }}
              className="inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-4 py-2 text-xs font-semibold text-white hover:bg-[#C66B51] transition"
            >
              Sign In
              <ArrowRight size={14} />
            </Link>
          </div>
        )}

        {/* Overview Cards */}
        <section className="mt-12 grid sm:grid-cols-2 xl:grid-cols-3 gap-5">

          {/* Next Step */}
          <div className="bg-[#202B45] text-[#F4EBDD] rounded-3xl p-7">
            <Sparkles className="text-[#D99A83]" size={26} />

            <p className="text-sm text-white/60 mt-7">
              {content.nextStep}
            </p>

            <h2 className="text-2xl font-semibold mt-2">
              {content.startNeeds}
            </h2>

            <p className="text-sm text-white/60 mt-3">
              {content.startDescription}
            </p>

            <Link
              to="/assistant"
              className="inline-flex items-center gap-2 mt-7 text-sm font-semibold hover:text-[#D99A83]"
            >
              {content.askGramSetu}
              <ArrowRight size={16} />
            </Link>
          </div>

          {/* Saved Benefits */}
          <Link
            to="/saved-benefits"
            className="block bg-white/75 border border-[#202B45]/10 rounded-3xl p-7 hover:shadow-md hover:-translate-y-1 transition duration-300"
          >
            <Wallet className="text-[#C66B51]" size={26} />

            <p className="text-sm text-[#202B45]/55 mt-7">
              {content.savedBenefits}
            </p>

            <h2 className="text-3xl font-semibold mt-2">
              {savedCount}
            </h2>

            <p className="text-sm text-[#202B45]/50 mt-3">
              {savedCount === 1
                ? content.oneScheme
                : content.multipleSchemes(savedCount)}
            </p>

            <span className="inline-flex items-center gap-2 mt-5 text-sm font-semibold">
              {content.viewSaved}
              <ArrowRight size={15} />
            </span>
          </Link>

          {/* Applications */}
          <Link
            to="/my-applications"
            className="block bg-white/75 border border-[#202B45]/10 rounded-3xl p-7 hover:shadow-md hover:-translate-y-1 transition duration-300"
          >
            <ClipboardList className="text-[#7892B5]" size={26} />

            <p className="text-sm text-[#202B45]/55 mt-7">
              {content.applications}
            </p>

            <h2 className="text-3xl font-semibold mt-2">
              {applicationCount}
            </h2>

            <p className="text-sm text-[#202B45]/50 mt-3">
              {applicationCount === 1
                ? content.oneApplication
                : content.multipleApplications(applicationCount)}
            </p>

            <span className="inline-flex items-center gap-2 mt-5 text-sm font-semibold">
              {content.viewApplications}
              <ArrowRight size={15} />
            </span>
          </Link>
        </section>

        {/* Main Features */}
        <section className="mt-16">
          <p className="text-sm uppercase tracking-[0.2em] text-[#C66B51] font-semibold">
            {content.explore}
          </p>

          <h2 className="text-3xl font-semibold mt-3">
            {content.whatToDo}
          </h2>

          <div className="grid sm:grid-cols-2 xl:grid-cols-3 gap-5 mt-8">
            {content.actions.map((action, index) => {
              const Icon = actionIcons[index];

              return (
                <Link
                  key={actionLinks[index]}
                  to={actionLinks[index]}
                  className="group block bg-white/75 border border-[#202B45]/10 rounded-3xl p-7 hover:shadow-md hover:-translate-y-1 transition duration-300"
                >
                  <div className="w-12 h-12 rounded-2xl bg-[#F4EBDD] flex items-center justify-center">
                    <Icon size={24} className="text-[#C66B51]" />
                  </div>

                  <h3 className="text-xl font-semibold mt-6">
                    {action.title}
                  </h3>

                  <p className="text-sm text-[#202B45]/60 mt-3 leading-relaxed">
                    {action.description}
                  </p>

                  <span className="inline-flex items-center gap-2 mt-6 text-sm font-semibold text-[#202B45] group-hover:text-[#C66B51] transition">
                    {action.label}
                    <ArrowRight size={16} />
                  </span>
                </Link>
              );
            })}
          </div>
        </section>

        {/* Recent Activity */}
        <section className="mt-16 bg-white/75 border border-[#202B45]/10 rounded-3xl p-7 md:p-9">
          <div className="flex items-center gap-3">
            <Clock size={22} className="text-[#C66B51]" />

            <h2 className="text-2xl font-semibold">
              {content.recentActivity}
            </h2>
          </div>

          <p className="text-sm text-[#202B45]/55 mt-5">
            {activeJourneyCount > 0
              ? `${activeJourneyCount} active benefit journey(s) synced with your account.`
              : content.activityDescription}
          </p>

          <p className="text-xs text-[#202B45]/40 mt-5">
            {content.activityNote}
          </p>
        </section>

      </div>
    </main>
  );
}
