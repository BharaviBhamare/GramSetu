
import AssistantPrompt from '../assistant/AssistantPrompt';
import BenefitCategories from '../schemes/BenefitCategories';
import NearbyCentres from '../nearby-centres/NearbyCentres';
import Footer from '../../components/layout/Footer';
import SchemeHeroSlider from './SchemeHeroSlider';
import { useLanguage } from '../../context/LanguageContext';

const homeContent = {
  en: {
    tagline: 'Government support, made simpler',
    heading: 'Every benefit begins with',
    highlight: 'understanding your needs.',
    description:
      'Tell us what you need. GramSetu helps you discover relevant government support, understand eligibility and find your next step.',
  },

  mr: {
    tagline: 'सरकारी मदत, आता अधिक सोपी',
    heading: 'प्रत्येक लाभाची सुरुवात होते',
    highlight: 'तुमच्या गरजा समजून घेण्यापासून.',
    description:
      'तुमच्या गरजा आम्हाला सांगा. ग्रामसेतू तुम्हाला योग्य सरकारी योजनांचा शोध घेण्यास, पात्रता समजून घेण्यास आणि पुढील पाऊल ठरवण्यास मदत करते.',
  },

  hi: {
    tagline: 'सरकारी सहायता, अब और आसान',
    heading: 'हर लाभ की शुरुआत होती है',
    highlight: 'आपकी ज़रूरतों को समझने से।',
    description:
      'हमें बताएं कि आपको क्या चाहिए। ग्रामसेतु आपको उपयुक्त सरकारी सहायता खोजने, पात्रता समझने और अगला कदम जानने में मदद करता है।',
  },
};

export default function Home() {
  const { language } = useLanguage();

  const content = homeContent[language] || homeContent.en;

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-6 pt-20 pb-12">
        <p className="text-sm uppercase tracking-[0.25em] text-[#C66B51] font-semibold">
          {content.tagline}
        </p>

        <h1 className="mt-6 text-5xl md:text-7xl font-semibold leading-tight max-w-4xl">
          {content.heading}
          <span className="text-[#C66B51]">
            {' '}{content.highlight}
          </span>
        </h1>

        <p className="mt-7 text-lg text-[#202B45]/70 max-w-2xl leading-relaxed">
          {content.description}
        </p>

        <SchemeHeroSlider />
      </section>

      <AssistantPrompt />

      <BenefitCategories />

      <NearbyCentres />

      <Footer />

    </main>
  );
}
