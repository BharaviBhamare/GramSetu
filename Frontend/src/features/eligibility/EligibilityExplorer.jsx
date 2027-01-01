
import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  Sparkles,
  ArrowRight,
  RotateCcw,
  Bookmark,
  BookmarkCheck,
  Users,
  Wallet,
  MapPin,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import { checkEligibility, createJourney } from '../../services/api';

const schemes = [
  {
    name: 'Pre-Matric Scholarship',
    category: 'education',
    categoryName: 'Education',
    description: 'Educational assistance for eligible school students.',
    age: 'Under 18',
    occupation: 'Student',
    income: 'Below ₹2.5 lakh',
    area: 'Both',
    benefit: 'Educational assistance according to scheme rules.',
    eligibility: 'Depends on the specific scholarship, student category and income criteria.',
    documents: ['Student identification', 'Income certificate', 'School details'],
  },
  {
    name: 'Post-Matric Scholarship',
    category: 'education',
    categoryName: 'Education',
    description: 'Financial assistance for eligible students pursuing education after matriculation.',
    age: '18–25',
    occupation: 'Student',
    income: 'Below ₹2.5 lakh',
    area: 'Both',
    benefit: 'Support towards eligible educational expenses.',
    eligibility: 'Depends on scholarship rules, course, category and income criteria.',
    documents: ['Previous marksheet', 'Income certificate', 'Admission details'],
  },
  {
    name: 'PM-KISAN',
    category: 'agriculture',
    categoryName: 'Agriculture',
    description: 'Income support for eligible landholding farmer families.',
    age: 'Any adult',
    occupation: 'Farmer',
    income: 'Any',
    area: 'Rural',
    benefit: 'Financial assistance under the applicable scheme guidelines.',
    eligibility: 'Subject to landholding, exclusion and verification conditions.',
    documents: ['Identity documents', 'Land records', 'Bank details'],
  },
  {
    name: 'Pradhan Mantri Fasal Bima Yojana',
    category: 'agriculture',
    categoryName: 'Agriculture',
    description: 'Crop insurance support for eligible farmers.',
    age: 'Any adult',
    occupation: 'Farmer',
    income: 'Any',
    area: 'Rural',
    benefit: 'Insurance coverage subject to notified crops and policy conditions.',
    eligibility: 'Depends on notified crops, area, season and enrolment rules.',
    documents: ['Land records', 'Bank details', 'Crop details'],
  },
  {
    name: 'Pradhan Mantri Awaas Yojana - Gramin',
    category: 'housing',
    categoryName: 'Housing',
    description: 'Housing assistance for eligible rural households.',
    age: 'Any adult',
    occupation: 'Any',
    income: 'Below ₹1 lakh',
    area: 'Rural',
    benefit: 'Housing assistance according to applicable guidelines.',
    eligibility: 'Based on rural housing criteria and official beneficiary selection.',
    documents: ['Identity documents', 'Household details', 'Bank details'],
  },
  {
    name: 'Mahatma Gandhi National Rural Employment Guarantee Scheme',
    category: 'employment',
    categoryName: 'Employment',
    description: 'Wage employment opportunities for eligible rural households.',
    age: '18+',
    occupation: 'Worker',
    income: 'Any',
    area: 'Rural',
    benefit: 'Eligible households can seek up to 100 days of wage employment in a financial year, subject to scheme provisions.',
    eligibility: 'Adult members of rural households willing to undertake unskilled manual work.',
    documents: ['Job card', 'Household details', 'Bank details'],
  },
  {
    name: 'Ayushman Bharat - PM-JAY',
    category: 'healthcare',
    categoryName: 'Healthcare',
    description: 'Health assurance support for eligible families.',
    age: 'Any',
    occupation: 'Any',
    income: 'Any',
    area: 'Both',
    benefit: 'Cashless hospitalisation coverage at eligible facilities, subject to scheme rules.',
    eligibility: 'Based on the applicable beneficiary database and official criteria.',
    documents: ['Identity documents', 'Beneficiary identification details'],
  },
  {
    name: 'National Social Assistance Programme',
    category: 'social-welfare',
    categoryName: 'Social Welfare',
    description: 'Social assistance programmes for eligible vulnerable groups.',
    age: '60+',
    occupation: 'Any',
    income: 'Below ₹1 lakh',
    area: 'Both',
    benefit: 'Assistance according to the relevant pension or welfare programme.',
    eligibility: 'Depends on the specific programme, age, income and other conditions.',
    documents: ['Identity documents', 'Age proof', 'Income records'],
  },
];

