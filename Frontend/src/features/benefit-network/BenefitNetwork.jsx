
import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  Network,
  GraduationCap,
  HeartPulse,
  House,
  Tractor,
  ArrowRight,
  Sparkles,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const translations = {
  en: {
    home: 'Home',
    eyebrow: 'Benefit Network',
    heading: 'One need. Multiple possibilities.',
    description:
      'Government support can sometimes work together. Explore related areas of assistance and understand which combinations may be relevant to your situation.',
    groups: [
      {
        title: 'Education + Social Support',
        description:
          'Explore how eligible students may access educational assistance alongside relevant welfare support.',
        schemes: ['Scholarships', 'Student welfare'],
        prompt: 'Education + Social Support',
        assistantPrompt:
          'Help me understand how education and social support schemes may be connected and whether I could be eligible for related support.',
      },
      {
        title: 'Agriculture + Livelihood',
        description:
          'Discover agricultural support and livelihood opportunities that may be relevant to farming households.',
        schemes: ['Farmer assistance', 'Livelihood support'],
        prompt: 'Agriculture + Livelihood',
        assistantPrompt:
          'Help me understand how agriculture and livelihood schemes may be connected and whether I could be eligible for related support.',
      },
      {
        title: 'Housing + Essential Services',
        description:
          'Understand housing assistance and related public services available to eligible households.',
        schemes: ['Housing support', 'Public services'],
        prompt: 'Housing + Essential Services',
        assistantPrompt:
          'Help me understand how housing assistance and essential public services may be connected and whether I could be eligible for related support.',
      },
      {
        title: 'Healthcare + Social Security',
        description:
          'Explore healthcare support alongside relevant social security programmes.',
        schemes: ['Healthcare support', 'Social security'],
        prompt: 'Healthcare + Social Security',
        assistantPrompt:
          'Help me understand how healthcare and social security schemes may be connected and whether I could be eligible for related support.',
      },
    ],
    explore: 'Explore possibilities',
    bottomHeading: 'Find support based on your situation',
    bottomDescription:
      'Tell GramSetu about your needs. It can help identify potentially relevant schemes and explain whether their rules allow benefits to be combined.',
    ask: 'Ask GramSetu',
  },

  mr: {
    home: 'मुख्यपृष्ठ',
    eyebrow: 'योजना लाभ नेटवर्क',
    heading: 'एक गरज. अनेक शक्यता.',
    description:
      'काही सरकारी योजनांचे लाभ एकत्र मिळू शकतात. संबंधित सहाय्याच्या विविध क्षेत्रांचा शोध घ्या आणि कोणते लाभ तुमच्या परिस्थितीसाठी उपयुक्त ठरू शकतात हे समजून घ्या.',
    groups: [
      {
        title: 'शिक्षण + सामाजिक सहाय्य',
        description:
          'पात्र विद्यार्थ्यांना शैक्षणिक मदतीसोबत संबंधित कल्याणकारी योजनांचा लाभ कसा मिळू शकतो हे जाणून घ्या.',
        schemes: ['शिष्यवृत्ती', 'विद्यार्थी कल्याण'],
        prompt: 'शिक्षण + सामाजिक सहाय्य',
        assistantPrompt:
          'शिक्षण आणि सामाजिक सहाय्याच्या योजना एकमेकांशी कशा संबंधित असू शकतात आणि मला त्यांचा लाभ मिळू शकतो का हे समजावून सांगा.',
      },
      {
        title: 'शेती + उपजीविका',
        description:
          'शेतकरी कुटुंबांसाठी उपयुक्त ठरू शकणाऱ्या कृषी सहाय्य आणि उपजीविकेच्या संधी जाणून घ्या.',
        schemes: ['शेतकरी सहाय्य', 'उपजीविका सहाय्य'],
        prompt: 'शेती + उपजीविका',
        assistantPrompt:
          'शेती आणि उपजीविका योजनांचा एकमेकांशी काय संबंध असू शकतो आणि मला त्यांचा लाभ मिळू शकतो का हे समजावून सांगा.',
      },
      {
        title: 'निवास + मूलभूत सेवा',
        description:
          'पात्र कुटुंबांसाठी उपलब्ध असलेले घरकुल सहाय्य आणि संबंधित सार्वजनिक सेवा समजून घ्या.',
        schemes: ['घरकुल सहाय्य', 'सार्वजनिक सेवा'],
        prompt: 'निवास + मूलभूत सेवा',
        assistantPrompt:
          'घरकुल सहाय्य आणि मूलभूत सार्वजनिक सेवा यांचा संबंध समजावून सांगा आणि मला कोणत्या योजनांचा लाभ मिळू शकतो ते सांगा.',
      },
      {
        title: 'आरोग्यसेवा + सामाजिक सुरक्षा',
        description:
          'आरोग्यविषयक सहाय्यासोबत संबंधित सामाजिक सुरक्षा योजनांची माहिती मिळवा.',
        schemes: ['आरोग्य सहाय्य', 'सामाजिक सुरक्षा'],
        prompt: 'आरोग्यसेवा + सामाजिक सुरक्षा',
        assistantPrompt:
          'आरोग्यसेवा आणि सामाजिक सुरक्षा योजनांचा संबंध समजावून सांगा आणि मला त्यांचा लाभ मिळू शकतो का ते सांगा.',
      },
    ],
    explore: 'शक्यता जाणून घ्या',
    bottomHeading: 'तुमच्या परिस्थितीनुसार सहाय्य शोधा',
    bottomDescription:
      'तुमच्या गरजा GramSetu ला सांगा. तुमच्यासाठी उपयुक्त ठरू शकणाऱ्या योजना शोधण्यात आणि त्यांच्या नियमांनुसार एकापेक्षा अधिक लाभ घेता येतात का हे समजून घेण्यात ते मदत करू शकते.',
    ask: 'GramSetu ला विचारा',
  },

  hi: {
    home: 'होम',
    eyebrow: 'लाभ नेटवर्क',
    heading: 'एक ज़रूरत। कई संभावनाएँ।',
    description:
      'कुछ सरकारी योजनाओं के लाभ एक साथ मिल सकते हैं। संबंधित सहायता के क्षेत्रों को जानें और समझें कि कौन-से लाभ आपकी परिस्थिति के लिए उपयोगी हो सकते हैं।',
    groups: [
      {
        title: 'शिक्षा + सामाजिक सहायता',
        description:
          'जानें कि पात्र विद्यार्थियों को शैक्षणिक सहायता के साथ संबंधित कल्याणकारी योजनाओं का लाभ कैसे मिल सकता है।',
        schemes: ['छात्रवृत्ति', 'विद्यार्थी कल्याण'],
        prompt: 'शिक्षा + सामाजिक सहायता',
        assistantPrompt:
          'समझाइए कि शिक्षा और सामाजिक सहायता योजनाएँ एक-दूसरे से कैसे जुड़ी हो सकती हैं और क्या मैं इनके लाभ के लिए पात्र हो सकता हूँ।',
      },
      {
        title: 'कृषि + आजीविका',
        description:
          'किसान परिवारों के लिए उपयोगी कृषि सहायता और आजीविका के अवसरों के बारे में जानें।',
        schemes: ['किसान सहायता', 'आजीविका सहायता'],
        prompt: 'कृषि + आजीविका',
        assistantPrompt:
          'समझाइए कि कृषि और आजीविका योजनाएँ एक-दूसरे से कैसे जुड़ी हो सकती हैं और क्या मैं इनके लाभ के लिए पात्र हो सकता हूँ।',
      },
      {
        title: 'आवास + आवश्यक सेवाएँ',
        description:
          'पात्र परिवारों के लिए उपलब्ध आवास सहायता और संबंधित सार्वजनिक सेवाओं को समझें।',
        schemes: ['आवास सहायता', 'सार्वजनिक सेवाएँ'],
        prompt: 'आवास + आवश्यक सेवाएँ',
        assistantPrompt:
          'समझाइए कि आवास सहायता और आवश्यक सार्वजनिक सेवाएँ कैसे जुड़ी हो सकती हैं और मैं किन योजनाओं के लिए पात्र हो सकता हूँ।',
      },
      {
        title: 'स्वास्थ्य सेवा + सामाजिक सुरक्षा',
        description:
          'स्वास्थ्य सहायता के साथ संबंधित सामाजिक सुरक्षा योजनाओं के बारे में जानें।',
        schemes: ['स्वास्थ्य सहायता', 'सामाजिक सुरक्षा'],
        prompt: 'स्वास्थ्य सेवा + सामाजिक सुरक्षा',
        assistantPrompt:
          'समझाइए कि स्वास्थ्य और सामाजिक सुरक्षा योजनाएँ कैसे जुड़ी हो सकती हैं और क्या मैं इनके लाभ के लिए पात्र हो सकता हूँ।',
      },
    ],
    explore: 'संभावनाएँ जानें',
    bottomHeading: 'अपनी परिस्थिति के अनुसार सहायता खोजें',
    bottomDescription:
      'अपनी ज़रूरतें GramSetu को बताएँ। यह आपके लिए उपयोगी हो सकने वाली योजनाओं की पहचान करने और उनके नियमों के अनुसार एक से अधिक लाभ साथ मिल सकते हैं या नहीं, यह समझने में मदद कर सकता है।',
    ask: 'GramSetu से पूछें',
  },
};

