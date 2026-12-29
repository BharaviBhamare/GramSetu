
import {
  Sprout,
  GraduationCap,
  House,
  BriefcaseBusiness,
  HeartPulse,
  Users,
  ArrowUpRight,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const content = {
  en: {
    eyebrow: 'Explore possibilities',
    heading: 'Find support for what matters.',
    description:
      'Explore government support based on your needs, life situation and goals.',
    categories: [
      { title: 'Agriculture', subtitle: 'Support for farmers and farming activities' },
      { title: 'Education', subtitle: 'Scholarships and student assistance' },
      { title: 'Housing', subtitle: 'Housing and essential living support' },
      { title: 'Employment', subtitle: 'Skills, jobs and livelihood opportunities' },
      { title: 'Healthcare', subtitle: 'Health coverage and medical assistance' },
      { title: 'Social Welfare', subtitle: 'Support for families and communities' },
    ],
  },

  mr: {
    eyebrow: 'नवीन संधी शोधा',
    heading: 'तुमच्या गरजांसाठी योग्य मदत शोधा.',
    description:
      'तुमच्या गरजा, जीवनातील परिस्थिती आणि उद्दिष्टांनुसार सरकारी योजनांचा शोध घ्या.',
    categories: [
      { title: 'शेती', subtitle: 'शेतकरी आणि शेतीसाठी सरकारी मदत' },
      { title: 'शिक्षण', subtitle: 'शिष्यवृत्ती आणि विद्यार्थ्यांसाठी सहाय्य' },
      { title: 'निवास', subtitle: 'घरकुल आणि आवश्यक निवास सुविधा' },
      { title: 'रोजगार', subtitle: 'कौशल्य विकास, नोकरी आणि उपजीविकेच्या संधी' },
      { title: 'आरोग्यसेवा', subtitle: 'आरोग्य संरक्षण आणि वैद्यकीय सहाय्य' },
      { title: 'सामाजिक कल्याण', subtitle: 'कुटुंबे आणि समुदायांसाठी सरकारी मदत' },
    ],
  },

  hi: {
    eyebrow: 'नई संभावनाएँ खोजें',
    heading: 'अपनी ज़रूरतों के लिए सहायता खोजें।',
    description:
      'अपनी ज़रूरतों, जीवन की परिस्थितियों और लक्ष्यों के अनुसार सरकारी सहायता खोजें।',
    categories: [
      { title: 'कृषि', subtitle: 'किसानों और खेती के लिए सरकारी सहायता' },
      { title: 'शिक्षा', subtitle: 'छात्रवृत्ति और विद्यार्थियों के लिए सहायता' },
      { title: 'आवास', subtitle: 'घर और आवश्यक आवास संबंधी सहायता' },
      { title: 'रोज़गार', subtitle: 'कौशल, नौकरी और आजीविका के अवसर' },
      { title: 'स्वास्थ्य सेवा', subtitle: 'स्वास्थ्य सुरक्षा और चिकित्सा सहायता' },
      { title: 'सामाजिक कल्याण', subtitle: 'परिवारों और समुदायों के लिए सहायता' },
    ],
  },
};

const icons = [
  Sprout,
  GraduationCap,
  House,
  BriefcaseBusiness,
  HeartPulse,
  Users,
];

const numbers = ['01', '02', '03', '04', '05', '06'];

export default function BenefitCategories() {
  const { language } = useLanguage();
  const translated = content[language] || content.en;

  return (
    <section id="benefits" className="max-w-7xl mx-auto px-6 py-16">

      <div className="flex flex-col md:flex-row md:items-end justify-between gap-5 mb-10">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-[#C66B51] font-semibold">
            {translated.eyebrow}
          </p>

          <h2 className="text-3xl md:text-4xl font-semibold mt-3">
            {translated.heading}
          </h2>
        </div>

        <p className="text-sm text-[#202B45]/60 max-w-sm leading-relaxed">
          {translated.description}
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        {translated.categories.map((category, index) => {
          const Icon = icons[index];

          return (
            <article
              key={numbers[index]}
              className="group bg-white/60 border border-[#202B45]/10 rounded-2xl p-7 hover:bg-white hover:-translate-y-1 transition-all duration-300"
            >
              <div className="flex items-center justify-between mb-9">
                <div className="w-12 h-12 rounded-xl bg-[#202B45] text-[#F4EBDD] flex items-center justify-center">
                  <Icon size={23} />
                </div>

                <span className="text-xs text-[#202B45]/35">
                  {numbers[index]}
                </span>
              </div>

              <div className="flex justify-between items-start gap-3">
                <div>
                  <h3 className="text-xl font-semibold">
                    {category.title}
                  </h3>

                  <p className="text-sm text-[#202B45]/60 mt-2 leading-relaxed">
                    {category.subtitle}
                  </p>
                </div>

                <ArrowUpRight
                  size={20}
                  className="text-[#C66B51] shrink-0 group-hover:translate-x-1 group-hover:-translate-y-1 transition-transform"
                />
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
