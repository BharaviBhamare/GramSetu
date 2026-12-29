
import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  FileText,
  FolderOpen,
  ShieldCheck,
  ClipboardList,
  ArrowRight,
  Sparkles,
  CheckCircle2,
  Circle,
  RotateCcw,
  MapPin,
  LockKeyhole,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const schemeDocuments = {
  education: {
    title: 'Post-Matric Scholarship',
    category: 'Education',
    documents: [
      'Previous academic marksheet',
      'Income certificate',
      'Admission confirmation',
      'Bank account details',
      'Applicable category certificate, if required',
    ],
  },
  agriculture: {
    title: 'PM-KISAN',
    category: 'Agriculture',
    documents: [
      'Identity documents',
      'Land ownership records',
      'Bank account details',
      'Other records required for verification',
    ],
  },
  housing: {
    title: 'PM Awaas Yojana - Gramin',
    category: 'Housing',
    documents: [
      'Identity documents',
      'Household details',
      'Bank account details',
      'Relevant housing or beneficiary records',
    ],
  },
  employment: {
    title: 'MGNREGA',
    category: 'Employment',
    documents: [
      'Job card',
      'Household details',
      'Bank or post office account details',
    ],
  },
  healthcare: {
    title: 'Ayushman Bharat - PM-JAY',
    category: 'Healthcare',
    documents: [
      'Identity documents',
      'Beneficiary identification details',
      'Other documents requested by the authorised facility',
    ],
  },
  'social-welfare': {
    title: 'National Social Assistance Programme',
    category: 'Social Welfare',
    documents: [
      'Identity documents',
      'Age proof, where applicable',
      'Income or eligibility records',
      'Bank account details',
    ],
  },
};

const STORAGE_KEY = 'gramsetu_document_checklists';