const translations = {
  en: {
    browse: 'Browse all schemes',
    eyebrow: 'Personalised discovery',
    heading: 'Find support that',
    highlight: ' fits your needs.',
    intro: 'Answer a few simple questions to explore government programmes that may be relevant to your circumstances.',
    formTitle: 'Tell us about your needs',
    optional: 'You can leave any field blank.',
    age: 'Age group',
    occupation: 'Occupation',
    income: 'Annual family income',
    area: 'Area of residence',
    selectAge: 'Select age group',
    selectOccupation: 'Select occupation',
    selectIncome: 'Select income range',
    selectArea: 'Select area',
    ages: ['Under 18', '18–25', '26–59', '60+'],
    occupations: ['Student', 'Farmer', 'Worker', 'Other'],
    incomes: ['Below ₹1 lakh', 'Below ₹2.5 lakh', 'Any'],
    areas: ['Rural', 'Urban'],
    find: 'Find relevant schemes',
    reset: 'Reset',
    resultsEyebrow: 'Discovery results',
    resultsTitle: 'Potentially relevant schemes',
    results: 'results',
    eligibility: 'Eligibility overview:',
    saved: 'Saved',
    save: 'Save benefit',
    view: 'View scheme',
    noResults: 'No matching samples found',
    noResultsText: 'Try leaving some filters blank to explore more programmes.',
    disclaimer: 'These results are illustrative discovery suggestions, not official eligibility decisions. Actual eligibility depends on current government rules, verified records and scheme-specific conditions. No personal answers are saved by this page.',
    categories: {
      education: 'Education',
      agriculture: 'Agriculture',
      housing: 'Housing',
      employment: 'Employment',
      healthcare: 'Healthcare',
      'social-welfare': 'Social Welfare',
    },
    descriptions: {
      'Pre-Matric Scholarship': 'Educational assistance for eligible school students.',
      'Post-Matric Scholarship': 'Financial assistance for eligible students pursuing education after matriculation.',
      'PM-KISAN': 'Income support for eligible landholding farmer families.',
      'Pradhan Mantri Fasal Bima Yojana': 'Crop insurance support for eligible farmers.',
      'Pradhan Mantri Awaas Yojana - Gramin': 'Housing assistance for eligible rural households.',
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': 'Wage employment opportunities for eligible rural households.',
      'Ayushman Bharat - PM-JAY': 'Health assurance support for eligible families.',
      'National Social Assistance Programme': 'Social assistance programmes for eligible vulnerable groups.',
    },
    eligibilityText: {
      'Pre-Matric Scholarship': 'Depends on the specific scholarship, student category and income criteria.',
      'Post-Matric Scholarship': 'Depends on scholarship rules, course, category and income criteria.',
      'PM-KISAN': 'Subject to landholding, exclusion and verification conditions.',
      'Pradhan Mantri Fasal Bima Yojana': 'Depends on notified crops, area, season and enrolment rules.',
      'Pradhan Mantri Awaas Yojana - Gramin': 'Based on rural housing criteria and official beneficiary selection.',
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': 'Adult members of rural households willing to undertake unskilled manual work.',
      'Ayushman Bharat - PM-JAY': 'Based on the applicable beneficiary database and official criteria.',
      'National Social Assistance Programme': 'Depends on the specific programme, age, income and other conditions.',
    },
  },

  mr: {
    browse: 'सर्व योजना पहा',
    eyebrow: 'तुमच्यासाठी योजना शोधा',
    heading: 'तुमच्या गरजांना',
    highlight: ' अनुरूप मदत शोधा.',
    intro: 'तुमच्या परिस्थितीशी संबंधित असू शकणाऱ्या शासकीय योजना शोधण्यासाठी काही सोप्या प्रश्नांची उत्तरे द्या.',
    formTitle: 'तुमच्या गरजांबद्दल सांगा',
    optional: 'तुम्ही कोणतेही क्षेत्र रिकामे ठेवू शकता.',
    age: 'वयोगट',
    occupation: 'व्यवसाय',
    income: 'कुटुंबाचे वार्षिक उत्पन्न',
    area: 'निवासाचे क्षेत्र',
    selectAge: 'वयोगट निवडा',
    selectOccupation: 'व्यवसाय निवडा',
    selectIncome: 'उत्पन्नाची श्रेणी निवडा',
    selectArea: 'क्षेत्र निवडा',
    ages: ['१८ वर्षांखालील', '१८–२५', '२६–५९', '६०+'],
    occupations: ['विद्यार्थी', 'शेतकरी', 'कामगार', 'इतर'],
    incomes: ['₹१ लाखांपेक्षा कमी', '₹२.५ लाखांपेक्षा कमी', 'कोणतेही'],
    areas: ['ग्रामीण', 'शहरी'],
    find: 'संबंधित योजना शोधा',
    reset: 'रीसेट करा',
    resultsEyebrow: 'शोधाचे निकाल',
    resultsTitle: 'संभाव्य संबंधित योजना',
    results: 'निकाल',
    eligibility: 'पात्रतेचा आढावा:',
    saved: 'जतन केले',
    save: 'लाभ जतन करा',
    view: 'योजना पहा',
    noResults: 'जुळणारे नमुने आढळले नाहीत',
    noResultsText: 'अधिक योजना पाहण्यासाठी काही फिल्टर रिकामे ठेवून पहा.',
    disclaimer: 'हे निकाल केवळ उदाहरणार्थ योजना शोधण्याच्या सूचना आहेत; अधिकृत पात्रता निर्णय नाहीत. वास्तविक पात्रता सध्याचे शासकीय नियम, पडताळलेली माहिती आणि योजनेच्या विशिष्ट अटींवर अवलंबून असते. या पृष्ठावर तुमची वैयक्तिक उत्तरे जतन केली जात नाहीत.',
    categories: {
      education: 'शिक्षण',
      agriculture: 'शेती',
      housing: 'गृहनिर्माण',
      employment: 'रोजगार',
      healthcare: 'आरोग्यसेवा',
      'social-welfare': 'सामाजिक कल्याण',
    },
    descriptions: {
      'Pre-Matric Scholarship': 'पात्र शालेय विद्यार्थ्यांसाठी शैक्षणिक सहाय्य.',
      'Post-Matric Scholarship': 'दहावीनंतर शिक्षण घेणाऱ्या पात्र विद्यार्थ्यांसाठी आर्थिक सहाय्य.',
      'PM-KISAN': 'पात्र जमीनधारक शेतकरी कुटुंबांसाठी उत्पन्न सहाय्य.',
      'Pradhan Mantri Fasal Bima Yojana': 'पात्र शेतकऱ्यांसाठी पीक विमा सहाय्य.',
      'Pradhan Mantri Awaas Yojana - Gramin': 'पात्र ग्रामीण कुटुंबांसाठी घरकुल सहाय्य.',
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': 'पात्र ग्रामीण कुटुंबांसाठी मजुरीवर आधारित रोजगाराच्या संधी.',
      'Ayushman Bharat - PM-JAY': 'पात्र कुटुंबांसाठी आरोग्य संरक्षण सहाय्य.',
      'National Social Assistance Programme': 'पात्र दुर्बल घटकांसाठी सामाजिक सहाय्य योजना.',
    },
    eligibilityText: {
      'Pre-Matric Scholarship': 'विशिष्ट शिष्यवृत्ती, विद्यार्थी प्रवर्ग आणि उत्पन्नाच्या निकषांवर अवलंबून.',
      'Post-Matric Scholarship': 'शिष्यवृत्तीचे नियम, अभ्यासक्रम, प्रवर्ग आणि उत्पन्नाच्या निकषांवर अवलंबून.',
      'PM-KISAN': 'जमीनधारणा, अपात्रता निकष आणि पडताळणीच्या अटी लागू.',
      'Pradhan Mantri Fasal Bima Yojana': 'अधिसूचित पिके, क्षेत्र, हंगाम आणि नोंदणीच्या नियमांवर अवलंबून.',
      'Pradhan Mantri Awaas Yojana - Gramin': 'ग्रामीण घरकुल निकष आणि अधिकृत लाभार्थी निवडीवर आधारित.',
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': 'अकुशल शारीरिक काम करण्यास इच्छुक ग्रामीण कुटुंबातील प्रौढ सदस्य.',
      'Ayushman Bharat - PM-JAY': 'लागू लाभार्थी डेटाबेस आणि अधिकृत निकषांवर आधारित.',
      'National Social Assistance Programme': 'विशिष्ट योजना, वय, उत्पन्न आणि इतर अटींवर अवलंबून.',
    },
  },

  hi: {
    browse: 'सभी योजनाएँ देखें',
    eyebrow: 'आपके लिए योजनाओं की खोज',
    heading: 'अपनी ज़रूरतों के',
    highlight: ' अनुसार सहायता खोजें।',
    intro: 'आपकी परिस्थितियों से संबंधित सरकारी योजनाओं को खोजने के लिए कुछ आसान सवालों के जवाब दें।',
    formTitle: 'अपनी ज़रूरतों के बारे में बताएँ',
    optional: 'आप किसी भी फ़ील्ड को खाली छोड़ सकते हैं।',
    age: 'आयु वर्ग',
    occupation: 'व्यवसाय',
    income: 'परिवार की वार्षिक आय',
    area: 'निवास का क्षेत्र',
    selectAge: 'आयु वर्ग चुनें',
    selectOccupation: 'व्यवसाय चुनें',
    selectIncome: 'आय सीमा चुनें',
    selectArea: 'क्षेत्र चुनें',
    ages: ['18 वर्ष से कम', '18–25', '26–59', '60+'],
    occupations: ['विद्यार्थी', 'किसान', 'मज़दूर', 'अन्य'],
    incomes: ['₹1 लाख से कम', '₹2.5 लाख से कम', 'कोई भी'],
    areas: ['ग्रामीण', 'शहरी'],
    find: 'संबंधित योजनाएँ खोजें',
    reset: 'रीसेट करें',
    resultsEyebrow: 'खोज के परिणाम',
    resultsTitle: 'संभावित रूप से संबंधित योजनाएँ',
    results: 'परिणाम',
    eligibility: 'पात्रता का विवरण:',
    saved: 'सहेजा गया',
    save: 'लाभ सहेजें',
    view: 'योजना देखें',
    noResults: 'कोई मेल खाता नमूना नहीं मिला',
    noResultsText: 'अधिक योजनाएँ देखने के लिए कुछ फ़िल्टर खाली छोड़कर देखें।',
    disclaimer: 'ये परिणाम केवल उदाहरण के तौर पर योजना खोजने के सुझाव हैं, आधिकारिक पात्रता निर्णय नहीं। वास्तविक पात्रता वर्तमान सरकारी नियमों, सत्यापित रिकॉर्ड और योजना की विशिष्ट शर्तों पर निर्भर करती है। इस पेज पर आपके व्यक्तिगत उत्तर सहेजे नहीं जाते।',
    categories: {
      education: 'शिक्षा',
      agriculture: 'कृषि',
      housing: 'आवास',
      employment: 'रोज़गार',
      healthcare: 'स्वास्थ्य सेवा',
      'social-welfare': 'सामाजिक कल्याण',
    },
    descriptions: {
      'Pre-Matric Scholarship': 'पात्र स्कूली विद्यार्थियों के लिए शैक्षिक सहायता।',
      'Post-Matric Scholarship': 'मैट्रिक के बाद पढ़ाई करने वाले पात्र विद्यार्थियों के लिए आर्थिक सहायता।',
      'PM-KISAN': 'पात्र भूमि-धारक किसान परिवारों के लिए आय सहायता।',
      'Pradhan Mantri Fasal Bima Yojana': 'पात्र किसानों के लिए फसल बीमा सहायता।',
      'Pradhan Mantri Awaas Yojana - Gramin': 'पात्र ग्रामीण परिवारों के लिए आवास सहायता।',
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': 'पात्र ग्रामीण परिवारों के लिए मज़दूरी आधारित रोज़गार के अवसर।',
      'Ayushman Bharat - PM-JAY': 'पात्र परिवारों के लिए स्वास्थ्य सुरक्षा सहायता।',
      'National Social Assistance Programme': 'पात्र कमजोर वर्गों के लिए सामाजिक सहायता कार्यक्रम।',
    },
    eligibilityText: {
      'Pre-Matric Scholarship': 'विशिष्ट छात्रवृत्ति, विद्यार्थी वर्ग और आय संबंधी मानदंडों पर निर्भर करता है।',
      'Post-Matric Scholarship': 'छात्रवृत्ति के नियमों, पाठ्यक्रम, वर्ग और आय संबंधी मानदंडों पर निर्भर करता है।',
      'PM-KISAN': 'भूमि-धारण, अपात्रता और सत्यापन की शर्तें लागू होती हैं।',
      'Pradhan Mantri Fasal Bima Yojana': 'अधिसूचित फसलों, क्षेत्र, मौसम और नामांकन नियमों पर निर्भर करता है।',
      'Pradhan Mantri Awaas Yojana - Gramin': 'ग्रामीण आवास मानदंड और आधिकारिक लाभार्थी चयन पर आधारित।',
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': 'अकुशल शारीरिक कार्य करने के इच्छुक ग्रामीण परिवारों के वयस्क सदस्य।',
      'Ayushman Bharat - PM-JAY': 'लागू लाभार्थी डेटाबेस और आधिकारिक मानदंडों पर आधारित।',
      'National Social Assistance Programme': 'विशिष्ट कार्यक्रम, आयु, आय और अन्य शर्तों पर निर्भर करता है।',
    },
  },
};