const icons = [GraduationCap, Tractor, House, HeartPulse];

export default function BenefitNetwork() {
  const { language } = useLanguage();
  const content = translations[language] || translations.en;

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <header className="px-6 py-5 border-b border-[#202B45]/10">
        <div className="max-w-6xl mx-auto">
          <Link to="/" className="flex items-center gap-2 text-sm">
            <ArrowLeft size={18} />
            {content.home}
          </Link>
        </div>
      </header>

      <section className="max-w-6xl mx-auto px-6 py-14">
        <div className="flex items-center gap-3 text-[#C66B51]">
          <Network size={21} />
          <span className="text-sm font-semibold uppercase tracking-widest">
            {content.eyebrow}
          </span>
        </div>

        <h1 className="text-4xl md:text-5xl font-semibold mt-5 max-w-3xl">
          {content.heading}
        </h1>

        <p className="text-[#202B45]/60 mt-5 max-w-2xl leading-relaxed">
          {content.description}
        </p>

        <div className="grid sm:grid-cols-2 gap-6 mt-12">
          {content.groups.map((group, index) => {
            const Icon = icons[index];

            return (
              <article
                key={group.title}
                className="bg-white/80 border border-[#202B45]/10 rounded-3xl p-7 hover:-translate-y-1 transition duration-300"
              >
                <div className="w-12 h-12 rounded-2xl bg-[#7892B5]/15 text-[#7892B5] flex items-center justify-center">
                  <Icon size={24} />
                </div>

                <h2 className="text-xl font-semibold mt-6">
                  {group.title}
                </h2>

                <p className="text-sm text-[#202B45]/60 mt-3 leading-relaxed">
                  {group.description}
                </p>

                <div className="flex flex-wrap gap-2 mt-5">
                  {group.schemes.map((scheme) => (
                    <span
                      key={scheme}
                      className="text-xs bg-[#F4EBDD] px-3 py-2 rounded-full"
                    >
                      {scheme}
                    </span>
                  ))}
                </div>

                <Link
                  to="/assistant"
                  state={{
                    initialMessage: group.assistantPrompt,
                  }}
                  className="inline-flex items-center gap-2 mt-7 text-sm font-semibold text-[#C66B51]"
                >
                  {content.explore}
                  <ArrowRight size={16} />
                </Link>
              </article>
            );
          })}
        </div>

        <div className="mt-12 rounded-3xl bg-[#202B45] text-white p-8 md:p-10">
          <Sparkles size={24} className="text-[#C66B51]" />

          <h2 className="text-2xl font-semibold mt-5">
            {content.bottomHeading}
          </h2>

          <p className="text-white/65 mt-3 max-w-2xl">
            {content.bottomDescription}
          </p>

          <Link
            to="/assistant"
            className="inline-flex items-center gap-2 mt-6 bg-[#C66B51] px-6 py-3 rounded-xl font-medium"
          >
            {content.ask}
            <ArrowRight size={17} />
          </Link>
        </div>
      </section>
    </main>
  );
}
