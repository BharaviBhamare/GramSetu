
import { useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  Bookmark,
  BookmarkCheck,
  Search,
  SlidersHorizontal,
  FileText,
  Users,
  Wallet,
  ChevronDown,
  ChevronUp,
  Sparkles,
  X,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const translations = {
  en: {
    back: 'All categories',
    eyebrow: 'Explore government support',
    schemes: 'schemes.',
    available: 'Available in this category',
    sample: 'sample schemes',
    search: 'Search schemes by name or keyword...',
    clear: 'Clear search',
    sort: 'Sort schemes',
    sortName: 'Sort by name',
    availableSchemes: 'Available schemes',
    results: 'results',
    saved: 'Saved',
    save: 'Save benefit',
    benefitInfo: 'Benefit information',
    eligibilityInfo: 'Eligibility information',
    hideDetails: 'Hide scheme details',
    viewDetails: 'View scheme details',
    benefits: 'Potential benefits',
    eligibility: 'Eligibility overview',
    documents: 'Documents to check',
    askScheme: 'Ask GramSetu about this scheme',
    noSchemes: 'No schemes found',
    trySearch: 'Try a different search term.',
    helpTitle: 'Need help finding the right support?',
    helpText: 'Describe your situation to GramSetu and explore potentially relevant schemes and the next steps.',
    ask: 'Ask GramSetu',
    notFound: 'Category not found',
    unavailable: 'This category may not be available.',
    backCategories: 'Back to categories',
    disclaimer: 'This is illustrative sample information for frontend development. Scheme rules, benefits, eligibility and document requirements must be verified against official government sources before use.',
    categories: {
      education: { title: 'Education', description: 'Scholarships and financial assistance for students.' },
      agriculture: { title: 'Agriculture', description: 'Explore agricultural support and farmer welfare programmes.' },
      housing: { title: 'Housing', description: 'Housing assistance and rural development support.' },
      employment: { title: 'Employment', description: 'Livelihood, employment and skill development opportunities.' },
      healthcare: { title: 'Healthcare', description: 'Healthcare access and medical assistance programmes.' },
      'social-welfare': { title: 'Social Welfare', description: 'Social security and assistance programmes.' },
    },
    schemesData: {
      'Pre-Matric Scholarship': {
        type: 'Scholarship',
        description: 'Financial support for eligible students studying at the pre-matric level.',
        benefit: 'Educational financial assistance as defined by the applicable scheme.',
        eligibility: 'Depends on the specific scholarship, student category and income criteria.',
        documents: ['Student identification', 'Income certificate', 'School details', 'Bank account details'],
      },
      'Post-Matric Scholarship': {
        type: 'Scholarship',
        description: 'Financial assistance for eligible students pursuing education after matriculation.',
        benefit: 'Support towards eligible educational expenses.',
        eligibility: 'Depends on the scholarship rules, course, category and income criteria.',
        documents: ['Previous academic marksheet', 'Income certificate', 'Admission details', 'Bank account details'],
      },
      'PM-KISAN': {
        type: 'Farmer Assistance',
        description: 'A central government income-support programme for eligible landholding farmer families.',
        benefit: 'Financial assistance according to the scheme guidelines.',
        eligibility: 'Subject to landholding, exclusion and verification conditions under the official guidelines.',
        documents: ['Identity documents', 'Land records', 'Bank account details'],
      },
      'Pradhan Mantri Fasal Bima Yojana': {
        type: 'Crop Insurance',
        description: 'Crop insurance support for farmers against specified crop losses and risks.',
        benefit: 'Insurance coverage subject to notified crops and policy conditions.',
        eligibility: 'Depends on notified crops, area, season and applicable enrolment rules.',
        documents: ['Identity documents', 'Land or cultivation records', 'Bank account details', 'Crop details'],
      },
      'Pradhan Mantri Awaas Yojana - Gramin': {
        type: 'Housing Assistance',
        description: 'Rural housing assistance for eligible households without adequate housing.',
        benefit: 'Housing assistance according to applicable government guidelines.',
        eligibility: 'Based on rural housing eligibility and official beneficiary selection criteria.',
        documents: ['Identity documents', 'Address details', 'Bank account details', 'Relevant household records'],
      },
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': {
        type: 'Rural Employment',
        description: 'Provides a legal framework for wage employment to eligible rural households.',
        benefit: 'Eligible households can seek up to 100 days of wage employment in a financial year, subject to scheme provisions.',
        eligibility: 'Adult members of rural households willing to undertake unskilled manual work.',
        documents: ['Job card', 'Household details', 'Bank or post office account details'],
      },
      'Ayushman Bharat - PM-JAY': {
        type: 'Healthcare',
        description: 'A health assurance programme for eligible families.',
        benefit: 'Cashless hospitalisation coverage at eligible facilities, subject to scheme rules.',
        eligibility: 'Based on the applicable beneficiary database and official eligibility criteria.',
        documents: ['Identity documents', 'Beneficiary identification details'],
      },
      'National Social Assistance Programme': {
        type: 'Social Security',
        description: 'A collection of social assistance programmes for eligible vulnerable groups.',
        benefit: 'Assistance according to the relevant pension or welfare programme.',
        eligibility: 'Depends on the specific programme, age, income and other conditions.',
        documents: ['Identity documents', 'Age proof where applicable', 'Income or eligibility records', 'Bank account details'],
      },
    },
  },

  mr: {
    back: 'सर्व श्रेणी',
    eyebrow: 'सरकारी सहाय्य जाणून घ्या',
    schemes: 'योजना.',
    available: 'या श्रेणीतील उपलब्ध योजना',
    sample: 'नमुना योजना',
    search: 'योजनेचे नाव किंवा शब्द शोधा...',
    clear: 'शोध पुसून टाका',
    sort: 'योजना क्रमवारी',
    sortName: 'नावानुसार क्रमवारी',
    availableSchemes: 'उपलब्ध योजना',
    results: 'निकाल',
    saved: 'जतन केले',
    save: 'लाभ जतन करा',
    benefitInfo: 'लाभाची माहिती',
    eligibilityInfo: 'पात्रतेची माहिती',
    hideDetails: 'योजनेचा तपशील लपवा',
    viewDetails: 'योजनेचा तपशील पहा',
    benefits: 'संभाव्य लाभ',
    eligibility: 'पात्रतेची माहिती',
    documents: 'तपासावयाची कागदपत्रे',
    askScheme: 'या योजनेबद्दल ग्रामसेतूला विचारा',
    noSchemes: 'कोणतीही योजना सापडली नाही',
    trySearch: 'शोधण्यासाठी दुसरा शब्द वापरून पहा.',
    helpTitle: 'योग्य सहाय्य शोधण्यासाठी मदत हवी आहे?',
    helpText: 'तुमची परिस्थिती ग्रामसेतूला सांगा आणि संबंधित योजना व पुढील पायऱ्या जाणून घ्या.',
    ask: 'ग्रामसेतूला विचारा',
    notFound: 'श्रेणी सापडली नाही',
    unavailable: 'ही श्रेणी उपलब्ध नसण्याची शक्यता आहे.',
    backCategories: 'श्रेणींकडे परत जा',
    disclaimer: 'ही माहिती फ्रंटएंड विकासासाठी उदाहरण म्हणून दिली आहे. वापरण्यापूर्वी योजनेचे नियम, लाभ, पात्रता आणि कागदपत्रांच्या अटी अधिकृत सरकारी स्रोतांद्वारे तपासाव्यात.',
    categories: {
      education: { title: 'शिक्षण', description: 'विद्यार्थ्यांसाठी शिष्यवृत्ती आणि आर्थिक सहाय्य.' },
      agriculture: { title: 'शेती', description: 'कृषी सहाय्य आणि शेतकरी कल्याण योजना जाणून घ्या.' },
      housing: { title: 'घरकुल', description: 'घरबांधणी सहाय्य आणि ग्रामीण विकास मदत.' },
      employment: { title: 'रोजगार', description: 'उपजीविका, रोजगार आणि कौशल्य विकासाच्या संधी.' },
      healthcare: { title: 'आरोग्यसेवा', description: 'आरोग्य सुविधा आणि वैद्यकीय सहाय्य योजना.' },
      'social-welfare': { title: 'सामाजिक कल्याण', description: 'सामाजिक सुरक्षा आणि सहाय्य योजना.' },
    },
    schemesData: {
      'Pre-Matric Scholarship': {
        type: 'शिष्यवृत्ती',
        description: 'पूर्व-माध्यमिक स्तरावर शिक्षण घेणाऱ्या पात्र विद्यार्थ्यांना आर्थिक सहाय्य.',
        benefit: 'संबंधित योजनेच्या नियमानुसार शैक्षणिक आर्थिक सहाय्य.',
        eligibility: 'संबंधित शिष्यवृत्ती, विद्यार्थी प्रवर्ग आणि उत्पन्नाच्या निकषांवर अवलंबून.',
        documents: ['विद्यार्थ्याची ओळख', 'उत्पन्नाचा दाखला', 'शाळेची माहिती', 'बँक खात्याची माहिती'],
      },
      'Post-Matric Scholarship': {
        type: 'शिष्यवृत्ती',
        description: 'दहावीनंतर शिक्षण घेणाऱ्या पात्र विद्यार्थ्यांना आर्थिक सहाय्य.',
        benefit: 'पात्र शैक्षणिक खर्चासाठी सहाय्य.',
        eligibility: 'शिष्यवृत्तीचे नियम, अभ्यासक्रम, प्रवर्ग आणि उत्पन्नाच्या निकषांवर अवलंबून.',
        documents: ['मागील शैक्षणिक गुणपत्रिका', 'उत्पन्नाचा दाखला', 'प्रवेशाची माहिती', 'बँक खात्याची माहिती'],
      },
      'PM-KISAN': {
        type: 'शेतकरी सहाय्य',
        description: 'पात्र जमीनधारक शेतकरी कुटुंबांसाठी केंद्र सरकारची उत्पन्न सहाय्य योजना.',
        benefit: 'योजनेच्या अधिकृत मार्गदर्शक तत्त्वांनुसार आर्थिक सहाय्य.',
        eligibility: 'जमीनधारणा, अपात्रता आणि अधिकृत पडताळणीच्या अटी लागू.',
        documents: ['ओळखपत्रे', 'जमिनीचे अभिलेख', 'बँक खात्याची माहिती'],
      },
      'Pradhan Mantri Fasal Bima Yojana': {
        type: 'पीक विमा',
        description: 'विशिष्ट पीक नुकसान आणि जोखमींपासून शेतकऱ्यांना पीक विमा संरक्षण.',
        benefit: 'अधिसूचित पिके आणि विमा अटींनुसार संरक्षण.',
        eligibility: 'अधिसूचित पिके, क्षेत्र, हंगाम आणि नोंदणीच्या नियमांवर अवलंबून.',
        documents: ['ओळखपत्रे', 'जमीन किंवा लागवडीचे अभिलेख', 'बँक खात्याची माहिती', 'पिकाची माहिती'],
      },
      'Pradhan Mantri Awaas Yojana - Gramin': {
        type: 'घरकुल सहाय्य',
        description: 'पुरेसे घर नसलेल्या पात्र ग्रामीण कुटुंबांसाठी घरकुल सहाय्य.',
        benefit: 'लागू सरकारी मार्गदर्शक तत्त्वांनुसार घरकुल सहाय्य.',
        eligibility: 'ग्रामीण घरकुल पात्रता आणि अधिकृत लाभार्थी निवड निकषांवर आधारित.',
        documents: ['ओळखपत्रे', 'पत्त्याची माहिती', 'बँक खात्याची माहिती', 'कुटुंबाशी संबंधित अभिलेख'],
      },
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': {
        type: 'ग्रामीण रोजगार',
        description: 'पात्र ग्रामीण कुटुंबांना मजुरीवर आधारित रोजगारासाठी कायदेशीर चौकट उपलब्ध करून देते.',
        benefit: 'योजनेच्या तरतुदींनुसार पात्र कुटुंबांना आर्थिक वर्षात १०० दिवसांपर्यंत मजुरीचा रोजगार मागता येतो.',
        eligibility: 'अकुशल शारीरिक काम करण्यास इच्छुक ग्रामीण कुटुंबातील प्रौढ सदस्य.',
        documents: ['जॉब कार्ड', 'कुटुंबाची माहिती', 'बँक किंवा पोस्ट ऑफिस खात्याची माहिती'],
      },
      'Ayushman Bharat - PM-JAY': {
        type: 'आरोग्यसेवा',
        description: 'पात्र कुटुंबांसाठी आरोग्य संरक्षण योजना.',
        benefit: 'योजनेच्या नियमानुसार पात्र रुग्णालयांमध्ये रोखरहित उपचार सुविधा.',
        eligibility: 'लागू लाभार्थी डेटाबेस आणि अधिकृत पात्रता निकषांनुसार.',
        documents: ['ओळखपत्रे', 'लाभार्थी ओळख तपशील'],
      },
      'National Social Assistance Programme': {
        type: 'सामाजिक सुरक्षा',
        description: 'पात्र आणि असुरक्षित गटांसाठी विविध सामाजिक सहाय्य कार्यक्रम.',
        benefit: 'संबंधित पेन्शन किंवा कल्याणकारी योजनेनुसार सहाय्य.',
        eligibility: 'विशिष्ट योजना, वय, उत्पन्न आणि इतर अटींवर अवलंबून.',
        documents: ['ओळखपत्रे', 'लागू असल्यास वयाचा पुरावा', 'उत्पन्न किंवा पात्रतेचे अभिलेख', 'बँक खात्याची माहिती'],
      },
    },
  },

  hi: {
    back: 'सभी श्रेणियां',
    eyebrow: 'सरकारी सहायता जानें',
    schemes: 'योजनाएं।',
    available: 'इस श्रेणी में उपलब्ध',
    sample: 'नमूना योजनाएं',
    search: 'योजना का नाम या शब्द खोजें...',
    clear: 'खोज हटाएं',
    sort: 'योजनाओं का क्रम',
    sortName: 'नाम के अनुसार क्रम',
    availableSchemes: 'उपलब्ध योजनाएं',
    results: 'परिणाम',
    saved: 'सहेजा गया',
    save: 'लाभ सहेजें',
    benefitInfo: 'लाभ की जानकारी',
    eligibilityInfo: 'पात्रता की जानकारी',
    hideDetails: 'योजना का विवरण छिपाएं',
    viewDetails: 'योजना का विवरण देखें',
    benefits: 'संभावित लाभ',
    eligibility: 'पात्रता की जानकारी',
    documents: 'जांचने योग्य दस्तावेज',
    askScheme: 'इस योजना के बारे में ग्रामसेतु से पूछें',
    noSchemes: 'कोई योजना नहीं मिली',
    trySearch: 'खोज के लिए कोई दूसरा शब्द आजमाएं।',
    helpTitle: 'सही सहायता खोजने में मदद चाहिए?',
    helpText: 'अपनी स्थिति ग्रामसेतु को बताएं और संबंधित योजनाओं तथा अगले कदमों को समझें।',
    ask: 'ग्रामसेतु से पूछें',
    notFound: 'श्रेणी नहीं मिली',
    unavailable: 'यह श्रेणी उपलब्ध नहीं हो सकती है।',
    backCategories: 'श्रेणियों पर वापस जाएं',
    disclaimer: 'यह जानकारी फ्रंटएंड विकास के लिए उदाहरण के रूप में है। उपयोग से पहले योजना के नियम, लाभ, पात्रता और दस्तावेजों की आवश्यकताओं को आधिकारिक सरकारी स्रोतों से सत्यापित करें।',
    categories: {
      education: { title: 'शिक्षा', description: 'विद्यार्थियों के लिए छात्रवृत्ति और आर्थिक सहायता।' },
      agriculture: { title: 'कृषि', description: 'कृषि सहायता और किसान कल्याण योजनाएं जानें।' },
      housing: { title: 'आवास', description: 'आवास सहायता और ग्रामीण विकास सहयोग।' },
      employment: { title: 'रोजगार', description: 'आजीविका, रोजगार और कौशल विकास के अवसर।' },
      healthcare: { title: 'स्वास्थ्य सेवा', description: 'स्वास्थ्य सुविधाएं और चिकित्सा सहायता योजनाएं।' },
      'social-welfare': { title: 'सामाजिक कल्याण', description: 'सामाजिक सुरक्षा और सहायता योजनाएं।' },
    },
    schemesData: {
      'Pre-Matric Scholarship': {
        type: 'छात्रवृत्ति',
        description: 'प्री-मैट्रिक स्तर पर पढ़ने वाले पात्र विद्यार्थियों के लिए आर्थिक सहायता।',
        benefit: 'संबंधित योजना के नियमों के अनुसार शैक्षणिक आर्थिक सहायता।',
        eligibility: 'संबंधित छात्रवृत्ति, विद्यार्थी वर्ग और आय के मानदंडों पर निर्भर करता है।',
        documents: ['विद्यार्थी की पहचान', 'आय प्रमाण पत्र', 'स्कूल की जानकारी', 'बैंक खाते की जानकारी'],
      },
      'Post-Matric Scholarship': {
        type: 'छात्रवृत्ति',
        description: 'मैट्रिक के बाद पढ़ाई करने वाले पात्र विद्यार्थियों के लिए आर्थिक सहायता।',
        benefit: 'पात्र शैक्षणिक खर्चों के लिए सहायता।',
        eligibility: 'छात्रवृत्ति के नियमों, पाठ्यक्रम, वर्ग और आय के मानदंडों पर निर्भर करता है।',
        documents: ['पिछली शैक्षणिक अंकसूची', 'आय प्रमाण पत्र', 'प्रवेश की जानकारी', 'बैंक खाते की जानकारी'],
      },
      'PM-KISAN': {
        type: 'किसान सहायता',
        description: 'पात्र भूमि धारक किसान परिवारों के लिए केंद्र सरकार की आय सहायता योजना।',
        benefit: 'योजना के आधिकारिक दिशानिर्देशों के अनुसार आर्थिक सहायता।',
        eligibility: 'भूमि धारणा, अपवर्जन और आधिकारिक सत्यापन की शर्तें लागू होती हैं।',
        documents: ['पहचान दस्तावेज', 'भूमि रिकॉर्ड', 'बैंक खाते की जानकारी'],
      },
      'Pradhan Mantri Fasal Bima Yojana': {
        type: 'फसल बीमा',
        description: 'निर्धारित फसल नुकसान और जोखिमों के विरुद्ध किसानों के लिए फसल बीमा सहायता।',
        benefit: 'अधिसूचित फसलों और बीमा शर्तों के अनुसार कवरेज।',
        eligibility: 'अधिसूचित फसल, क्षेत्र, मौसम और लागू नामांकन नियमों पर निर्भर करता है।',
        documents: ['पहचान दस्तावेज', 'भूमि या खेती के रिकॉर्ड', 'बैंक खाते की जानकारी', 'फसल की जानकारी'],
      },
      'Pradhan Mantri Awaas Yojana - Gramin': {
        type: 'आवास सहायता',
        description: 'पर्याप्त आवास न रखने वाले पात्र ग्रामीण परिवारों के लिए आवास सहायता।',
        benefit: 'लागू सरकारी दिशानिर्देशों के अनुसार आवास सहायता।',
        eligibility: 'ग्रामीण आवास पात्रता और आधिकारिक लाभार्थी चयन मानदंडों पर आधारित।',
        documents: ['पहचान दस्तावेज', 'पते की जानकारी', 'बैंक खाते की जानकारी', 'परिवार से संबंधित रिकॉर्ड'],
      },
      'Mahatma Gandhi National Rural Employment Guarantee Scheme': {
        type: 'ग्रामीण रोजगार',
        description: 'पात्र ग्रामीण परिवारों को मजदूरी आधारित रोजगार के लिए कानूनी ढांचा प्रदान करती है।',
        benefit: 'योजना के प्रावधानों के अनुसार पात्र परिवार एक वित्तीय वर्ष में 100 दिनों तक मजदूरी रोजगार मांग सकते हैं।',
        eligibility: 'अकुशल शारीरिक कार्य करने के इच्छुक ग्रामीण परिवारों के वयस्क सदस्य।',
        documents: ['जॉब कार्ड', 'परिवार की जानकारी', 'बैंक या डाकघर खाते की जानकारी'],
      },
      'Ayushman Bharat - PM-JAY': {
        type: 'स्वास्थ्य सेवा',
        description: 'पात्र परिवारों के लिए स्वास्थ्य सुरक्षा योजना।',
        benefit: 'योजना के नियमों के अनुसार पात्र अस्पतालों में कैशलेस अस्पताल में भर्ती की सुविधा।',
        eligibility: 'लागू लाभार्थी डेटाबेस और आधिकारिक पात्रता मानदंडों पर आधारित।',
        documents: ['पहचान दस्तावेज', 'लाभार्थी पहचान विवरण'],
      },
      'National Social Assistance Programme': {
        type: 'सामाजिक सुरक्षा',
        description: 'पात्र और कमजोर समूहों के लिए विभिन्न सामाजिक सहायता कार्यक्रम।',
        benefit: 'संबंधित पेंशन या कल्याणकारी योजना के अनुसार सहायता।',
        eligibility: 'विशिष्ट कार्यक्रम, आयु, आय और अन्य शर्तों पर निर्भर करता है।',
        documents: ['पहचान दस्तावेज', 'जहां लागू हो आयु प्रमाण', 'आय या पात्रता रिकॉर्ड', 'बैंक खाते की जानकारी'],
      },
    },
  },
};

