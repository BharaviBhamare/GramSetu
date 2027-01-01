import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, ChevronLeft, ChevronRight, Sparkles } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const slides = [
  {
    id: 'pm-kisan',
    image: '/images/scheme-pm-kisan.jpg',
    link: '/assistant',
    badge: { en: 'Agriculture & Farmers', mr: 'शेती व शेतकरी', hi: 'कृषि व किसान' },
    title: {
      en: 'PM-KISAN & Namo Shetkari Support',
      mr: 'पीएम-किसान आणि नमो शेतकरी सहाय्य',
      hi: 'पीएम-किसान व कृषि सहायता योजनाएँ',
    },
    subtitle: {
      en: 'Explore direct income support, crop insurance (PMFBY), and Kisan Credit Card benefits for farming families.',
      mr: 'शेतकरी कुटुंबांसाठी थेट उत्पन्न सहाय्य, पीक विमा (PMFBY) आणि किसान क्रेडिट कार्ड लाभ पहा.',
      hi: 'किसान परिवारों के लिए प्रत्यक्ष आय सहायता, फसल बीमा (PMFBY) और किसान क्रेडिट कार्ड लाभ जानें।',
    },
    cta: { en: 'Explore Farmer Schemes', mr: 'शेतकरी योजना पहा', hi: 'किसान योजनाएँ देखें' },
    prompt: {
      en: 'I am a farmer looking for government financial assistance and crop support.',
      mr: 'मी शेतकरी आहे, मला शेतीसाठी आर्थिक मदत हवी आहे.',
      hi: 'मैं किसान हूँ, मुझे खेती के लिए सरकारी सहायता चाहिए।',
    },
  },
  {
    id: 'pmay-g',
    image: '/images/scheme-pmay-g.jpg',
    link: '/assistant',
    badge: { en: 'Housing & Shelter', mr: 'घरकुल व निवास', hi: 'आवास व घर' },
    title: {
      en: 'PMAY-G & Ramai Awas Rural Housing',
      mr: 'पीएम आवास योजना (ग्रामीण) व रमाई आवास',
      hi: 'प्रधानमंत्री आवास योजना (ग्रामीण)',
    },
    subtitle: {
      en: 'Discover verified pucca housing assistance portals and required document checklists for rural households.',
      mr: 'ग्रामीण कुटुंबांसाठी पक्क्या घरकुलाची अधिकृत पोर्टल माहिती आणि कागदपत्र यादी तपासा.',
      hi: 'ग्रामीण परिवारों के लिए पक्के आवास सहायता के आधिकारिक पोर्टल और दस्तावेज़ जाँचें।',
    },
    cta: { en: 'Explore Housing Schemes', mr: 'घरकुल योजना पहा', hi: 'आवास योजनाएँ देखें' },
    prompt: {
      en: 'I need government housing assistance to build a house.',
      mr: 'मला घरकुल योजना आणि घर बांधण्यासाठी मदत पाहिजे.',
      hi: 'मुझे घर बनाने के लिए सरकारी सहायता चाहिए।',
    },
  },
  {
    id: 'education',
    image: '/images/scheme-education.jpg',
    link: '/assistant',
    badge: { en: 'Education & Girl Child', mr: 'शिक्षण व बालिका', hi: 'शिक्षा व बालिका' },
    title: {
      en: 'MahaDBT, NSP & Lek Ladki Scholarships',
      mr: 'महाडीबीटी, एनएसपी आणि लेक लाडकी योजना',
      hi: 'महाडीबीटी, एनएसपी व बालिका छात्रवृत्ति',
    },
    subtitle: {
      en: 'Find student scholarships, fee reimbursement, and girl-child savings programmes tailored to your education stage.',
      mr: 'विद्यार्थ्यांसाठी शिष्यवृत्ती, शुल्क प्रतिपूर्ती आणि मुलींच्या भविष्यासाठी बचत योजना शोधा.',
      hi: 'विद्यार्थियों के लिए छात्रवृत्ति, शुल्क सहायता और बालिका कल्याण योजनाएँ खोजें।',
    },
    cta: { en: 'Explore Education Schemes', mr: 'शिक्षण योजना पहा', hi: 'शिक्षा योजनाएँ देखें' },
    prompt: {
      en: 'I am a student and need a scholarship for education.',
      mr: 'माझ्या मुलीच्या शिक्षणासाठी सरकारी योजना आहेत का?',
      hi: 'मुझे शिक्षा के लिए छात्रवृत्ति योजनाएँ चाहिए।',
    },
  },
  {
    id: 'pmjay',
    image: '/images/scheme-pmjay.jpg',
    link: '/assistant',
    badge: { en: 'Healthcare & Security', mr: 'आरोग्य व सुरक्षा', hi: 'स्वास्थ्य व सुरक्षा' },
    title: {
      en: 'Ayushman Bharat PM-JAY & MJPJAY',
      mr: 'आयुष्मान भारत (PM-JAY) व MJPJAY आरोग्य योजना',
      hi: 'आयुष्मान भारत PM-JAY स्वास्थ्य योजना',
    },
    subtitle: {
      en: 'Understand cashless hospitalization coverage, empanelled hospital steps, and maternity/senior security options.',
      mr: 'कॅशलेस उपचार, संलग्न रुग्णालय प्रक्रिया आणि सामाजिक सुरक्षा योजनांची माहिती मिळवा.',
      hi: 'कैशलेस अस्पताल उपचार, सूचीबद्ध अस्पताल प्रक्रिया और सामाजिक सुरक्षा विकल्प समझें।',
    },
    cta: { en: 'Explore Health Schemes', mr: 'आरोग्य योजना पहा', hi: 'स्वास्थ्य योजनाएँ देखें' },
    prompt: {
      en: 'I need free hospital treatment and health insurance for my family.',
      mr: 'माझ्या कुटुंबासाठी आरोग्य आणि मोफत उपचार योजना सांगा.',
      hi: 'मेरे परिवार के इलाज के लिए आयुष्मान स्वास्थ्य योजना चाहिए।',
    },
  },
];

