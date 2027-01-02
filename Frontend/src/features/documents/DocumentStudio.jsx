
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
  Upload,
  Trash2,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import {
  getDocuments,
  uploadDocument,
  deleteDocument,
  getSchemes,
  getDocumentReadiness,
  analyzeRejection,
} from '../../services/api';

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
  const [uploadedDocs, setUploadedDocs] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadDocType, setUploadDocType] = useState('auto');
  const [docError, setDocError] = useState('');
  const [docSuccess, setDocSuccess] = useState('');
  const [dbSchemes, setDbSchemes] = useState([]);
  const [readinessSchemeId, setReadinessSchemeId] = useState('');
  const [readiness, setReadiness] = useState(null);
  const [rejectionText, setRejectionText] = useState('');
  const [rejectionCategory, setRejectionCategory] = useState('');
  const [rejectionSchemeId, setRejectionSchemeId] = useState('');
  const [rejectionResult, setRejectionResult] = useState(null);
  const [rejectionLoading, setRejectionLoading] = useState(false);
  const [rejectionError, setRejectionError] = useState('');
  const [isGuest, setIsGuest] = useState(() => !sessionStorage.getItem('gramsetu_token'));

  useEffect(() => {
    const syncAuth = () => setIsGuest(!sessionStorage.getItem('gramsetu_token'));
    window.addEventListener('gramsetuAuthChanged', syncAuth);
    window.addEventListener('gramsetuAuthExpired', syncAuth);
    window.addEventListener('storage', syncAuth);
    return () => {
      window.removeEventListener('gramsetuAuthChanged', syncAuth);
      window.removeEventListener('gramsetuAuthExpired', syncAuth);
      window.removeEventListener('storage', syncAuth);
    };
  }, []);

  const currentScheme = schemeDocuments[selectedScheme];
  const completedDocuments = checklists[selectedScheme] || [];

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(checklists));
  }, [checklists]);

  useEffect(() => {
    let active = true;
    getSchemes({ include_unverified: true, limit: 50 })
      .then((res) => {
        if (!active) return;
        const rows = res.schemes || [];
        setDbSchemes(rows);
        if (rows.length > 0) {
          setReadinessSchemeId((prev) => prev || rows[0].scheme_id);
        }
      })
      .catch(() => {});

    const token = sessionStorage.getItem('gramsetu_token');
    if (token) {
      getDocuments()
        .then((res) => {
          if (active) setUploadedDocs(res.documents || []);
        })
        .catch(() => {
          // Keep existing checklist view usable if backend is offline
        });
    }
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    const token = sessionStorage.getItem('gramsetu_token');
    if (!token || !readinessSchemeId) return;
    let active = true;
    getDocumentReadiness(readinessSchemeId)
      .then((res) => {
        if (active) setReadiness(res);
      })
      .catch(() => {
        if (active) setReadiness(null);
      });
    return () => {
      active = false;
    };
  }, [readinessSchemeId, uploadedDocs]);

  async function compressImageIfLarge(file) {
    if (!file.type.startsWith('image/') || file.size <= 250 * 1024) {
      return file;
    }
    return new Promise((resolve) => {
      const img = new Image();
      const objectUrl = URL.createObjectURL(file);
      img.onload = () => {
        URL.revokeObjectURL(objectUrl);
        try {
          const maxDim = 1400;
          let { width, height } = img;
          if (width > maxDim || height > maxDim) {
            const ratio = Math.min(maxDim / width, maxDim / height);
            width = Math.round(width * ratio);
            height = Math.round(height * ratio);
          }
          const canvas = document.createElement('canvas');
          canvas.width = width;
          canvas.height = height;
          canvas.getContext('2d').drawImage(img, 0, 0, width, height);
          canvas.toBlob(
            (blob) => {
              if (!blob || blob.size >= file.size) {
                resolve(file);
              } else {
                const newName = file.name.replace(/\.(png|jpg|jpeg|webp)$/i, '.jpg');
                resolve(new File([blob], newName, { type: 'image/jpeg' }));
              }
            },
            'image/jpeg',
            0.7
          );
        } catch {
          resolve(file);
        }
      };
      img.onerror = () => {
        URL.revokeObjectURL(objectUrl);
        resolve(file);
      };
      img.src = objectUrl;
    });
  }

  async function handleFileUpload(event) {
    const rawFile = event.target.files?.[0];
    event.target.value = '';
    if (!rawFile) return;

    setDocError('');
    setDocSuccess('');
    setUploading(true);
    try {
      const fileToSend = await compressImageIfLarge(rawFile);
      const result = await uploadDocument(fileToSend, uploadDocType, true);
      setUploadedDocs((prev) => {
        const exists = prev.some((d) => d.document_id === result.document_id);
        return exists
          ? prev.map((d) => (d.document_id === result.document_id ? result : d))
          : [result, ...prev];
      });
      const statusNote = result.document_status === 'uploaded'
        ? 'uploaded (text review required on cloud server)'
        : `processed (${result.document_type})`;
      setDocSuccess(
        result.duplicate
          ? `${result.document_name} is already uploaded.`
          : `${result.document_name} ${statusNote}.`
      );
    } catch (err) {
      const detail = err.response?.data?.detail;
      const sizeKb = Math.round(rawFile.size / 1024);
      const msg = Array.isArray(detail)
        ? detail.map((d) => d.msg || String(d)).join(', ')
        : typeof detail === 'string'
        ? detail
        : err.message === 'Failed to fetch'
        ? `Upload connection dropped (${rawFile.name}, ${sizeKb} KB). Try a smaller file under 200 KB or run the local backend.`
        : err.message
        ? `Document upload failed: ${err.message}`
        : 'Document upload failed. Check file format and backend status.';
      setDocError(msg);
    } finally {
      setUploading(false);
    }
  }

  async function handleDeleteDoc(documentId) {
    try {
      await deleteDocument(documentId);
      setUploadedDocs((prev) => prev.filter((d) => d.document_id !== documentId));
    } catch {
      setDocError('Could not remove document.');
    }
  }

  async function handleAnalyzeRejection(e) {
    e.preventDefault();
    const cleaned = rejectionText.trim();
    if (cleaned.length < 3) {
      setRejectionError(
        language === 'mr'
          ? 'कृपया किमान ३ अक्षरांचे नकार कारण लिहा.'
          : language === 'hi'
          ? 'कृपया कम से कम 3 अक्षरों का अस्वीकृति कारण लिखें।'
          : 'Please enter at least 3 characters describing the rejection reason.'
      );
      return;
    }
    setRejectionError('');
    setRejectionLoading(true);
    try {
      const res = await analyzeRejection({
        rejection_text: cleaned,
        reason_category: rejectionCategory || undefined,
        scheme_id: rejectionSchemeId || undefined,
        language,
      });
      setRejectionResult(res);
    } catch (err) {
      const detail = err.response?.data?.detail;
      const msg = Array.isArray(detail)
        ? detail.map((d) => d.msg || String(d)).join(', ')
        : typeof detail === 'string'
        ? detail
        : language === 'mr'
        ? 'विश्लेषण करताना त्रुटी आली. कृपया बॅकएंड सुरू असल्याची खात्री करा.'
        : language === 'hi'
        ? 'विश्लेषण करते समय त्रुटि हुई। कृपया बैकएंड की जाँच करें।'
        : 'Could not analyze rejection reason. Please make sure the backend is running.';
      setRejectionError(msg);
    } finally {
      setRejectionLoading(false);
    }
  }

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

        <section className="mt-10 rounded-3xl border border-[#202B45]/10 bg-white/85 p-6 md:p-9">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#7892B5]/15 text-[#7892B5]">
                <Upload size={22} />
              </div>
              <div>
                <h2 className="text-xl font-semibold">Document Intelligence</h2>
                <p className="text-xs text-[#202B45]/55 mt-0.5">
                  PDF, DOCX, TXT, PNG, JPG — OCR &amp; readiness check (not official verification)
                </p>
              </div>
            </div>

            {isGuest ? (
              <Link
                to="/login"
                state={{ from: '/documents' }}
                className="inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#C66B51]"
              >
                <Upload size={16} />
                Sign In to Upload
              </Link>
            ) : (
              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={uploadDocType}
                  onChange={(e) => setUploadDocType(e.target.value)}
                  aria-label="Document type"
                  className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/60 px-3 py-2.5 text-xs font-medium text-[#202B45] outline-none focus:border-[#C66B51]"
                >
                  <option value="auto">Auto-detect type</option>
                  <option value="identity">Identity Proof (Aadhaar / ID)</option>
                  <option value="bank">Bank Account / Passbook</option>
                  <option value="land">Land Record (7/12 / Khasra)</option>
                  <option value="income">Income Certificate</option>
                  <option value="residence">Residence / Domicile</option>
                  <option value="address">Address Proof / Ration Card</option>
                  <option value="caste_certificate">Caste Certificate</option>
                  <option value="birth">Birth Certificate</option>
                  <option value="education">Education / Marksheet</option>
                  <option value="medical">Medical / Disability</option>
                </select>
                <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-[#202B45] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#C66B51]">
                  <Upload size={16} />
                  {uploading ? 'Processing...' : 'Upload Document'}
                  <input
                    type="file"
                    accept=".pdf,.docx,.txt,.png,.jpg,.jpeg"
                    onChange={handleFileUpload}
                    disabled={uploading}
                    className="hidden"
                  />
                </label>
              </div>
            )}
          </div>

          {docError && (
            <p className="mt-4 rounded-xl border border-[#C66B51]/30 bg-[#C66B51]/10 px-4 py-3 text-sm text-[#202B45]">
              {docError}
            </p>
          )}
          {docSuccess && (
            <p className="mt-4 rounded-xl border border-[#789276]/40 bg-[#789276]/10 px-4 py-3 text-sm text-[#202B45]">
              {docSuccess}
            </p>
          )}

          {uploadedDocs.length > 0 && (
            <div className="mt-6 space-y-3">
              {uploadedDocs.map((doc) => {
                const warnings = doc.ocr_result?.extracted_data?.quality?.warnings || [];
                const fields = doc.ocr_result?.extracted_data?.fields || {};
                const fieldKeys = Object.keys(fields);
                return (
                  <div
                    key={doc.document_id}
                    className="rounded-2xl border border-[#202B45]/10 bg-white p-4"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div className="min-w-0">
                        <p className="truncate text-sm font-semibold">{doc.document_name}</p>
                        <p className="mt-1 text-xs text-[#202B45]/55">
                          Type: {doc.document_type} • Status: {doc.document_status}
                          {doc.ocr_result?.ocr_engine ? ` • Engine: ${doc.ocr_result.ocr_engine}` : ''}
                        </p>
                      </div>
                      <button
                        type="button"
                        onClick={() => handleDeleteDoc(doc.document_id)}
                        aria-label={`Remove ${doc.document_name}`}
                        className="rounded-xl p-2 text-[#202B45]/45 transition hover:bg-[#C66B51]/10 hover:text-[#C66B51]"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                    {fieldKeys.length > 0 && (
                      <p className="mt-2 text-xs text-[#789276]">
                        Detected fields: {fieldKeys.join(', ')}
                      </p>
                    )}
                    {warnings.length > 0 && (
                      <p className="mt-1 text-xs text-[#C66B51]">
                        {warnings[0]}
                      </p>
                    )}
                  </div>
                );
              })}
            </div>
          )}

          {dbSchemes.length > 0 && !isGuest && (
            <div className="mt-6 border-t border-[#202B45]/10 pt-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-sm font-semibold">Scheme Readiness Check</p>
                <select
                  value={readinessSchemeId}
                  onChange={(e) => setReadinessSchemeId(e.target.value)}
                  className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2 text-xs outline-none focus:border-[#C66B51]"
                >
                  {dbSchemes.map((s) => (
                    <option key={s.scheme_id} value={s.scheme_id}>
                      {s.scheme_name}
                    </option>
                  ))}
                </select>
              </div>
              {readiness && (
                <div className="mt-3 rounded-2xl bg-[#F4EBDD]/70 p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="text-xs font-semibold text-[#202B45]">
                      {readiness.available_count} / {readiness.total_required} document types uploaded ({readiness.readiness_percentage}%)
                    </p>
                  </div>
                  <div className="mt-2 h-2 overflow-hidden rounded-full bg-[#202B45]/10">
                    <div
                      className="h-full rounded-full bg-[#789276] transition-all duration-300"
                      style={{ width: `${Math.min(100, readiness.readiness_percentage || 0)}%` }}
                    />
                  </div>
                  <p className="mt-2 text-xs text-[#202B45]/60">{readiness.message}</p>
                  {readiness.items?.length > 0 && (
                    <ul className="mt-2.5 space-y-1 text-xs">
                      {readiness.items.map((it) => (
                        <li
                          key={`${it.document_type}-${it.document_name}`}
                          className={it.uploaded ? 'text-[#789276] font-medium' : 'text-[#202B45]/60'}
                        >
                          {it.uploaded ? '✓' : '○'} {it.document_name} ({it.uploaded ? 'uploaded — not officially verified' : 'missing'})
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              )}
            </div>
          )}
        </section>

        {/* Innovation: Application Rejection Analyzer */}
        <section className="mt-10 rounded-3xl border border-[#202B45]/10 bg-white/85 p-6 md:p-9">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#C66B51]/10 text-[#C66B51]">
              <ShieldCheck size={22} />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-widest text-[#C66B51]">
                {language === 'mr' ? 'अर्ज दुरुस्ती मदत' : language === 'hi' ? 'आवेदन सुधार सहायता' : 'Application Support'}
              </p>
              <h2 className="text-xl font-semibold">
                {language === 'mr'
                  ? 'अर्ज नाकारण्याचे कारण विश्लेषक'
                  : language === 'hi'
                  ? 'आवेदन अस्वीकृति विश्लेषक'
                  : 'Application Rejection Analyzer'}
              </h2>
            </div>
          </div>

          <p className="mt-3 text-xs leading-relaxed text-[#202B45]/60">
            {language === 'mr'
              ? 'पोर्टलवरील नकार संदेश किंवा कारण येथे पेस्ट करा. GramSetu संभाव्य त्रुटी, दुरुस्तीच्या पायऱ्या आणि योजनेची कागदपत्र यादी दाखवेल.'
              : language === 'hi'
              ? 'पोर्टल पर मिला अस्वीकृति संदेश या कारण यहाँ लिखें। GramSetu संभावित समस्या, सुधार के कदम और दस्तावेज़ सूची दिखाएगा।'
              : 'Paste the rejection message or remark from a government portal to identify likely causes, fix steps, and required scheme documents. Works without login; nothing is stored.'}
          </p>

          <form onSubmit={handleAnalyzeRejection} className="mt-5 space-y-4">
            <textarea
              rows={3}
              value={rejectionText}
              onChange={(e) => setRejectionText(e.target.value)}
              placeholder={
                language === 'mr'
                  ? 'उदा. Aadhaar name mismatch / Bank NPCI DBT not seeded / Blurred income certificate...'
                  : language === 'hi'
                  ? 'उदा. Aadhaar e-KYC pending / Bank IFSC mismatch / Expired income certificate...'
                  : 'e.g. "Application rejected: Aadhaar name mismatch and NPCI DBT not linked to bank account"'
              }
              className="w-full rounded-2xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-3 text-sm outline-none focus:border-[#C66B51]"
            />
            <div className="grid gap-3 sm:grid-cols-2">
              <select
                value={rejectionCategory}
                onChange={(e) => setRejectionCategory(e.target.value)}
                className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none focus:border-[#C66B51]"
              >
                <option value="">
                  {language === 'mr' ? 'कारण प्रकार निवडा (ऐच्छिक)' : language === 'hi' ? 'कारण श्रेणी चुनें (वैकल्पिक)' : 'Select reason category (optional)'}
                </option>
                <option value="aadhaar_ekyc">Aadhaar / e-KYC</option>
                <option value="bank_dbt">Bank / IFSC / NPCI-DBT</option>
                <option value="income_domicile_caste">Income / Domicile / Caste Certificate</option>
                <option value="land_record">Land Record (7/12 / Khasra)</option>
                <option value="incomplete_quality">Blurred / Incomplete Document</option>
                <option value="eligibility_or_duplicate">Eligibility / Duplicate Application</option>
              </select>

              <select
                value={rejectionSchemeId}
                onChange={(e) => setRejectionSchemeId(e.target.value)}
                className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none focus:border-[#C66B51]"
              >
                <option value="">
                  {language === 'mr' ? 'योजना निवडा (ऐच्छिक)' : language === 'hi' ? 'योजना चुनें (वैकल्पिक)' : 'Cross-check with scheme (optional)'}
                </option>
                {dbSchemes.map((s) => (
                  <option key={s.scheme_id} value={s.scheme_id}>
                    {s.scheme_name}
                  </option>
                ))}
              </select>
            </div>
            <button
              type="submit"
              disabled={!rejectionText.trim() || rejectionLoading}
              className="inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-[#C66B51] disabled:opacity-40"
            >
              <Sparkles size={16} />
              {rejectionLoading
                ? '...'
                : language === 'mr'
                ? 'कारणाचे विश्लेषण करा'
                : language === 'hi'
                ? 'कारण का विश्लेषण करें'
                : 'Analyze Rejection'}
            </button>
          </form>

          {rejectionError && (
            <p className="mt-4 rounded-xl border border-[#C66B51]/30 bg-[#C66B51]/10 px-4 py-3 text-xs text-[#202B45]">
              {rejectionError}
            </p>
          )}

          {rejectionResult && (
            <div className="mt-5 space-y-3 rounded-2xl border border-[#202B45]/10 bg-[#F4EBDD]/60 p-5">
              {rejectionResult.detected_causes?.length > 0 ? (
                rejectionResult.detected_causes.map((c) => (
                  <div key={c.code} className="rounded-xl bg-white p-4">
                    <p className="text-sm font-semibold text-[#C66B51]">{c.cause}</p>
                    <p className="mt-1 text-xs leading-relaxed text-[#202B45]/75">{c.fix_step}</p>
                  </div>
                ))
              ) : (
                <p className="text-xs leading-relaxed text-[#202B45]/75">
                  {rejectionResult.general_guidance}
                </p>
              )}

              {rejectionResult.scheme_document_checklist?.length > 0 && (
                <div className="rounded-xl bg-white p-4">
                  <p className="text-xs font-semibold uppercase tracking-wider text-[#202B45]/60">
                    {rejectionResult.scheme_name} — {language === 'mr' ? 'आवश्यक कागदपत्रे' : language === 'hi' ? 'आवश्यक दस्तावेज़' : 'Recorded Document Checklist'}
                  </p>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-[#202B45]/75">
                    {rejectionResult.scheme_document_checklist.map((doc) => (
                      <li key={doc.name}>
                        {doc.name} {doc.mandatory ? '(Mandatory)' : '(Optional)'}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                <p className="text-[11px] text-[#202B45]/55">{rejectionResult.disclaimer}</p>
                {rejectionResult.official_portal_url && (
                  <a
                    href={rejectionResult.official_portal_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="rounded-full bg-[#202B45] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#C66B51] transition"
                  >
                    {language === 'mr' ? 'अधिकृत पोर्टल' : language === 'hi' ? 'आधिकारिक पोर्टल' : 'Open Official Portal'}
                  </a>
                )}
              </div>
            </div>
          )}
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
