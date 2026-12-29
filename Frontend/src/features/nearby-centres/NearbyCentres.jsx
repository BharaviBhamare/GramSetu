
import { Link } from 'react-router-dom';
import {
  MapPin,
  Fingerprint,
  Building2,
  ArrowUpRight,
  Navigation,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const content = {
  en: {
    eyebrow: 'Help beyond your screen',
    heading: 'Sometimes, the next step is closer than you think.',
    description:
      'Discover nearby authorised service centres and find assistance when you need in-person support.',
    explore: 'Explore nearby centres',
    services: [
      {
        title: 'Aadhaar Seva Kendra',
        description: 'Find authorised centres for Aadhaar enrolment and updates.',
        label: 'Identity Services',
      },
      {
        title: 'Common Service Centre',
        description: 'Find nearby CSCs for assisted access to public services.',
        label: 'Citizen Services',
      },
    ],
  },

  mr: {
    eyebrow: 'तुमच्या स्क्रीनच्या पलीकडील मदत',
    heading: 'कधी कधी पुढचे पाऊल तुमच्या अपेक्षेपेक्षा जवळ असते.',
    description:
      'तुमच्या जवळील अधिकृत सेवा केंद्रे शोधा आणि प्रत्यक्ष मदतीची गरज असल्यास सहाय्य मिळवा.',
    explore: 'जवळील केंद्रे शोधा',
    services: [
      {
        title: 'आधार सेवा केंद्र',
        description: 'आधार नोंदणी आणि माहिती अद्ययावत करण्यासाठी अधिकृत केंद्रे शोधा.',
        label: 'ओळख सेवा',
      },
      {
        title: 'कॉमन सर्व्हिस सेंटर',
        description: 'सार्वजनिक सेवा मिळवण्यासाठी जवळील CSC केंद्रे शोधा.',
        label: 'नागरिक सेवा',
      },
    ],
  },

  hi: {
    eyebrow: 'आपकी स्क्रीन से आगे भी सहायता',
    heading: 'कभी-कभी अगला कदम आपकी सोच से भी करीब होता है।',
    description:
      'अपने आस-पास के अधिकृत सेवा केंद्र खोजें और व्यक्तिगत सहायता की आवश्यकता होने पर मदद प्राप्त करें।',
    explore: 'नज़दीकी केंद्र खोजें',
    services: [
      {
        title: 'आधार सेवा केंद्र',
        description: 'आधार नामांकन और जानकारी अपडेट करने के लिए अधिकृत केंद्र खोजें।',
        label: 'पहचान सेवाएँ',
      },
      {
        title: 'कॉमन सर्विस सेंटर',
        description: 'सार्वजनिक सेवाओं के लिए अपने नज़दीकी CSC केंद्र खोजें।',
        label: 'नागरिक सेवाएँ',
      },
    ],
  },
};

const serviceIcons = [Fingerprint, Building2];
const serviceTypes = ['aadhaar', 'csc'];

export default function NearbyCentres() {
  const { language } = useLanguage();
  const translated = content[language] || content.en;

  return (
    <section
      id="centres"
      className="mt-12 bg-[#202B45] py-20 text-[#F4EBDD]"
    >
      <div className="mx-auto max-w-7xl px-6">
        <div className="max-w-2xl">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-[#D99A83]">
            {translated.eyebrow}
          </p>

          <h2 className="mt-4 text-3xl font-semibold leading-tight md:text-5xl">
            {translated.heading}
          </h2>

          <p className="mt-5 leading-relaxed text-[#F4EBDD]/65">
            {translated.description}
          </p>
        </div>

        <div className="mt-12 grid gap-6 md:grid-cols-2">
          {translated.services.map((service, index) => {
            const Icon = serviceIcons[index];

            return (
              <article
                key={serviceTypes[index]}
                className="rounded-2xl border border-white/15 p-7 transition hover:border-[#D99A83]/50 hover:bg-white/5 md:p-9"
              >
                <div className="flex items-start justify-between">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#F4EBDD]/10">
                    <Icon size={24} />
                  </div>

                  <ArrowUpRight
                    size={21}
                    className="text-[#D99A83]"
                  />
                </div>

                <p className="mt-8 text-xs uppercase tracking-widest text-[#D99A83]">
                  {service.label}
                </p>

                <h3 className="mt-2 text-2xl font-semibold">
                  {service.title}
                </h3>

                <p className="mt-3 text-sm leading-relaxed text-[#F4EBDD]/60">
                  {service.description}
                </p>

                <Link
                  to="/nearby-centres"
                  state={{ centreType: serviceTypes[index] }}
                  className="mt-7 inline-flex items-center gap-2 rounded-xl bg-[#F4EBDD]/10 px-4 py-3 text-sm font-semibold text-[#F4EBDD] transition hover:bg-[#C66B51]"
                >
                  <MapPin size={17} />
                  {translated.explore}
                  <Navigation size={15} />
                </Link>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}
