import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  Compass,
  Plus,
  Trash2,
  Users,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import {
  analyzeFamilyBenefits,
  discoverEmergencyBenefits,
  findAlternativePaths,
} from '../../services/api';

const labels = {
  en: {
    eyebrow: 'Smart Benefit Tools',
    heading: 'Explore alternatives, family coverage & urgent support.',
    tabAlt: 'Why Not Eligible?',
    tabFamily: 'Family Benefit Intelligence',
    tabEmergency: 'Disaster & Emergency',
    altIntro:
      'See why a scheme may not match your profile and discover genuine alternative schemes from the GramSetu database with fewer or zero rule conflicts.',
    selectScheme: 'Scheme to check (optional)',
    anyScheme: 'Show all matching paths',
    age: 'Age',
    gender: 'Gender',
    state: 'State',
    occupation: 'Occupation',
    income: 'Annual income (₹)',
    findAlt: 'Find Alternatives',
    whyFailed: 'Rule(s) not matched',
    howUnlock: 'Suggested next steps',
    altHeading: 'Alternative schemes to explore',
    viewDetails: 'View Official Details',
    applyPortal: 'Apply on Official Portal',
    openForm: 'Open Registration Form',
    famIntro:
      'Add members of your household to discover which government schemes may cover each person and spot tracked scheme relationships.',
    addMember: 'Add Member',
    analyzeFamily: 'Analyze Family Benefits',
    memberLabel: 'Name / Label',
    relation: 'Relation',
    recordedSum: 'Recorded Fixed Scheme Figures (Preliminary — Not Guaranteed)',
    relationships: 'Tracked Scheme Relationships',
    emgIntro:
      'Select an urgent situation to see immediate preparation steps and matching government schemes currently indexed in GramSetu.',
    emgType: 'Emergency / situation',
    emgFind: 'Find Urgent Support',
    emgSteps: 'Immediate steps',
    emgGap: 'Coverage note',
    emgTypes: [
      { value: 'crop_loss', label: 'Crop Loss / Flood / Drought' },
      { value: 'medical_emergency', label: 'Medical Emergency / Hospitalization' },
      { value: 'job_loss', label: 'Job Loss / Livelihood Disruption' },
      { value: 'housing_damage', label: 'House Damage / Shelter Crisis' },
      { value: 'food_crisis', label: 'Food Security / Ration Need' },
      { value: 'family_bereavement', label: 'Loss of Breadwinner / Destitute' },
      { value: 'disability_support', label: 'Disability Certification & Support' },
      { value: 'water_shortage', label: 'Rural Drinking Water Shortage' },
    ],
    errorMsg: 'Could not reach GramSetu backend. Please verify the server is running.',
  },
  mr: {
    eyebrow: 'स्मार्ट लाभ साधने',
    heading: 'पर्यायी योजना, कौटुंबिक लाभ आणि आपत्कालीन सहाय्य पहा.',
    tabAlt: 'अपात्र का? पर्याय शोधा',
    tabFamily: 'कौटुंबिक लाभ बुद्धिमत्ता',
    tabEmergency: 'आपत्ती व आणीबाणी मदत',
    altIntro:
      'एखादी योजना का जुळली नाही हे समजून घ्या आणि GramSetu डेटाबेसमध्ये कमी अडथळे असलेल्या खऱ्या पर्यायी योजना शोधा.',
    selectScheme: 'तपासायची योजना (ऐच्छिक)',
    anyScheme: 'सर्व जुळणारे पर्याय दाखवा',
    age: 'वय',
    gender: 'लिंग',
    state: 'राज्य',
    occupation: 'व्यवसाय',
    income: 'वार्षिक उत्पन्न (₹)',
    findAlt: 'पर्याय शोधा',
    whyFailed: 'न जुळलेल्या अटी',
    howUnlock: 'पुढील सूचना',
    altHeading: 'पर्यायी योजना',
    viewDetails: 'अधिकृत तपशील पहा',
    applyPortal: 'अधिकृत पोर्टलवर अर्ज करा',
    openForm: 'नोंदणी अर्ज उघडा',
    famIntro:
      'कुटुंबातील सदस्यांची माहिती जोडा आणि प्रत्येकासाठी संभाव्य शासकीय योजना व योजनांमधील संबंध पहा.',
    addMember: 'सदस्य जोडा',
    analyzeFamily: 'कौटुंबिक लाभ तपासा',
    memberLabel: 'नाव / ओळख',
    relation: 'नाते',
    recordedSum: 'नोंदवलेली निश्चित रक्कम (प्राथमिक — हमी नाही)',
    relationships: 'योजनांमधील नोंदवलेले संबंध',
    emgIntro:
      'तातडीची परिस्थिती निवडा आणि त्वरित करायची पावले व GramSetu मधील संबंधित शासकीय योजना पहा.',
    emgType: 'आपत्ती / परिस्थिती',
    emgFind: 'तातडीची मदत शोधा',
    emgSteps: 'तातडीची पावले',
    emgGap: 'महत्त्वाची नोंद',
    emgTypes: [
      { value: 'crop_loss', label: 'पीक नुकसान / पूर / दुष्काळ' },
      { value: 'medical_emergency', label: 'वैद्यकीय आणीबाणी / उपचार' },
      { value: 'job_loss', label: 'रोजगार संकट / उपजीविका' },
      { value: 'housing_damage', label: 'घर नुकसान / निवारा' },
      { value: 'food_crisis', label: 'अन्न सुरक्षा / रेशन मदत' },
      { value: 'family_bereavement', label: 'कुटुंबप्रमुख निधन / निराधार' },
      { value: 'disability_support', label: 'दिव्यांग प्रमाणपत्र व सहाय्य' },
      { value: 'water_shortage', label: 'ग्रामीण पाणी टंचाई' },
    ],
    errorMsg: 'GramSetu बॅकएंडशी संपर्क साधता आला नाही.',
  },
  hi: {
    eyebrow: 'स्मार्ट लाभ उपकरण',
    heading: 'विकल्प, पारिवारिक लाभ और आपातकालीन सहायता जानें।',
    tabAlt: 'अपात्र क्यों? विकल्प',
    tabFamily: 'पारिवारिक लाभ बुद्धिमत्ता',
    tabEmergency: 'आपदा व आपात सहायता',
    altIntro:
      'समझें कि कोई योजना क्यों मेल नहीं खाई और GramSetu डेटाबेस से कम या शून्य बाधाओं वाली वास्तविक वैकल्पिक योजनाएँ खोजें।',
    selectScheme: 'जाँचने की योजना (वैकल्पिक)',
    anyScheme: 'सभी मेल खाते विकल्प दिखाएँ',
    age: 'आयु',
    gender: 'लिंग',
    state: 'राज्य',
    occupation: 'व्यवसाय',
    income: 'वार्षिक आय (₹)',
    findAlt: 'विकल्प खोजें',
    whyFailed: 'मेल न खाने वाले नियम',
    howUnlock: 'अगले सुझाव',
    altHeading: 'देखने योग्य वैकल्पिक योजनाएँ',
    viewDetails: 'आधिकारिक विवरण देखें',
    applyPortal: 'आधिकारिक पोर्टल पर आवेदन करें',
    openForm: 'पंजीकरण फ़ॉर्म खोलें',
    famIntro:
      'अपने परिवार के सदस्यों को जोड़ें और प्रत्येक सदस्य के लिए संभावित सरकारी योजनाएँ एवं उनके संबंध देखें।',
    addMember: 'सदस्य जोड़ें',
    analyzeFamily: 'पारिवारिक लाभ जाँचें',
    memberLabel: 'नाम / पहचान',
    relation: 'रिश्ता',
    recordedSum: 'दर्ज निश्चित योजना राशि (प्रारंभिक — गारंटी नहीं)',
    relationships: 'दर्ज योजना संबंध',
    emgIntro:
      'अपनी आपात स्थिति चुनें और तुरंत करने योग्य कदम व GramSetu में उपलब्ध संबंधित सरकारी योजनाएँ देखें।',
    emgType: 'आपात स्थिति',
    emgFind: 'आपात सहायता खोजें',
    emgSteps: 'तत्काल कदम',
    emgGap: 'महत्वपूर्ण सूचना',
    emgTypes: [
      { value: 'crop_loss', label: 'फसल नुकसान / बाढ़ / सूखा' },
      { value: 'medical_emergency', label: 'चिकित्सा आपातकाल / उपचार' },
      { value: 'job_loss', label: 'रोज़गार संकट / आजीविका' },
      { value: 'housing_damage', label: 'मकान क्षति / आश्रय' },
      { value: 'food_crisis', label: 'खाद्य सुरक्षा / राशन' },
      { value: 'family_bereavement', label: 'कमाने वाले सदस्य का निधन / निराश्रित' },
      { value: 'disability_support', label: 'दिव्यांग प्रमाणपत्र व सहायता' },
      { value: 'water_shortage', label: 'ग्रामीण पेयजल संकट' },
    ],
    errorMsg: 'GramSetu बैकएंड से संपर्क नहीं हो सका।',
  },
};

