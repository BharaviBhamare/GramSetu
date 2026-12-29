
import { ArrowUpRight, ShieldCheck } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const footerContent = {
  en: {
    description:
      'Bridging rural citizens with government information through simpler, accessible and informed journeys.',
    explore: 'Explore',
    benefits: 'Discover Benefits',
    centres: 'Nearby Centres',
    assistant: 'Ask GramSetu',
    approach: 'Our Approach',
    approachText:
      'Information should be understandable, accessible and connected to reliable sources.',
    platform: 'Explore the platform',
    copyright: 'All rights reserved.',
    tagline: 'Designed for accessible citizen services.',
  },

  mr: {
    description:
      'सोप्या, सुलभ आणि माहितीपूर्ण प्रक्रियेद्वारे ग्रामीण नागरिकांना सरकारी माहितीशी जोडणे.',
    explore: 'माहिती मिळवा',
    benefits: 'सरकारी लाभ शोधा',
    centres: 'जवळील केंद्रे',
    assistant: 'ग्रामसेतूला विचारा',
    approach: 'आमचा दृष्टिकोन',
    approachText:
      'माहिती समजण्यास सोपी, सहज उपलब्ध आणि विश्वासार्ह स्रोतांशी जोडलेली असावी.',
    platform: 'प्लॅटफॉर्म एक्सप्लोर करा',
    copyright: 'सर्व हक्क राखीव.',
    tagline: 'सुलभ नागरिक सेवांसाठी तयार केलेले.',
  },

  hi: {
    description:
      'सरल, सुलभ और जानकारीपूर्ण प्रक्रियाओं के माध्यम से ग्रामीण नागरिकों को सरकारी जानकारी से जोड़ना।',
    explore: 'जानकारी प्राप्त करें',
    benefits: 'सरकारी लाभ खोजें',
    centres: 'नज़दीकी केंद्र',
    assistant: 'ग्रामसेतु से पूछें',
    approach: 'हमारा दृष्टिकोण',
    approachText:
      'जानकारी समझने योग्य, सुलभ और विश्वसनीय स्रोतों से जुड़ी होनी चाहिए।',
    platform: 'प्लेटफ़ॉर्म देखें',
    copyright: 'सर्वाधिकार सुरक्षित।',
    tagline: 'सुलभ नागरिक सेवाओं के लिए बनाया गया।',
  },
};

export default function Footer() {
  const { language } = useLanguage();
  const content = footerContent[language] || footerContent.en;

  return (
    <footer className="bg-[#F4EBDD] border-t border-[#202B45]/10">
      <div className="max-w-7xl mx-auto px-6 py-12">

        <div className="grid md:grid-cols-3 gap-10">

          <div>
            <h2 className="text-2xl font-bold text-[#202B45]">
              GramSetu<span className="text-[#C66B51]">.</span>
            </h2>

            <p className="text-sm text-[#202B45]/60 mt-4 max-w-xs leading-relaxed">
              {content.description}
            </p>
          </div>

          <div>
            <h3 className="font-semibold mb-4">
              {content.explore}
            </h3>

            <ul className="space-y-3 text-sm text-[#202B45]/65">
              <li>
                <a href="#benefits">{content.benefits}</a>
              </li>
              <li>
                <a href="#centres">{content.centres}</a>
              </li>
              <li>
                <a href="/assistant">{content.assistant}</a>
              </li>
            </ul>
          </div>

          <div>
            <h3 className="font-semibold mb-4">
              {content.approach}
            </h3>

            <div className="flex gap-3 items-start">
              <ShieldCheck
                className="text-[#C66B51] shrink-0"
                size={21}
              />

              <p className="text-sm text-[#202B45]/65 leading-relaxed">
                {content.approachText}
              </p>
            </div>

            <a
              href="#benefits"
              className="inline-flex items-center gap-2 mt-5 text-sm font-semibold text-[#C66B51]"
            >
              {content.platform}
              <ArrowUpRight size={16} />
            </a>
          </div>

        </div>

        <div className="border-t border-[#202B45]/10 mt-12 pt-6 flex flex-col sm:flex-row justify-between gap-3 text-xs text-[#202B45]/50">
          <p>
            © 2026 GramSetu. {content.copyright}
          </p>

          <p>{content.tagline}</p>
        </div>

      </div>
    </footer>
  );
}