export default function SchemeHeroSlider() {
  const { language } = useLanguage();
  const lang = ['en', 'mr', 'hi'].includes(language) ? language : 'en';
  const [active, setActive] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return undefined;
    const timer = window.setInterval(() => {
      setActive((prev) => (prev + 1) % slides.length);
    }, 5500);
    return () => window.clearInterval(timer);
  }, [paused]);

  const goPrev = () => setActive((prev) => (prev - 1 + slides.length) % slides.length);
  const goNext = () => setActive((prev) => (prev + 1) % slides.length);

  return (
    <section
      aria-label="Featured Government Schemes"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      className="relative mt-8 overflow-hidden rounded-3xl border border-[#202B45]/10 bg-[#202B45] shadow-md"
    >
      <div className="relative h-[300px] sm:h-[340px] md:h-[370px] w-full">
        {slides.map((slide, idx) => {
          const isCurrent = idx === active;
          return (
            <div
              key={slide.id}
              aria-hidden={!isCurrent}
              className={`absolute inset-0 transition-opacity duration-700 ease-in-out ${
                isCurrent ? 'opacity-100 z-10' : 'opacity-0 z-0 pointer-events-none'
              }`}
            >
              <img
                src={slide.image}
                alt={slide.title[lang]}
                className="h-full w-full object-cover object-center"
              />

              {/* Warm GramSetu navy gradient for crisp, accessible text readability */}
              <div className="absolute inset-0 bg-gradient-to-r from-[#202B45]/95 via-[#202B45]/75 to-[#202B45]/20" />

              <div className="absolute inset-0 flex flex-col justify-center px-7 sm:px-10 md:px-12 max-w-2xl text-white">
                <span className="inline-flex w-fit items-center gap-1.5 rounded-full bg-[#C66B51]/90 px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-white">
                  <Sparkles size={12} />
                  {slide.badge[lang]}
                </span>

                <h2 className="mt-4 text-2xl sm:text-3xl md:text-4xl font-semibold leading-tight">
                  {slide.title[lang]}
                </h2>

                <p className="mt-3 text-sm sm:text-base text-white/80 leading-relaxed max-w-xl">
                  {slide.subtitle[lang]}
                </p>

                <div className="mt-6 flex flex-wrap items-center gap-3">
                  <Link
                    to={slide.link}
                    state={{ initialMessage: slide.prompt[lang] }}
                    className="inline-flex items-center gap-2 rounded-xl bg-[#C66B51] px-5 py-2.5 text-sm font-semibold text-white hover:bg-[#D47B60] transition shadow-sm"
                  >
                    {slide.cta[lang]}
                    <ArrowRight size={16} />
                  </Link>
                </div>
              </div>
            </div>
          );
        })}

        {/* Prev / Next Controls */}
        <button
          type="button"
          onClick={goPrev}
          aria-label="Previous scheme slide"
          className="absolute left-3 top-1/2 -translate-y-1/2 z-20 hidden sm:flex h-9 w-9 items-center justify-center rounded-full bg-[#202B45]/60 text-white hover:bg-[#C66B51] transition backdrop-blur-sm"
        >
          <ChevronLeft size={19} />
        </button>

        <button
          type="button"
          onClick={goNext}
          aria-label="Next scheme slide"
          className="absolute right-3 top-1/2 -translate-y-1/2 z-20 hidden sm:flex h-9 w-9 items-center justify-center rounded-full bg-[#202B45]/60 text-white hover:bg-[#C66B51] transition backdrop-blur-sm"
        >
          <ChevronRight size={19} />
        </button>

        {/* Dot Indicators */}
        <div className="absolute bottom-4 right-6 z-20 flex items-center gap-2">
          {slides.map((slide, idx) => (
            <button
              key={slide.id}
              type="button"
              onClick={() => setActive(idx)}
              aria-label={`Show slide ${idx + 1}: ${slide.title[lang]}`}
              aria-current={idx === active}
              className={`h-2 rounded-full transition-all duration-300 ${
                idx === active ? 'w-7 bg-[#C66B51]' : 'w-2 bg-white/50 hover:bg-white/80'
              }`}
            />
          ))}
        </div>
      </div>
    </section>
  );
}