function SchemeLinks({ scheme, txt }) {
  return (
    <div className="mt-3 flex flex-wrap gap-2">
      {scheme.official_info_url && (
        <a
          href={scheme.official_info_url}
          target="_blank"
          rel="noopener noreferrer"
          className="rounded-full border border-[#202B45]/15 bg-[#F4EBDD]/70 px-3 py-1 text-[11px] font-semibold text-[#202B45] hover:border-[#C66B51]"
        >
          {txt.viewDetails}
        </a>
      )}
      {scheme.application_portal_url && (
        <a
          href={scheme.application_portal_url}
          target="_blank"
          rel="noopener noreferrer"
          className="rounded-full bg-[#202B45] px-3 py-1 text-[11px] font-semibold text-white hover:bg-[#C66B51]"
        >
          {txt.applyPortal}
        </a>
      )}
      {scheme.direct_form_url && (
        <a
          href={scheme.direct_form_url}
          target="_blank"
          rel="noopener noreferrer"
          className="rounded-full bg-[#C66B51] px-3 py-1 text-[11px] font-semibold text-white hover:bg-[#202B45]"
        >
          {txt.openForm}
        </a>
      )}
    </div>
  );
}

export default function BenefitNetworkInnovations({
  nodes = [],
  initialTab = 'alternatives',
  initialSchemeId = '',
}) {
  const { language } = useLanguage();
  const t = labels[language] || labels.en;

  const [activeTab, setActiveTab] = useState(initialTab);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  // Tab 1: Why Not Eligible?
  const [altSchemeId, setAltSchemeId] = useState(initialSchemeId);
  const [altAge, setAltAge] = useState('');
  const [altGender, setAltGender] = useState('');
  const [altState, setAltState] = useState('Maharashtra');
  const [altOccupation, setAltOccupation] = useState('');
  const [altIncome, setAltIncome] = useState('');
  const [altResult, setAltResult] = useState(null);

  // Tab 2: Family Benefit Intelligence
  const [members, setMembers] = useState([
    { label: 'Self', relation: 'head', age: '35', gender: 'male', occupation: 'farmer', state: 'Maharashtra' },
    { label: 'Spouse', relation: 'spouse', age: '32', gender: 'female', occupation: '', state: 'Maharashtra' },
  ]);
  const [familyResult, setFamilyResult] = useState(null);

  // Tab 3: Disaster & Emergency
  const [emergencyType, setEmergencyType] = useState('crop_loss');
  const [emergencyState, setEmergencyState] = useState('Maharashtra');
  const [emergencyResult, setEmergencyResult] = useState(null);

  useEffect(() => {
    if (initialTab) setActiveTab(initialTab);
    if (initialSchemeId) setAltSchemeId(initialSchemeId);
  }, [initialTab, initialSchemeId]);

  const runAlternatives = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await findAlternativePaths({
        scheme_id: altSchemeId || undefined,
        age: altAge ? Number(altAge) : undefined,
        gender: altGender || undefined,
        state: altState || undefined,
        occupation: altOccupation || undefined,
        annual_income: altIncome ? Number(altIncome) : undefined,
        is_farmer: altOccupation === 'farmer' ? true : undefined,
        is_student: altOccupation === 'student' ? true : undefined,
        language,
      });
      setAltResult(res);
    } catch {
      setError(t.errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const runFamily = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const payloadMembers = members
        .filter((m) => m.label.trim())
        .map((m) => ({
          label: m.label.trim(),
          relation: m.relation || 'member',
          age: m.age ? Number(m.age) : undefined,
          gender: m.gender || undefined,
          occupation: m.occupation || undefined,
          state: m.state || undefined,
          is_farmer: m.occupation === 'farmer',
          is_student: m.occupation === 'student',
        }));
      const res = await analyzeFamilyBenefits({ members: payloadMembers, language });
      setFamilyResult(res);
    } catch {
      setError(t.errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const runEmergency = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = await discoverEmergencyBenefits({
        emergency_type: emergencyType,
        state: emergencyState || undefined,
        language,
      });
      setEmergencyResult(res);
    } catch {
      setError(t.errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const updateMember = (idx, field, value) => {
    setMembers((prev) => prev.map((m, i) => (i === idx ? { ...m, [field]: value } : m)));
  };

  const tabs = [
    { id: 'alternatives', label: t.tabAlt, icon: Compass },
    { id: 'family', label: t.tabFamily, icon: Users },
    { id: 'emergency', label: t.tabEmergency, icon: AlertTriangle },
  ];

  return (
    <section
      id="smart-benefit-tools"
      className="mt-12 rounded-3xl border border-[#202B45]/10 bg-white/85 p-6 md:p-8"
    >
      <p className="text-xs font-semibold uppercase tracking-widest text-[#C66B51]">
        {t.eyebrow}
      </p>
      <h2 className="mt-2 text-2xl font-semibold">{t.heading}</h2>

      {/* Contextual Tabs (no extra sidebar pages) */}
      <div className="mt-6 flex flex-wrap gap-2">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const active = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => {
                setActiveTab(tab.id);
                setError('');
              }}
              className={`inline-flex items-center gap-2 rounded-full border px-4 py-2.5 text-xs font-semibold transition ${
                active
                  ? 'border-[#202B45] bg-[#202B45] text-white'
                  : 'border-[#202B45]/15 bg-[#F4EBDD]/60 text-[#202B45] hover:border-[#C66B51]'
              }`}
            >
              <Icon size={15} />
              {tab.label}
            </button>
          );
        })}
      </div>

      {error && (
        <p className="mt-4 rounded-xl border border-[#C66B51]/30 bg-[#C66B51]/10 px-4 py-3 text-xs text-[#202B45]">
          {error}
        </p>
      )}

      {/* TAB 1: Why Not Eligible? – Alternative Path Finder */}
      {activeTab === 'alternatives' && (
        <div className="mt-6">
          <p className="text-sm text-[#202B45]/60">{t.altIntro}</p>
          <form onSubmit={runAlternatives} className="mt-5 grid gap-3 sm:grid-cols-3">
            <select
              value={altSchemeId}
              onChange={(e) => setAltSchemeId(e.target.value)}
              className="sm:col-span-3 rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none focus:border-[#C66B51]"
            >
              <option value="">{t.anyScheme}</option>
              {nodes.map((n) => (
                <option key={n.scheme_id} value={n.scheme_id}>
                  {n.scheme_name}
                </option>
              ))}
            </select>
            <input
              type="number"
              min="0"
              max="110"
              value={altAge}
              onChange={(e) => setAltAge(e.target.value)}
              placeholder={t.age}
              className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none"
            />
            <select
              value={altGender}
              onChange={(e) => setAltGender(e.target.value)}
              className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none"
            >
              <option value="">{t.gender}</option>
              <option value="female">Female</option>
              <option value="male">Male</option>
              <option value="other">Other</option>
            </select>
            <input
              type="text"
              value={altState}
              onChange={(e) => setAltState(e.target.value)}
              placeholder={t.state}
              className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none"
            />
            <select
              value={altOccupation}
              onChange={(e) => setAltOccupation(e.target.value)}
              className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none"
            >
              <option value="">{t.occupation}</option>
              <option value="farmer">Farmer</option>
              <option value="student">Student</option>
              <option value="worker">Worker</option>
              <option value="business">Business / Vendor</option>
            </select>
            <input
              type="number"
              min="0"
              value={altIncome}
              onChange={(e) => setAltIncome(e.target.value)}
              placeholder={t.income}
              className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none"
            />
            <button
              type="submit"
              disabled={loading}
              className="rounded-xl bg-[#202B45] px-5 py-2.5 text-xs font-semibold text-white hover:bg-[#C66B51] transition disabled:opacity-40"
            >
              {loading ? '...' : t.findAlt}
            </button>
          </form>

          {altResult && (
            <div className="mt-6 space-y-4">
              {altResult.target && (
                <div className="rounded-2xl border border-[#C66B51]/30 bg-[#C66B51]/[0.06] p-4">
                  <p className="text-sm font-semibold">{altResult.target.scheme_name}</p>
                  <p className="mt-1 text-xs text-[#202B45]/75">{altResult.target.summary}</p>
                  {altResult.target.failed_rules?.length > 0 && (
                    <p className="mt-2 text-xs text-[#C66B51]">
                      <strong>{t.whyFailed}:</strong> {altResult.target.failed_rules.join(' • ')}
                    </p>
                  )}
                  {altResult.target.how_to_unlock?.length > 0 && (
                    <ul className="mt-2 list-disc pl-5 text-xs text-[#202B45]/70 space-y-1">
                      {altResult.target.how_to_unlock.map((tip) => (
                        <li key={tip}>{tip}</li>
                      ))}
                    </ul>
                  )}
                </div>
              )}

              <p className="text-xs font-semibold uppercase tracking-wider text-[#789276]">
                {t.altHeading} ({altResult.alternatives?.length || 0})
              </p>
              <div className="grid gap-3 sm:grid-cols-2">
                {altResult.alternatives?.map((alt) => (
                  <div
                    key={alt.scheme_id}
                    className="rounded-2xl border border-[#202B45]/10 bg-[#F4EBDD]/50 p-4"
                  >
                    <p className="text-sm font-semibold">{alt.scheme_name}</p>
                    <p className="mt-1 text-[11px] text-[#202B45]/55">
                      {alt.state} • {alt.scheme_category} • {alt.scheme_status.replace(/_/g, ' ')}
                    </p>
                    <p className="mt-1.5 text-xs text-[#789276]">{alt.why_alternative}</p>
                    <SchemeLinks scheme={alt} txt={t} />
                  </div>
                ))}
              </div>
              <p className="text-[11px] text-[#202B45]/50">{altResult.disclaimer}</p>
            </div>
          )}
        </div>
      )}

      {/* TAB 2: Family Benefit Intelligence */}
      {activeTab === 'family' && (
        <div className="mt-6">
          <p className="text-sm text-[#202B45]/60">{t.famIntro}</p>
          <form onSubmit={runFamily} className="mt-5 space-y-3">
            {members.map((m, idx) => (
              <div
                key={idx}
                className="grid gap-2 rounded-2xl border border-[#202B45]/10 bg-[#F4EBDD]/50 p-3 sm:grid-cols-6"
              >
                <input
                  value={m.label}
                  onChange={(e) => updateMember(idx, 'label', e.target.value)}
                  placeholder={t.memberLabel}
                  className="rounded-lg border border-[#202B45]/15 bg-white px-2.5 py-2 text-xs outline-none"
                />
                <input
                  type="number"
                  min="0"
                  max="110"
                  value={m.age}
                  onChange={(e) => updateMember(idx, 'age', e.target.value)}
                  placeholder={t.age}
                  className="rounded-lg border border-[#202B45]/15 bg-white px-2.5 py-2 text-xs outline-none"
                />
                <select
                  value={m.gender}
                  onChange={(e) => updateMember(idx, 'gender', e.target.value)}
                  className="rounded-lg border border-[#202B45]/15 bg-white px-2.5 py-2 text-xs outline-none"
                >
                  <option value="">{t.gender}</option>
                  <option value="female">Female</option>
                  <option value="male">Male</option>
                </select>
                <select
                  value={m.occupation}
                  onChange={(e) => updateMember(idx, 'occupation', e.target.value)}
                  className="rounded-lg border border-[#202B45]/15 bg-white px-2.5 py-2 text-xs outline-none"
                >
                  <option value="">{t.occupation}</option>
                  <option value="farmer">Farmer</option>
                  <option value="student">Student</option>
                  <option value="worker">Worker</option>
                  <option value="business">Business</option>
                </select>
                <input
                  value={m.state}
                  onChange={(e) => updateMember(idx, 'state', e.target.value)}
                  placeholder={t.state}
                  className="rounded-lg border border-[#202B45]/15 bg-white px-2.5 py-2 text-xs outline-none"
                />
                <button
                  type="button"
                  onClick={() => setMembers((prev) => prev.filter((_, i) => i !== idx))}
                  disabled={members.length <= 1}
                  aria-label="Remove member"
                  className="inline-flex items-center justify-center rounded-lg border border-[#202B45]/10 bg-white px-2 py-2 text-[#202B45]/50 hover:text-[#C66B51] disabled:opacity-30"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}

            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() =>
                  members.length < 6 &&
                  setMembers((prev) => [
                    ...prev,
                    { label: `Member ${prev.length + 1}`, relation: 'family', age: '', gender: '', occupation: '', state: 'Maharashtra' },
                  ])
                }
                disabled={members.length >= 6}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#202B45]/15 bg-white px-4 py-2.5 text-xs font-semibold hover:border-[#C66B51] disabled:opacity-40"
              >
                <Plus size={14} /> {t.addMember}
              </button>
              <button
                type="submit"
                disabled={loading}
                className="rounded-xl bg-[#202B45] px-5 py-2.5 text-xs font-semibold text-white hover:bg-[#C66B51] transition disabled:opacity-40"
              >
                {loading ? '...' : t.analyzeFamily}
              </button>
            </div>
          </form>

          {familyResult && (
            <div className="mt-6 space-y-4">
              <div className="grid gap-3 sm:grid-cols-2">
                {familyResult.member_results?.map((mr) => (
                  <div key={mr.label} className="rounded-2xl border border-[#202B45]/10 bg-[#F4EBDD]/50 p-4">
                    <p className="text-sm font-semibold">
                      {mr.label} <span className="text-xs font-normal text-[#202B45]/55">({mr.matched_count})</span>
                    </p>
                    <ul className="mt-2 space-y-1.5 text-xs text-[#202B45]/75">
                      {mr.schemes?.map((s) => (
                        <li key={s.scheme_id}>• {s.scheme_name}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>

              {familyResult.known_recorded_annual_benefits?.length > 0 && (
                <div className="rounded-2xl border border-[#789276]/30 bg-[#789276]/[0.07] p-4">
                  <p className="text-xs font-semibold text-[#789276]">{t.recordedSum}</p>
                  <ul className="mt-2 space-y-1 text-xs text-[#202B45]/75">
                    {familyResult.known_recorded_annual_benefits.map((b) => (
                      <li key={b.scheme_name}>
                        • {b.scheme_name}: ₹{b.annual_recorded.toLocaleString('en-IN')}/year
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {familyResult.tracked_relationships?.length > 0 && (
                <div className="rounded-2xl border border-[#202B45]/10 bg-white p-4">
                  <p className="text-xs font-semibold uppercase tracking-wider text-[#202B45]/60">
                    {t.relationships}
                  </p>
                  <ul className="mt-2 space-y-1 text-xs text-[#202B45]/75">
                    {familyResult.tracked_relationships.map((r, i) => (
                      <li key={i}>
                        • {r.source_scheme} ↔ {r.target_scheme} ({r.relationship_type} • {r.verification_status})
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <p className="text-[11px] text-[#202B45]/50">{familyResult.verification_notice}</p>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: Disaster & Emergency Benefit Discovery */}
      {activeTab === 'emergency' && (
        <div className="mt-6">
          <p className="text-sm text-[#202B45]/60">{t.emgIntro}</p>
          <form onSubmit={runEmergency} className="mt-5 grid gap-3 sm:grid-cols-3">
            <select
              value={emergencyType}
              onChange={(e) => setEmergencyType(e.target.value)}
              className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none focus:border-[#C66B51]"
            >
              {t.emgTypes.map((et) => (
                <option key={et.value} value={et.value}>
                  {et.label}
                </option>
              ))}
            </select>
            <input
              type="text"
              value={emergencyState}
              onChange={(e) => setEmergencyState(e.target.value)}
              placeholder={t.state}
              className="rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-3 py-2.5 text-xs outline-none"
            />
            <button
              type="submit"
              disabled={loading}
              className="rounded-xl bg-[#C66B51] px-5 py-2.5 text-xs font-semibold text-white hover:bg-[#202B45] transition disabled:opacity-40"
            >
              {loading ? '...' : t.emgFind}
            </button>
          </form>

          {emergencyResult && (
            <div className="mt-6 space-y-4">
              <div className="rounded-2xl border border-[#C66B51]/30 bg-[#C66B51]/[0.06] p-4">
                <p className="text-sm font-semibold">{emergencyResult.title}</p>
                <p className="mt-2 text-xs font-semibold text-[#C66B51]">{t.emgSteps}:</p>
                <ul className="mt-1 list-disc pl-5 text-xs text-[#202B45]/75 space-y-1">
                  {emergencyResult.immediate_steps?.map((st) => (
                    <li key={st}>{st}</li>
                  ))}
                </ul>
                <p className="mt-3 text-[11px] text-[#202B45]/60">
                  <strong>{t.emgGap}:</strong> {emergencyResult.gap_notice}
                </p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                {emergencyResult.schemes?.map((s) => (
                  <div key={s.scheme_id} className="rounded-2xl border border-[#202B45]/10 bg-[#F4EBDD]/50 p-4">
                    <p className="text-sm font-semibold">{s.scheme_name}</p>
                    <p className="mt-1 text-[11px] text-[#202B45]/55">
                      {s.state} • {s.scheme_category} • {s.scheme_status.replace(/_/g, ' ')}
                    </p>
                    <p className="mt-1.5 text-xs text-[#202B45]/70">{s.description}</p>
                    <SchemeLinks scheme={s} txt={t} />
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