function readSavedBenefits() {
  try {
    const data = JSON.parse(
      localStorage.getItem('gramsetu_saved_benefits') || '[]'
    );
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

export default function EligibilityExplorer() {
  const { language } = useLanguage();
  const content = translations[language] || translations.en;

  const [age, setAge] = useState('');
  const [occupation, setOccupation] = useState('');
  const [income, setIncome] = useState('');
  const [area, setArea] = useState('');
  const [searched, setSearched] = useState(false);
  const [savedBenefits, setSavedBenefits] = useState(readSavedBenefits);
  const [backendResults, setBackendResults] = useState([]);
  const [journeyMsg, setJourneyMsg] = useState('');

  async function handleStartJourney(schemeId) {
    setJourneyMsg('');
    try {
      await createJourney(schemeId);
      setJourneyMsg('Benefit journey added to My Journey.');
    } catch {
      setJourneyMsg('Please sign in to start and save a Benefit Journey.');
    }
  }

  async function runEligibilityCheck() {
    setSearched(true);
    const incomeMap = { 'Below ₹1 lakh': 95000, 'Below ₹2.5 lakh': 240000 };
    const ageMap = { 'Under 18': 16, '18–25': 22, '26–59': 40, '60+': 65 };
    try {
      const res = await checkEligibility({
        age: ageMap[age] || undefined,
        occupation: occupation ? occupation.toLowerCase() : undefined,
        annual_income: incomeMap[income] || undefined,
        residence_type: area ? area.toLowerCase() : undefined,
        is_farmer: occupation === 'Farmer' ? true : undefined,
        is_student: occupation === 'Student' ? true : undefined,
      });
      setBackendResults(res.results || []);
    } catch {
      setBackendResults([]);
    }
  }

  const results = useMemo(() => {
    if (!searched) return [];

    return schemes.filter((scheme) => {
      const ageMatch =
        !age ||
        scheme.age === 'Any adult' ||
        (age === 'Under 18' && scheme.age === 'Under 18') ||
        (age === '18–25' && ['18–25', '18+'].includes(scheme.age)) ||
        (age === '26–59' && ['Any adult', '18+'].includes(scheme.age)) ||
        (age === '60+' && ['60+', 'Any adult', '18+'].includes(scheme.age));

      const occupationMatch =
        !occupation ||
        scheme.occupation === 'Any' ||
        scheme.occupation === occupation;

      const incomeMatch =
        !income ||
        scheme.income === 'Any' ||
        scheme.income === income;

      const areaMatch =
        !area || scheme.area === 'Both' || scheme.area === area;

      return ageMatch && occupationMatch && incomeMatch && areaMatch;
    });
  }, [age, occupation, income, area, searched]);

  function isSaved(scheme) {
    return savedBenefits.some(
      (item) => item.id === `${scheme.category}::${scheme.name}`
    );
  }

  function toggleSave(scheme) {
    const id = `${scheme.category}::${scheme.name}`;

    const updated = isSaved(scheme)
      ? savedBenefits.filter((item) => item.id !== id)
      : [
          ...savedBenefits,
          {
            id,
            name: scheme.name,
            type: scheme.categoryName,
            category: scheme.categoryName,
            description: scheme.description,
            benefit: scheme.benefit,
            eligibility: scheme.eligibility,
            documents: scheme.documents,
          },
        ];

    setSavedBenefits(updated);
    localStorage.setItem('gramsetu_saved_benefits', JSON.stringify(updated));
    window.dispatchEvent(new Event('savedBenefitsUpdated'));
  }

  function resetFilters() {
    setAge('');
    setOccupation('');
    setIncome('');
    setArea('');
    setSearched(false);
  }

  const ageValues = ['Under 18', '18–25', '26–59', '60+'];
  const occupationValues = ['Student', 'Farmer', 'Worker', 'Other'];
  const incomeValues = ['Below ₹1 lakh', 'Below ₹2.5 lakh', 'Any'];
  const areaValues = ['Rural', 'Urban'];

  return (
    <main className="min-h-screen bg-[#F4EBDD] px-6 py-12 text-[#202B45]">
      <div className="mx-auto max-w-6xl">

        <Link
          to="/schemes"
          className="inline-flex items-center gap-2 text-sm text-[#202B45]/60 hover:text-[#C66B51]"
        >
          <ArrowRight className="rotate-180" size={17} />
          {content.browse}
        </Link>

        <section className="mt-9">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-[#C66B51]">
            {content.eyebrow}
          </p>

          <h1 className="mt-4 max-w-3xl text-4xl font-semibold leading-tight md:text-6xl">
            {content.heading}
            <span className="text-[#C66B51]">{content.highlight}</span>
          </h1>

          <p className="mt-5 max-w-2xl leading-relaxed text-[#202B45]/65">
            {content.intro}
          </p>
        </section>

        <section className="mt-10 rounded-3xl border border-[#202B45]/10 bg-white/85 p-6 shadow-sm md:p-9">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F4EBDD] text-[#C66B51]">
              <Sparkles size={24} />
            </div>

            <div>
              <h2 className="text-xl font-semibold">
                {content.formTitle}
              </h2>

              <p className="mt-1 text-sm text-[#202B45]/55">
                {content.optional}
              </p>
            </div>
          </div>

          <div className="mt-8 grid gap-6 sm:grid-cols-2">

            <div>
              <label className="mb-2 flex items-center gap-2 text-sm font-semibold">
                <Users size={17} className="text-[#C66B51]" />
                {content.age}
              </label>

              <select
                value={age}
                onChange={(e) => setAge(e.target.value)}
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 text-sm outline-none focus:border-[#C66B51]"
              >
                <option value="">{content.selectAge}</option>
                {ageValues.map((value, index) => (
                  <option key={value} value={value}>
                    {content.ages[index]}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-2 flex items-center gap-2 text-sm font-semibold">
                <Users size={17} className="text-[#C66B51]" />
                {content.occupation}
              </label>

              <select
                value={occupation}
                onChange={(e) => setOccupation(e.target.value)}
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 text-sm outline-none focus:border-[#C66B51]"
              >
                <option value="">{content.selectOccupation}</option>
                {occupationValues.map((value, index) => (
                  <option key={value} value={value}>
                    {content.occupations[index]}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-2 flex items-center gap-2 text-sm font-semibold">
                <Wallet size={17} className="text-[#C66B51]" />
                {content.income}
              </label>

              <select
                value={income}
                onChange={(e) => setIncome(e.target.value)}
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 text-sm outline-none focus:border-[#C66B51]"
              >
                <option value="">{content.selectIncome}</option>
                {incomeValues.map((value, index) => (
                  <option key={value} value={value}>
                    {content.incomes[index]}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-2 flex items-center gap-2 text-sm font-semibold">
                <MapPin size={17} className="text-[#C66B51]" />
                {content.area}
              </label>

              <select
                value={area}
                onChange={(e) => setArea(e.target.value)}
                className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 text-sm outline-none focus:border-[#C66B51]"
              >
                <option value="">{content.selectArea}</option>
                {areaValues.map((value, index) => (
                  <option key={value} value={value}>
                    {content.areas[index]}
                  </option>
                ))}
              </select>
            </div>

          </div>

          <div className="mt-8 flex flex-wrap gap-3">
            <button
              onClick={runEligibilityCheck}
              className="inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-6 py-3 text-sm font-semibold text-white transition hover:bg-[#344563]"
            >
              <Search size={17} />
              {content.find}
            </button>

            <button
              onClick={resetFilters}
              className="inline-flex items-center gap-2 rounded-xl border border-[#202B45]/15 px-5 py-3 text-sm font-semibold hover:bg-[#F4EBDD]"
            >
              <RotateCcw size={16} />
              {content.reset}
            </button>
          </div>
        </section>

        {searched && (
          <section className="mt-12">
            {backendResults.length > 0 && (
              <div className="mb-8 rounded-3xl border border-[#202B45]/10 bg-white/85 p-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-xs font-semibold uppercase tracking-widest text-[#C66B51]">
                    Explainable Rule Check ({backendResults.length})
                  </p>
                  {journeyMsg && (
                    <span className="text-xs font-medium text-[#789276]">{journeyMsg}</span>
                  )}
                </div>
                <div className="mt-4 grid gap-4 md:grid-cols-2">
                  {backendResults.map((item) => (
                    <div
                      key={item.scheme_id}
                      className="rounded-2xl border border-[#202B45]/10 bg-[#F4EBDD]/50 p-5"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <p className="text-xs font-semibold uppercase text-[#C66B51]">
                          {item.status.replace(/_/g, ' ')}
                        </p>
                        <span className="rounded-full bg-white px-2.5 py-0.5 text-[11px] text-[#202B45]/70">
                          {item.is_verified ? 'Verified source' : 'Pending verification'}
                        </span>
                      </div>
                      <h3 className="mt-2 text-sm font-semibold">{item.scheme_name}</h3>
                      <p className="mt-1 text-xs text-[#202B45]/65 leading-relaxed">{item.explanation}</p>

                      {item.matched_rules?.length > 0 && (
                        <p className="mt-2 text-[11px] text-[#789276]">
                          Matched: {item.matched_rules.join(', ')}
                        </p>
                      )}
                      {item.failed_rules?.length > 0 && (
                        <p className="mt-1 text-[11px] text-[#C66B51]">
                          Not met: {item.failed_rules.join(', ')}
                        </p>
                      )}
                      {item.missing_fields?.length > 0 && (
                        <p className="mt-1 text-[11px] text-[#202B45]/55">
                          Missing info: {item.missing_fields.join(', ')}
                        </p>
                      )}

                      <div className="mt-4 flex flex-wrap gap-2">
                        <button
                          type="button"
                          onClick={() => handleStartJourney(item.scheme_id)}
                          className="rounded-xl bg-[#202B45] px-3 py-2 text-xs font-semibold text-white hover:bg-[#C66B51] transition"
                        >
                          Start Journey
                        </button>
                        {(item.status === 'ineligible' || item.failed_rules?.length > 0) && (
                          <Link
                            to="/benefit-network"
                            state={{ openTool: 'alternatives', schemeId: item.scheme_id }}
                            className="rounded-xl border border-[#C66B51]/40 bg-[#C66B51]/10 px-3 py-2 text-xs font-semibold text-[#C66B51] hover:bg-[#C66B51] hover:text-white transition"
                          >
                            {language === 'mr' ? 'पर्याय शोधा' : language === 'hi' ? 'विकल्प खोजें' : 'Why Not Eligible?'}
                          </Link>
                        )}
                        {item.official_source && (
                          <a
                            href={item.official_source}
                            target="_blank"
                            rel="noreferrer"
                            className="rounded-xl border border-[#202B45]/15 bg-white px-3 py-2 text-xs font-semibold text-[#202B45] hover:border-[#C66B51] transition"
                          >
                            Official Portal
                          </a>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <p className="text-sm font-semibold uppercase tracking-widest text-[#C66B51]">
                  {content.resultsEyebrow}
                </p>

                <h2 className="mt-2 text-2xl font-semibold">
                  {content.resultsTitle}
                </h2>
              </div>

              <p className="text-sm text-[#202B45]/55">
                {results.length} {content.results}
              </p>
            </div>

            {results.length > 0 ? (
              <div className="mt-6 grid gap-5 md:grid-cols-2">
                {results.map((scheme) => {
                  const saved = isSaved(scheme);

                  return (
                    <article
                      key={scheme.name}
                      className="rounded-3xl border border-[#202B45]/10 bg-white/85 p-6"
                    >
                      <p className="text-xs font-semibold uppercase tracking-wider text-[#C66B51]">
                        {content.categories[scheme.category] || scheme.categoryName}
                      </p>

                      <h3 className="mt-3 text-xl font-semibold">
                        {scheme.name}
                      </h3>

                      <p className="mt-3 text-sm leading-relaxed text-[#202B45]/60">
                        {content.descriptions[scheme.name] || scheme.description}
                      </p>

                      <p className="mt-5 text-sm leading-relaxed text-[#202B45]/70">
                        <strong>{content.eligibility}</strong>{' '}
                        {content.eligibilityText[scheme.name] || scheme.eligibility}
                      </p>

                      <div className="mt-6 flex flex-wrap gap-3">
                        <button
                          onClick={() => toggleSave(scheme)}
                          className="inline-flex items-center gap-2 rounded-xl border border-[#202B45]/15 px-4 py-3 text-sm font-semibold hover:border-[#C66B51]"
                        >
                          {saved ? (
                            <BookmarkCheck size={17} />
                          ) : (
                            <Bookmark size={17} />
                          )}
                          {saved ? content.saved : content.save}
                        </button>

                        <Link
                          to={`/schemes/${scheme.category}`}
                          className="inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-4 py-3 text-sm font-semibold text-white"
                        >
                          {content.view}
                          <ArrowRight size={16} />
                        </Link>
                      </div>
                    </article>
                  );
                })}
              </div>
            ) : (
              <div className="mt-6 rounded-3xl bg-white p-9 text-center">
                <Search size={28} className="mx-auto text-[#C66B51]" />

                <h3 className="mt-4 text-xl font-semibold">
                  {content.noResults}
                </h3>

                <p className="mt-2 text-sm text-[#202B45]/60">
                  {content.noResultsText}
                </p>
              </div>
            )}
          </section>
        )}

        <p className="mt-10 text-xs leading-relaxed text-[#202B45]/45">
          {content.disclaimer}
        </p>

      </div>
    </main>
  );
}