const translations = {
  en: {
    home: 'Home',
    eyebrow: 'Document Studio',
    title: 'Get your documents ready.',
    intro:
      'Organise your document preparation with scheme-wise checklists. Know what you have ready and what you still need to arrange.',
    library: 'Document library',
    commonCategories: 'Common document categories',
    general: [
      {
        title: 'Identity Proof',
        description: 'Identity documents accepted by the relevant service.',
        examples: 'Examples: Aadhaar or Voter ID, where accepted.',
      },
      {
        title: 'Address Proof',
        description: 'Documents used to verify residential details.',
        examples: 'Examples: Residence certificate or accepted utility bill.',
      },
      {
        title: 'Income Certificate',
        description: 'Income-related proof where required by a scheme.',
        examples: 'Issued by the appropriate government authority.',
      },
      {
        title: 'Education Records',
        description: 'Academic records for eligible student programmes.',
        examples: 'Examples: Mark sheets and admission proof.',
      },
    ],
    checklist: 'Your checklist',
    preparation: 'Scheme-wise preparation',
    selectScheme: 'Select a scheme',
    categories: {
      Education: 'Education',
      Agriculture: 'Agriculture',
      Housing: 'Housing',
      Employment: 'Employment',
      Healthcare: 'Healthcare',
      'Social Welfare': 'Social Welfare',
    },
    schemes: {
      education: 'Post-Matric Scholarship',
      agriculture: 'PM-KISAN',
      housing: 'PM Awaas Yojana - Gramin',
      employment: 'MGNREGA',
      healthcare: 'Ayushman Bharat - PM-JAY',
      'social-welfare': 'National Social Assistance Programme',
    },
    documents: {
      'Previous academic marksheet': 'Previous academic marksheet',
      'Income certificate': 'Income certificate',
      'Admission confirmation': 'Admission confirmation',
      'Bank account details': 'Bank account details',
      'Applicable category certificate, if required':
        'Applicable category certificate, if required',
      'Identity documents': 'Identity documents',
      'Land ownership records': 'Land ownership records',
      'Other records required for verification':
        'Other records required for verification',
      'Household details': 'Household details',
      'Relevant housing or beneficiary records':
        'Relevant housing or beneficiary records',
      'Job card': 'Job card',
      'Bank or post office account details':
        'Bank or post office account details',
      'Beneficiary identification details':
        'Beneficiary identification details',
      'Other documents requested by the authorised facility':
        'Other documents requested by the authorised facility',
      'Age proof, where applicable': 'Age proof, where applicable',
      'Income or eligibility records': 'Income or eligibility records',
    },
    progress: 'Preparation progress',
    markedReady: 'marked ready',
    documentsToReview: 'Documents to review',
    reset: 'Reset checklist',
    resetConfirm: 'Reset this scheme document checklist?',
    digilocker: 'DigiLocker',
    digilockerDescription: 'Explore access to your digital documents.',
    nearby: 'Nearby Centres',
    nearbyDescription: 'Find nearby service and assistance centres.',
    guidanceTitle: 'Not sure which documents you need?',
    guidanceDescription:
      'Ask GramSetu about a particular scheme to understand its document requirements and where official documents can be obtained.',
    guidanceButton: 'Get document guidance',
    guidancePrompt: (scheme) =>
      `Help me understand the document requirements for ${scheme}.`,
    privacy:
      'Only checklist selections are stored in this browser. No identity documents are uploaded or stored. These sample requirements must be verified through the relevant official government source before applying.',
  },

  mr: {
    home: 'मुख्यपृष्ठ',
    eyebrow: 'दस्तऐवज केंद्र',
    title: 'तुमची कागदपत्रे तयार ठेवा.',
    intro:
      'प्रत्येक योजनेसाठी स्वतंत्र यादी वापरून कागदपत्रांची तयारी व्यवस्थित करा. कोणती कागदपत्रे तयार आहेत आणि कोणती मिळवायची आहेत हे जाणून घ्या.',
    library: 'कागदपत्र संग्रह',
    commonCategories: 'सामान्य कागदपत्रांचे प्रकार',
    general: [
      {
        title: 'ओळखीचा पुरावा',
        description: 'संबंधित सेवेसाठी स्वीकारली जाणारी ओळखपत्रे.',
        examples: 'उदाहरणे: आधार कार्ड किंवा मतदार ओळखपत्र, लागू असल्यास.',
      },
      {
        title: 'पत्त्याचा पुरावा',
        description: 'निवासी पत्ता पडताळण्यासाठी वापरली जाणारी कागदपत्रे.',
        examples: 'उदाहरणे: रहिवासी प्रमाणपत्र किंवा मान्यताप्राप्त उपयोगिता बिल.',
      },
      {
        title: 'उत्पन्न प्रमाणपत्र',
        description: 'योजनेनुसार आवश्यक असलेला उत्पन्नाचा पुरावा.',
        examples: 'संबंधित शासकीय प्राधिकरणाकडून जारी केलेले.',
      },
      {
        title: 'शैक्षणिक कागदपत्रे',
        description: 'विद्यार्थ्यांसाठीच्या योजनांमध्ये आवश्यक शैक्षणिक नोंदी.',
        examples: 'उदाहरणे: गुणपत्रिका आणि प्रवेशाचा पुरावा.',
      },
    ],
    checklist: 'तुमची तपासणी यादी',
    preparation: 'योजनानुसार कागदपत्रांची तयारी',
    selectScheme: 'योजना निवडा',
    categories: {
      Education: 'शिक्षण',
      Agriculture: 'शेती',
      Housing: 'निवास',
      Employment: 'रोजगार',
      Healthcare: 'आरोग्य',
      'Social Welfare': 'सामाजिक कल्याण',
    },
    schemes: {
      education: 'मॅट्रिकोत्तर शिष्यवृत्ती',
      agriculture: 'पीएम-किसान',
      housing: 'प्रधानमंत्री आवास योजना - ग्रामीण',
      employment: 'मनरेगा',
      healthcare: 'आयुष्मान भारत - पीएम-जेएवाय',
      'social-welfare': 'राष्ट्रीय सामाजिक सहाय्य कार्यक्रम',
    },
    documents: {
      'Previous academic marksheet': 'मागील शैक्षणिक वर्षाची गुणपत्रिका',
      'Income certificate': 'उत्पन्न प्रमाणपत्र',
      'Admission confirmation': 'प्रवेश निश्चितीचा पुरावा',
      'Bank account details': 'बँक खात्याचा तपशील',
      'Applicable category certificate, if required':
        'लागू असल्यास प्रवर्ग प्रमाणपत्र',
      'Identity documents': 'ओळखीची कागदपत्रे',
      'Land ownership records': 'जमीन मालकीची कागदपत्रे',
      'Other records required for verification':
        'पडताळणीसाठी आवश्यक इतर नोंदी',
      'Household details': 'कुटुंबाची माहिती',
      'Relevant housing or beneficiary records':
        'संबंधित निवास किंवा लाभार्थी नोंदी',
      'Job card': 'जॉब कार्ड',
      'Bank or post office account details':
        'बँक किंवा पोस्ट ऑफिस खात्याचा तपशील',
      'Beneficiary identification details': 'लाभार्थी ओळख तपशील',
      'Other documents requested by the authorised facility':
        'अधिकृत केंद्राने मागितलेली इतर कागदपत्रे',
      'Age proof, where applicable': 'लागू असल्यास वयाचा पुरावा',
      'Income or eligibility records': 'उत्पन्न किंवा पात्रतेशी संबंधित नोंदी',
    },
    progress: 'तयारीची प्रगती',
    markedReady: 'कागदपत्रे तयार असल्याचे चिन्हांकित',
    documentsToReview: 'तपासायची कागदपत्रे',
    reset: 'यादी पुन्हा सुरू करा',
    resetConfirm: 'या योजनेची कागदपत्र तपासणी यादी रीसेट करायची आहे का?',
    digilocker: 'डिजिलॉकर',
    digilockerDescription: 'तुमच्या डिजिटल कागदपत्रांच्या उपलब्धतेबद्दल जाणून घ्या.',
    nearby: 'जवळची केंद्रे',
    nearbyDescription: 'जवळील सेवा आणि सहाय्य केंद्रे शोधा.',
    guidanceTitle: 'कोणती कागदपत्रे लागतील याबद्दल खात्री नाही?',
    guidanceDescription:
      'एखाद्या विशिष्ट योजनेसाठी आवश्यक कागदपत्रे आणि अधिकृत कागदपत्रे कुठे मिळतील हे समजून घेण्यासाठी GramSetu ला विचारा.',
    guidanceButton: 'कागदपत्रांबद्दल मार्गदर्शन मिळवा',
    guidancePrompt: (scheme) =>
      `${scheme} या योजनेसाठी आवश्यक असलेली कागदपत्रे समजावून सांगा.`,
    privacy:
      'या ब्राउझरमध्ये फक्त तपासणी यादीतील निवडी जतन केल्या जातात. कोणतीही ओळखपत्रे अपलोड किंवा साठवली जात नाहीत. अर्ज करण्यापूर्वी नमूद केलेल्या कागदपत्रांची माहिती संबंधित अधिकृत शासकीय स्रोताकडून तपासा.',
  },

  hi: {
    home: 'होम',
    eyebrow: 'दस्तावेज़ केंद्र',
    title: 'अपने दस्तावेज़ तैयार रखें।',
    intro:
      'योजना के अनुसार चेकलिस्ट का उपयोग करके अपने दस्तावेज़ व्यवस्थित करें। जानें कि कौन से दस्तावेज़ तैयार हैं और किनकी व्यवस्था करनी बाकी है।',
    library: 'दस्तावेज़ संग्रह',
    commonCategories: 'सामान्य दस्तावेज़ श्रेणियाँ',
    general: [
      {
        title: 'पहचान प्रमाण',
        description: 'संबंधित सेवा द्वारा स्वीकार किए जाने वाले पहचान दस्तावेज़।',
        examples: 'उदाहरण: आधार या मतदाता पहचान पत्र, जहाँ स्वीकार हो।',
      },
      {
        title: 'पते का प्रमाण',
        description: 'निवास का पता सत्यापित करने के लिए उपयोग किए जाने वाले दस्तावेज़।',
        examples: 'उदाहरण: निवास प्रमाणपत्र या मान्य उपयोगिता बिल।',
      },
      {
        title: 'आय प्रमाणपत्र',
        description: 'योजना के अनुसार आवश्यक आय संबंधी प्रमाण।',
        examples: 'संबंधित सरकारी प्राधिकरण द्वारा जारी किया गया।',
      },
      {
        title: 'शैक्षणिक रिकॉर्ड',
        description: 'पात्र छात्र योजनाओं के लिए आवश्यक शैक्षणिक रिकॉर्ड।',
        examples: 'उदाहरण: अंकसूची और प्रवेश का प्रमाण।',
      },
    ],
    checklist: 'आपकी चेकलिस्ट',
    preparation: 'योजना के अनुसार तैयारी',
    selectScheme: 'योजना चुनें',
    categories: {
      Education: 'शिक्षा',
      Agriculture: 'कृषि',
      Housing: 'आवास',
      Employment: 'रोज़गार',
      Healthcare: 'स्वास्थ्य',
      'Social Welfare': 'सामाजिक कल्याण',
    },
    schemes: {
      education: 'मैट्रिकोत्तर छात्रवृत्ति',
      agriculture: 'पीएम-किसान',
      housing: 'प्रधानमंत्री आवास योजना - ग्रामीण',
      employment: 'मनरेगा',
      healthcare: 'आयुष्मान भारत - पीएम-जेएवाई',
      'social-welfare': 'राष्ट्रीय सामाजिक सहायता कार्यक्रम',
    },
    documents: {
      'Previous academic marksheet': 'पिछले शैक्षणिक वर्ष की अंकसूची',
      'Income certificate': 'आय प्रमाणपत्र',
      'Admission confirmation': 'प्रवेश की पुष्टि',
      'Bank account details': 'बैंक खाते का विवरण',
      'Applicable category certificate, if required':
        'आवश्यक होने पर संबंधित श्रेणी प्रमाणपत्र',
      'Identity documents': 'पहचान दस्तावेज़',
      'Land ownership records': 'भूमि स्वामित्व रिकॉर्ड',
      'Other records required for verification':
        'सत्यापन के लिए आवश्यक अन्य रिकॉर्ड',
      'Household details': 'परिवार का विवरण',
      'Relevant housing or beneficiary records':
        'संबंधित आवास या लाभार्थी रिकॉर्ड',
      'Job card': 'जॉब कार्ड',
      'Bank or post office account details':
        'बैंक या डाकघर खाते का विवरण',
      'Beneficiary identification details': 'लाभार्थी पहचान विवरण',
      'Other documents requested by the authorised facility':
        'अधिकृत केंद्र द्वारा माँगे गए अन्य दस्तावेज़',
      'Age proof, where applicable': 'जहाँ लागू हो वहाँ आयु प्रमाण',
      'Income or eligibility records': 'आय या पात्रता संबंधी रिकॉर्ड',
    },
    progress: 'तैयारी की प्रगति',
    markedReady: 'दस्तावेज़ तैयार चिह्नित',
    documentsToReview: 'जाँचने के लिए दस्तावेज़',
    reset: 'चेकलिस्ट रीसेट करें',
    resetConfirm: 'इस योजना की दस्तावेज़ चेकलिस्ट रीसेट करें?',
    digilocker: 'डिजिलॉकर',
    digilockerDescription: 'अपने डिजिटल दस्तावेज़ों तक पहुँचने के बारे में जानें।',
    nearby: 'नज़दीकी केंद्र',
    nearbyDescription: 'नज़दीकी सेवा और सहायता केंद्र खोजें।',
    guidanceTitle: 'समझ नहीं आ रहा कि कौन से दस्तावेज़ चाहिए?',
    guidanceDescription:
      'किसी विशेष योजना के दस्तावेज़ों की आवश्यकताएँ और आधिकारिक दस्तावेज़ कहाँ से प्राप्त किए जा सकते हैं, यह समझने के लिए GramSetu से पूछें।',
    guidanceButton: 'दस्तावेज़ संबंधी मार्गदर्शन पाएँ',
    guidancePrompt: (scheme) =>
      `${scheme} योजना के लिए आवश्यक दस्तावेज़ों के बारे में समझाएँ।`,
    privacy:
      'इस ब्राउज़र में केवल चेकलिस्ट के चयन सहेजे जाते हैं। कोई पहचान दस्तावेज़ अपलोड या संग्रहित नहीं किया जाता। आवेदन करने से पहले इन नमूना आवश्यकताओं की पुष्टि संबंधित आधिकारिक सरकारी स्रोत से करें।',
  },
};