const schemeNames = {
  education: ['Pre-Matric Scholarship', 'Post-Matric Scholarship'],
  agriculture: ['PM-KISAN', 'Pradhan Mantri Fasal Bima Yojana'],
  housing: ['Pradhan Mantri Awaas Yojana - Gramin'],
  employment: ['Mahatma Gandhi National Rural Employment Guarantee Scheme'],
  healthcare: ['Ayushman Bharat - PM-JAY'],
  'social-welfare': ['National Social Assistance Programme'],
};

function readSavedBenefits() {
  try {
    const saved = JSON.parse(
      localStorage.getItem('gramsetu_saved_benefits') || '[]'
    );
    return Array.isArray(saved) ? saved : [];
  } catch {
    return [];
  }
}

export default function CategorySchemes() {
  const { category } = useParams();
  const { language } = useLanguage();
  const t = translations[language] || translations.en;

  const names = schemeNames[category] || [];
  const categoryTranslation = t.categories[category];

  const [search, setSearch] = useState('');
  const [sortBy, setSortBy] = useState('name');
  const [expandedScheme, setExpandedScheme] = useState(null);
  const [savedBenefits, setSavedBenefits] = useState(readSavedBenefits);

  const schemes = names.map((name) => {
    const data = translations.en.schemesData[name];
    const localized = t.schemesData[name] || data;

    return {
      name,
      type: localized.type,
      description: localized.description,
      benefit: localized.benefit,
      eligibility: localized.eligibility,
      documents: localized.documents,
    };
  });

  const filteredSchemes = useMemo(() => {
    const query = search.trim().toLowerCase();

    let results = schemes.filter((scheme) =>
      !query ||
      `${scheme.name} ${scheme.type} ${scheme.description} ${scheme.eligibility}`
        .toLowerCase()
        .includes(query)
    );

    if (sortBy === 'name') {
      results = [...results].sort((a, b) => a.name.localeCompare(b.name));
    }

    return results;
  }, [search, sortBy, language, category]);

  function isSaved(scheme) {
    return savedBenefits.some(
      (item) => item.id === `${category}::${scheme.name}`
    );
  }

  function toggleSave(scheme) {
    const id = `${category}::${scheme.name}`;

    let updated;

    if (savedBenefits.some((item) => item.id === id)) {
      updated = savedBenefits.filter((item) => item.id !== id);
    } else {
      const englishData = translations.en.schemesData[scheme.name];
      const englishCategory = translations.en.categories[category];

      const newBenefit = {
        id,
        name: scheme.name,
        type: englishData.type,
        category: englishCategory.title,
        description: englishData.description,
        benefit: englishData.benefit,
        eligibility: englishData.eligibility,
        documents: englishData.documents,
      };

      updated = [...savedBenefits, newBenefit];
    }

    setSavedBenefits(updated);
    localStorage.setItem('gramsetu_saved_benefits', JSON.stringify(updated));
    window.dispatchEvent(new Event('savedBenefitsUpdated'));
  }

  if (!categoryTranslation) {
    return (
      <main className="min-h-screen bg-[#F4EBDD] px-6 py-16 text-[#202B45]">
        <div className="mx-auto max-w-3xl rounded-3xl bg-white p-10 text-center">
          <h1 className="text-2xl font-semibold">{t.notFound}</h1>
          <p className="mt-3 text-sm text-[#202B45]/60">{t.unavailable}</p>
          <Link
            to="/schemes"
            className="mt-6 inline-flex items-center gap-2 font-semibold text-[#C66B51]"
          >
            <ArrowLeft size={17} /> {t.backCategories}
          </Link>
        </div>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <div className="mx-auto max-w-6xl px-6 py-12">
        <Link
          to="/schemes"
          className="inline-flex items-center gap-2 text-sm font-medium text-[#202B45]/60 hover:text-[#C66B51]"
        >
          <ArrowLeft size={17} />
          {t.back}
        </Link>

        <section className="mt-9">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-[#C66B51]">
            {t.eyebrow}
          </p>

          <div className="mt-4 flex flex-col justify-between gap-5 md:flex-row md:items-end">
            <div>
              <h1 className="text-4xl font-semibold md:text-6xl">
                {categoryTranslation.title}
                <span className="text-[#C66B51]"> {t.schemes}</span>
              </h1>

              <p className="mt-5 max-w-2xl leading-relaxed text-[#202B45]/65">
                {categoryTranslation.description}
              </p>
            </div>

            <div className="rounded-2xl border border-[#202B45]/10 bg-white/80 px-5 py-4">
              <p className="text-xs text-[#202B45]/50">{t.available}</p>
              <p className="mt-1 text-2xl font-semibold">
                {schemes.length}
                <span className="ml-2 text-sm font-normal text-[#202B45]/50">
                  {t.sample}
                </span>
              </p>
            </div>
          </div>
        </section>

        <section className="mt-10 flex flex-col gap-4 sm:flex-row">
          <div className="flex flex-1 items-center gap-3 rounded-2xl border border-[#202B45]/10 bg-white px-5 py-4">
            <Search size={20} className="shrink-0 text-[#C66B51]" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={t.search}
              className="w-full bg-transparent text-sm outline-none"
            />
            {search && (
              <button
                onClick={() => setSearch('')}
                aria-label={t.clear}
                className="text-[#202B45]/50"
              >
                <X size={18} />
              </button>
            )}
          </div>

          <div className="flex items-center gap-3 rounded-2xl border border-[#202B45]/10 bg-white px-5 py-3">
            <SlidersHorizontal size={18} className="text-[#C66B51]" />
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="bg-transparent text-sm outline-none"
              aria-label={t.sort}
            >
              <option value="name">{t.sortName}</option>
            </select>
          </div>
        </section>

        <div className="mb-5 mt-9 flex items-center justify-between">
          <h2 className="text-xl font-semibold">{t.availableSchemes}</h2>
          <p className="text-sm text-[#202B45]/50">
            {filteredSchemes.length} {t.results}
          </p>
        </div>

        <section className="space-y-5">
          {filteredSchemes.map((scheme) => {
            const saved = isSaved(scheme);
            const expanded = expandedScheme === scheme.name;

            return (
              <article
                key={scheme.name}
                className="rounded-3xl border border-[#202B45]/10 bg-white/85 p-6 transition hover:shadow-md md:p-8"
              >
                <div className="flex flex-col justify-between gap-5 md:flex-row">
                  <div className="flex gap-4">
                    <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[#F4EBDD] text-[#C66B51]">
                      <FileText size={23} />
                    </div>

                    <div>
                      <span className="text-xs font-semibold uppercase tracking-wider text-[#C66B51]">
                        {scheme.type}
                      </span>
                      <h3 className="mt-2 text-xl font-semibold leading-snug">
                        {scheme.name}
                      </h3>
                      <p className="mt-3 max-w-2xl text-sm leading-relaxed text-[#202B45]/60">
                        {scheme.description}
                      </p>
                    </div>
                  </div>

                  <button
                    onClick={() => toggleSave(scheme)}
                    className={`flex h-fit shrink-0 items-center justify-center gap-2 rounded-xl border px-4 py-3 text-sm font-semibold transition ${
                      saved
                        ? 'border-[#C66B51]/30 bg-[#C66B51]/10 text-[#C66B51]'
                        : 'border-[#202B45]/15 bg-white text-[#202B45] hover:border-[#C66B51]'
                    }`}
                  >
                    {saved ? <BookmarkCheck size={18} /> : <Bookmark size={18} />}
                    {saved ? t.saved : t.save}
                  </button>
                </div>

                <div className="mt-6 flex flex-wrap gap-5 border-t border-[#202B45]/10 pt-5 text-sm text-[#202B45]/60">
                  <span className="flex items-center gap-2">
                    <Wallet size={17} className="text-[#C66B51]" />
                    {t.benefitInfo}
                  </span>
                  <span className="flex items-center gap-2">
                    <Users size={17} className="text-[#7892B5]" />
                    {t.eligibilityInfo}
                  </span>
                </div>

                <button
                  onClick={() =>
                    setExpandedScheme(expanded ? null : scheme.name)
                  }
                  className="mt-6 flex w-full items-center justify-between border-t border-[#202B45]/10 pt-5 text-sm font-semibold text-[#C66B51]"
                >
                  {expanded ? t.hideDetails : t.viewDetails}
                  {expanded ? <ChevronUp size={19} /> : <ChevronDown size={19} />}
                </button>

                {expanded && (
                  <div className="mt-5 grid gap-6 md:grid-cols-2">
                    <div>
                      <h4 className="font-semibold">{t.benefits}</h4>
                      <p className="mt-2 text-sm leading-relaxed text-[#202B45]/65">
                        {scheme.benefit}
                      </p>

                      <h4 className="mt-6 font-semibold">{t.eligibility}</h4>
                      <p className="mt-2 text-sm leading-relaxed text-[#202B45]/65">
                        {scheme.eligibility}
                      </p>
                    </div>

                    <div>
                      <h4 className="font-semibold">{t.documents}</h4>
                      <ul className="mt-3 space-y-3">
                        {scheme.documents.map((document) => (
                          <li
                            key={document}
                            className="flex items-center gap-2 text-sm text-[#202B45]/65"
                          >
                            <span className="h-1.5 w-1.5 rounded-full bg-[#C66B51]" />
                            {document}
                          </li>
                        ))}
                      </ul>
                    </div>

                    <Link
                      to="/assistant"
                      state={{
                        initialMessage:
                          language === 'mr'
                            ? `${scheme.name} योजनेची पात्रता आणि पुढील प्रक्रिया समजावून सांगा.`
                            : language === 'hi'
                              ? `${scheme.name} योजना की पात्रता और अगले कदम समझने में मेरी मदद करें।`
                              : `Help me understand the ${scheme.name} scheme, its eligibility and next steps.`,
                      }}
                      className="inline-flex w-fit items-center gap-2 rounded-xl bg-[#202B45] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#344563]"
                    >
                      {t.askScheme}
                      <ArrowRight size={16} />
                    </Link>
                  </div>
                )}
              </article>
            );
          })}

          {filteredSchemes.length === 0 && (
            <div className="rounded-3xl border border-[#202B45]/10 bg-white p-10 text-center">
              <Search size={30} className="mx-auto text-[#C66B51]" />
              <h3 className="mt-4 text-xl font-semibold">{t.noSchemes}</h3>
              <p className="mt-2 text-sm text-[#202B45]/55">{t.trySearch}</p>
              <button
                onClick={() => setSearch('')}
                className="mt-5 font-semibold text-[#C66B51]"
              >
                {t.clear}
              </button>
            </div>
          )}
        </section>

        <section className="mt-12 rounded-3xl bg-[#202B45] p-8 text-white">
          <Sparkles size={25} className="text-[#E6A18B]" />
          <h2 className="mt-5 text-2xl font-semibold">{t.helpTitle}</h2>
          <p className="mt-3 max-w-2xl text-sm leading-relaxed text-white/65">
            {t.helpText}
          </p>
          <Link
            to="/assistant"
            state={{
              initialMessage:
                language === 'mr'
                  ? `${categoryTranslation.title} संबंधित योग्य सरकारी योजना शोधण्यात मला मदत करा.`
                  : language === 'hi'
                    ? `${categoryTranslation.title} से संबंधित सही सरकारी योजनाएं खोजने में मेरी मदद करें।`
                    : `Help me find suitable ${categoryTranslation.title.toLowerCase()} schemes.`,
            }}
            className="mt-6 inline-flex items-center gap-2 font-semibold text-[#E6A18B]"
          >
            {t.ask} <ArrowRight size={17} />
          </Link>
        </section>

        <p className="mt-7 text-center text-xs leading-relaxed text-[#202B45]/45">
          {t.disclaimer}
        </p>
      </div>
    </main>
  );
}