const generalIcons = [
  ShieldCheck,
  FolderOpen,
  FileText,
  ClipboardList,
];

function readChecklists() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');

    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      return {};
    }

    const valid = {};

    Object.entries(data).forEach(([key, value]) => {
      if (schemeDocuments[key] && Array.isArray(value)) {
        valid[key] = [
          ...new Set(
            value.filter((item) =>
              schemeDocuments[key].documents.includes(item)
            )
          ),
        ];
      }
    });

    return valid;
  } catch {
    return {};
  }
}

export default function DocumentStudio() {
  const { language } = useLanguage();
  const content = translations[language] || translations.en;

  const [selectedScheme, setSelectedScheme] = useState('education');
  const [checklists, setChecklists] = useState(readChecklists);

  const currentScheme = schemeDocuments[selectedScheme];
  const completedDocuments = checklists[selectedScheme] || [];

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(checklists));
  }, [checklists]);

  const progress = useMemo(() => {
    return Math.round(
      (completedDocuments.length / currentScheme.documents.length) * 100
    );
  }, [completedDocuments, currentScheme]);

  function toggleDocument(document) {
    setChecklists((previous) => {
      const current = previous[selectedScheme] || [];

      const updated = current.includes(document)
        ? current.filter((item) => item !== document)
        : [...current, document];

      return {
        ...previous,
        [selectedScheme]: updated,
      };
    });
  }

  function resetChecklist() {
    if (window.confirm(content.resetConfirm)) {
      setChecklists((previous) => ({
        ...previous,
        [selectedScheme]: [],
      }));
    }
  }

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <header className="border-b border-[#202B45]/10 px-6 py-5">
        <div className="mx-auto max-w-6xl">
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-sm text-[#202B45]/60 hover:text-[#C66B51]"
          >
            <ArrowLeft size={18} /> {content.home}
          </Link>
        </div>
      </header>

      <section className="mx-auto max-w-6xl px-6 py-14">
        <div className="flex items-center gap-3 text-[#C66B51]">
          <FileText size={21} />
          <span className="text-sm font-semibold uppercase tracking-widest">
            {content.eyebrow}
          </span>
        </div>

        <h1 className="mt-5 text-4xl font-semibold md:text-5xl">
          {content.title}
        </h1>

        <p className="mt-5 max-w-2xl leading-relaxed text-[#202B45]/60">
          {content.intro}
        </p>

        <section className="mt-12">
          <p className="text-sm font-semibold uppercase tracking-widest text-[#C66B51]">
            {content.library}
          </p>

          <h2 className="mt-2 text-2xl font-semibold">
            {content.commonCategories}
          </h2>

          <div className="mt-6 grid gap-5 sm:grid-cols-2">
            {content.general.map((document, index) => {
              const Icon = generalIcons[index];

              return (
                <article
                  key={document.title}
                  className="rounded-3xl border border-[#202B45]/10 bg-white/80 p-6"
                >
                  <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#7892B5]/15 text-[#7892B5]">
                    <Icon size={24} />
                  </div>

                  <h3 className="mt-5 text-lg font-semibold">
                    {document.title}
                  </h3>

                  <p className="mt-2 text-sm leading-relaxed text-[#202B45]/60">
                    {document.description}
                  </p>

                  <p className="mt-4 text-xs text-[#C66B51]">
                    {document.examples}
                  </p>
                </article>
              );
            })}
          </div>
        </section>

        <section className="mt-14 rounded-3xl border border-[#202B45]/10 bg-white/85 p-6 md:p-9">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#C66B51]/10 text-[#C66B51]">
              <ClipboardList size={24} />
            </div>

            <div>
              <p className="text-sm text-[#C66B51]">{content.checklist}</p>
              <h2 className="text-xl font-semibold">
                {content.preparation}
              </h2>
            </div>
          </div>

          <div className="mt-8">
            <label
              htmlFor="scheme-select"
              className="mb-2 block text-sm font-semibold"
            >
              {content.selectScheme}
            </label>

            <select
              id="scheme-select"
              value={selectedScheme}
              onChange={(e) => setSelectedScheme(e.target.value)}
              className="w-full rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 text-sm outline-none focus:border-[#C66B51]"
            >
              {Object.entries(schemeDocuments).map(([key, scheme]) => (
                <option key={key} value={key}>
                  {content.schemes[key]} — {content.categories[scheme.category]}
                </option>
              ))}
            </select>
          </div>

          <div className="mt-8 rounded-2xl bg-[#F4EBDD] p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-xs uppercase tracking-wider text-[#202B45]/50">
                  {content.progress}
                </p>
                <h3 className="mt-2 text-2xl font-semibold">
                  {progress}%
                </h3>
              </div>

              <p className="text-sm text-[#202B45]/55">
                {completedDocuments.length} of {currentScheme.documents.length}{' '}
                {content.markedReady}
              </p>
            </div>

            <div
              className="mt-5 h-3 overflow-hidden rounded-full bg-[#202B45]/10"
              role="progressbar"
              aria-valuenow={progress}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label={content.progress}
            >
              <div
                className="h-full rounded-full bg-[#789276] transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>

          <div className="mt-8">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h3 className="text-lg font-semibold">
                {content.documentsToReview}
              </h3>

              <button
                onClick={resetChecklist}
                disabled={completedDocuments.length === 0}
                className="inline-flex items-center gap-2 text-sm font-semibold text-[#C66B51] disabled:opacity-40"
              >
                <RotateCcw size={15} />
                {content.reset}
              </button>
            </div>

            <div className="mt-5 space-y-3">
              {currentScheme.documents.map((document) => {
                const checked = completedDocuments.includes(document);

                return (
                  <label
                    key={document}
                    className={`flex cursor-pointer items-center gap-4 rounded-2xl border p-4 transition ${
                      checked
                        ? 'border-[#789276]/40 bg-[#789276]/[0.07]'
                        : 'border-[#202B45]/10 bg-white hover:border-[#C66B51]/40'
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleDocument(document)}
                      className="h-5 w-5 accent-[#789276]"
                    />

                    <span className="flex-1 text-sm font-medium">
                      {content.documents[document] || document}
                    </span>

                    {checked ? (
                      <CheckCircle2
                        size={20}
                        className="text-[#789276]"
                      />
                    ) : (
                      <Circle
                        size={20}
                        className="text-[#202B45]/25"
                      />
                    )}
                  </label>
                );
              })}
            </div>
          </div>
        </section>

        <section className="mt-10 grid gap-5 sm:grid-cols-2">
          <Link
            to="/digilocker"
            className="flex items-center justify-between gap-4 rounded-3xl border border-[#202B45]/10 bg-white/80 p-6 transition hover:border-[#C66B51]/40"
          >
            <div>
              <p className="font-semibold">{content.digilocker}</p>
              <p className="mt-2 text-sm text-[#202B45]/55">
                {content.digilockerDescription}
              </p>
            </div>
            <ArrowRight size={20} className="shrink-0 text-[#C66B51]" />
          </Link>

          <Link
            to="/nearby-centres"
            className="flex items-center justify-between gap-4 rounded-3xl border border-[#202B45]/10 bg-white/80 p-6 transition hover:border-[#C66B51]/40"
          >
            <div>
              <p className="font-semibold">{content.nearby}</p>
              <p className="mt-2 text-sm text-[#202B45]/55">
                {content.nearbyDescription}
              </p>
            </div>
            <MapPin size={20} className="shrink-0 text-[#C66B51]" />
          </Link>
        </section>

        <section className="mt-10 rounded-3xl bg-[#202B45] p-8 text-white md:p-10">
          <Sparkles size={24} className="text-[#E6A18B]" />

          <h2 className="mt-5 text-2xl font-semibold">
            {content.guidanceTitle}
          </h2>

          <p className="mt-3 max-w-2xl leading-relaxed text-white/65">
            {content.guidanceDescription}
          </p>

          <Link
            to="/assistant"
            state={{
              initialMessage: content.guidancePrompt(
                content.schemes[selectedScheme]
              ),
            }}
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#C66B51] px-6 py-3 font-semibold"
          >
            {content.guidanceButton}
            <ArrowRight size={17} />
          </Link>
        </section>

        <div className="mt-8 flex items-start gap-3 text-xs leading-relaxed text-[#202B45]/50">
          <LockKeyhole size={17} className="mt-0.5 shrink-0" />
          <p>{content.privacy}</p>
        </div>
      </section>
    </main>
  );
}
