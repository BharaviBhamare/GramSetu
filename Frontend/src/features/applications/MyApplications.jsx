
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FileText,
  Clock,
  CheckCircle,
  ArrowRight,
  ClipboardList,
  Plus,
  Trash2,
  X,
  Bookmark,
  Eye,
  EyeOff,
  ClipboardCheck,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import { getApplications as getApplicationsApi } from '../../services/api';

const APPLICATIONS_KEY = 'gramsetu_applications';
const SAVED_KEY = 'gramsetu_saved_benefits';

const statuses = ['Draft', 'Submitted', 'Under Review', 'Completed'];

const translations = {
  en: {
    back: '← Back to Dashboard',
    eyebrow: 'Your progress',
    title: 'My Applications',
    description: 'Organise your saved schemes and keep track of your application progress.',
    addApplication: 'Add Application',
    summary: ['Draft', 'Submitted', 'Under Review', 'Completed'],
    addTitle: 'Add an Application',
    chooseDescription: 'Choose a scheme from your saved benefits.',
    noSaved: 'No saved schemes available',
    saveFirst: 'Save a scheme first before adding it to your application tracker.',
    discover: 'Discover Benefits',
    selectScheme: 'Select Saved Scheme',
    chooseScheme: 'Choose a scheme',
    addTracker: 'Add to Tracker',
    cancel: 'Cancel',
    trackedTitle: 'Your Tracked Applications',
    trackedDescription: 'Update your status and keep your application details organised.',
    noApplications: 'No applications yet',
    startTracking: 'Add a saved scheme to begin tracking your application.',
    explore: 'Explore Benefits',
    added: 'Added:',
    details: 'Details',
    hideDetails: 'Hide Details',
    applicationDetails: 'Application Details',
    optionalDetails: 'These details are optional and are maintained by you.',
    reference: 'Application Reference Number',
    referencePlaceholder: 'Enter reference number',
    submissionDate: 'Submission Date',
    notes: 'Personal Notes',
    notesPlaceholder: 'Add reminders or notes about this application...',
    important: 'Important:',
    localStorage: 'These records are stored locally in your browser. Application statuses, reference numbers and notes are maintained by you and are not verified government updates. GramSetu does not submit applications to government portals.',
    duplicate: 'This scheme is already in your application tracker.',
    deleteConfirm: 'Delete this tracked application?',
    closeForm: 'Close form',
    deleteApplication: 'Delete application',
    notAdded: 'Not added',
  },

  mr: {
    back: '← डॅशबोर्डवर परत जा',
    eyebrow: 'तुमची प्रगती',
    title: 'माझे अर्ज',
    description: 'तुमच्या जतन केलेल्या योजना व्यवस्थित ठेवा आणि अर्जाच्या प्रगतीचा मागोवा घ्या.',
    addApplication: 'अर्ज जोडा',
    summary: ['मसुदा', 'सादर केलेले', 'पुनरावलोकन सुरू', 'पूर्ण'],
    addTitle: 'नवीन अर्ज जोडा',
    chooseDescription: 'तुमच्या जतन केलेल्या योजनांमधून योजना निवडा.',
    noSaved: 'कोणतीही जतन केलेली योजना उपलब्ध नाही',
    saveFirst: 'अर्ज ट्रॅकरमध्ये जोडण्यापूर्वी प्रथम एखादी योजना जतन करा.',
    discover: 'योजना शोधा',
    selectScheme: 'जतन केलेली योजना निवडा',
    chooseScheme: 'योजना निवडा',
    addTracker: 'ट्रॅकरमध्ये जोडा',
    cancel: 'रद्द करा',
    trackedTitle: 'तुमचे अर्ज',
    trackedDescription: 'अर्जाची स्थिती अद्ययावत करा आणि तपशील व्यवस्थित ठेवा.',
    noApplications: 'अद्याप कोणतेही अर्ज नाहीत',
    startTracking: 'अर्जाचा मागोवा घेण्यासाठी जतन केलेली योजना जोडा.',
    explore: 'योजना पहा',
    added: 'जोडले:',
    details: 'तपशील',
    hideDetails: 'तपशील लपवा',
    applicationDetails: 'अर्जाचे तपशील',
    optionalDetails: 'हे तपशील ऐच्छिक असून त्यांचे व्यवस्थापन तुम्ही स्वतः करता.',
    reference: 'अर्ज संदर्भ क्रमांक',
    referencePlaceholder: 'संदर्भ क्रमांक लिहा',
    submissionDate: 'अर्ज सादर केल्याची तारीख',
    notes: 'वैयक्तिक नोंदी',
    notesPlaceholder: 'या अर्जाबद्दल आठवणी किंवा नोंदी लिहा...',
    important: 'महत्त्वाचे:',
    localStorage: 'ही माहिती तुमच्या ब्राउझरमध्ये स्थानिकरीत्या साठवली जाते. अर्जाची स्थिती, संदर्भ क्रमांक आणि नोंदी तुम्ही स्वतः अद्ययावत करता. त्या सरकारी माहितीद्वारे पडताळलेल्या नाहीत. GramSetu सरकारी पोर्टलवर अर्ज सादर करत नाही.',
    duplicate: 'ही योजना तुमच्या अर्ज ट्रॅकरमध्ये आधीच जोडलेली आहे.',
    deleteConfirm: 'हा अर्ज ट्रॅकरमधून हटवायचा आहे का?',
    closeForm: 'फॉर्म बंद करा',
    deleteApplication: 'अर्ज हटवा',
    notAdded: 'जोडलेले नाही',
  },

  hi: {
    back: '← डैशबोर्ड पर वापस जाएँ',
    eyebrow: 'आपकी प्रगति',
    title: 'मेरे आवेदन',
    description: 'अपनी सेव की गई योजनाओं को व्यवस्थित रखें और आवेदन की प्रगति पर नज़र रखें।',
    addApplication: 'आवेदन जोड़ें',
    summary: ['ड्राफ्ट', 'जमा किए गए', 'समीक्षाधीन', 'पूर्ण'],
    addTitle: 'नया आवेदन जोड़ें',
    chooseDescription: 'अपनी सेव की गई योजनाओं में से एक योजना चुनें।',
    noSaved: 'कोई सेव की गई योजना उपलब्ध नहीं है',
    saveFirst: 'आवेदन ट्रैकर में जोड़ने से पहले किसी योजना को सेव करें।',
    discover: 'योजनाएँ खोजें',
    selectScheme: 'सेव की गई योजना चुनें',
    chooseScheme: 'एक योजना चुनें',
    addTracker: 'ट्रैकर में जोड़ें',
    cancel: 'रद्द करें',
    trackedTitle: 'आपके ट्रैक किए गए आवेदन',
    trackedDescription: 'आवेदन की स्थिति अपडेट करें और उसका विवरण व्यवस्थित रखें।',
    noApplications: 'अभी तक कोई आवेदन नहीं है',
    startTracking: 'आवेदन ट्रैक करना शुरू करने के लिए सेव की गई योजना जोड़ें।',
    explore: 'योजनाएँ देखें',
    added: 'जोड़ा गया:',
    details: 'विवरण',
    hideDetails: 'विवरण छिपाएँ',
    applicationDetails: 'आवेदन का विवरण',
    optionalDetails: 'ये विवरण वैकल्पिक हैं और इनका प्रबंधन आप स्वयं करते हैं।',
    reference: 'आवेदन संदर्भ संख्या',
    referencePlaceholder: 'संदर्भ संख्या दर्ज करें',
    submissionDate: 'जमा करने की तारीख',
    notes: 'व्यक्तिगत नोट्स',
    notesPlaceholder: 'इस आवेदन से संबंधित रिमाइंडर या नोट्स लिखें...',
    important: 'महत्वपूर्ण:',
    localStorage: 'ये रिकॉर्ड आपके ब्राउज़र में स्थानीय रूप से संग्रहीत होते हैं। आवेदन की स्थिति, संदर्भ संख्या और नोट्स आप स्वयं अपडेट करते हैं और ये सरकारी अपडेट द्वारा सत्यापित नहीं हैं। GramSetu सरकारी पोर्टल पर आवेदन जमा नहीं करता है।',
    duplicate: 'यह योजना आपके आवेदन ट्रैकर में पहले से मौजूद है।',
    deleteConfirm: 'क्या आप इस ट्रैक किए गए आवेदन को हटाना चाहते हैं?',
    closeForm: 'फ़ॉर्म बंद करें',
    deleteApplication: 'आवेदन हटाएँ',
    notAdded: 'जोड़ा नहीं गया',
  },
};

function readStorage(key) {
  try {
    const data = JSON.parse(localStorage.getItem(key) || '[]');
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

function today() {
  return new Date().toISOString().slice(0, 10);
}

function formatDate(date, language) {
  if (!date) return translations[language].notAdded;

  const parsed = new Date(date);

  return Number.isNaN(parsed.getTime())
    ? translations[language].notAdded
    : parsed.toLocaleDateString(
        language === 'mr' ? 'mr-IN' : language === 'hi' ? 'hi-IN' : 'en-IN'
      );
}

export default function MyApplications() {
  const { language } = useLanguage();
  const t = translations[language] || translations.en;

  const [applications, setApplications] = useState(
    () => readStorage(APPLICATIONS_KEY)
  );

  const [savedBenefits, setSavedBenefits] = useState(
    () => readStorage(SAVED_KEY)
  );

  const [showForm, setShowForm] = useState(false);
  const [selectedBenefit, setSelectedBenefit] = useState('');
  const [expandedIds, setExpandedIds] = useState([]);

  useEffect(() => {
    const refreshData = () => {
      setApplications(readStorage(APPLICATIONS_KEY));
      setSavedBenefits(readStorage(SAVED_KEY));
    };

    const token = sessionStorage.getItem('gramsetu_token');
    if (token) {
      getApplicationsApi()
        .then((res) => {
          const mapped = (res.applications || []).map((a) => ({
            id: a.id,
            schemeId: a.scheme_id,
            name: a.scheme_name || a.application_reference,
            status: a.application_status,
            reference: a.application_reference,
            updatedAt: a.updated_at,
            fromServer: true,
          }));
          if (mapped.length > 0) {
            setApplications((prev) => {
              const seen = new Set(mapped.map((m) => String(m.schemeId)));
              return [...mapped, ...prev.filter((p) => !seen.has(String(p.schemeId)))];
            });
          }
        })
        .catch(() => {
          // Keep local records if backend is unreachable
        });
    }

    window.addEventListener('applicationsUpdated', refreshData);
    window.addEventListener('savedBenefitsUpdated', refreshData);
    window.addEventListener('storage', refreshData);

    return () => {
      window.removeEventListener('applicationsUpdated', refreshData);
      window.removeEventListener('savedBenefitsUpdated', refreshData);
      window.removeEventListener('storage', refreshData);
    };
  }, []);

  const saveApplications = (updated) => {
    localStorage.setItem(APPLICATIONS_KEY, JSON.stringify(updated));
    setApplications(updated);
    window.dispatchEvent(new Event('applicationsUpdated'));
  };

  const addApplication = (event) => {
    event.preventDefault();

    const benefit = savedBenefits.find(
      (item) => String(item.id) === selectedBenefit
    );

    if (!benefit) return;

    const alreadyExists = applications.some(
      (app) => String(app.schemeId) === String(benefit.id)
    );

    if (alreadyExists) {
      alert(t.duplicate);
      return;
    }

    const newApplication = {
      id: `${Date.now()}`,
      schemeId: benefit.id,
      schemeName: benefit.name,
      category: benefit.category || benefit.type || 'Government Scheme',
      status: 'Draft',
      createdAt: new Date().toISOString(),
      referenceNumber: '',
      submittedAt: '',
      notes: '',
    };

    saveApplications([...applications, newApplication]);
    setSelectedBenefit('');
    setShowForm(false);
  };

  const updateStatus = (id, status) => {
    const updated = applications.map((app) => {
      if (app.id !== id) return app;

      return {
        ...app,
        status,
        submittedAt:
          status === 'Submitted' && !app.submittedAt
            ? today()
            : app.submittedAt || '',
      };
    });

    saveApplications(updated);
  };

  const updateApplicationField = (id, field, value) => {
    const updated = applications.map((app) =>
      app.id === id ? { ...app, [field]: value } : app
    );

    saveApplications(updated);
  };

  const toggleDetails = (id) => {
    setExpandedIds((current) =>
      current.includes(id)
        ? current.filter((item) => item !== id)
        : [...current, id]
    );
  };

  const deleteApplication = (id) => {
    if (!window.confirm(t.deleteConfirm)) return;

    const updated = applications.filter((app) => app.id !== id);
    saveApplications(updated);
  };

  const draftCount = applications.filter(
    (app) => app.status === 'Draft'
  ).length;

  const submittedCount = applications.filter(
    (app) => app.status === 'Submitted'
  ).length;

  const reviewCount = applications.filter(
    (app) => app.status === 'Under Review'
  ).length;

  const completedCount = applications.filter(
    (app) => app.status === 'Completed'
  ).length;

  const summary = [
    { title: t.summary[0], count: draftCount, icon: FileText },
    { title: t.summary[1], count: submittedCount, icon: Clock },
    { title: t.summary[2], count: reviewCount, icon: ClipboardCheck },
    { title: t.summary[3], count: completedCount, icon: CheckCircle },
  ];

  const statusLabels = {
    Draft: t.summary[0],
    Submitted: t.summary[1],
    'Under Review': t.summary[2],
    Completed: t.summary[3],
  };

  const statusStyles = {
    Draft: 'bg-[#F4EBDD] text-[#202B45]',
    Submitted: 'bg-blue-50 text-blue-700',
    'Under Review': 'bg-orange-50 text-orange-700',
    Completed: 'bg-green-50 text-green-700',
  };

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45] px-6 py-12">
      <div className="max-w-6xl mx-auto">

        <Link
          to="/dashboard"
          className="text-sm text-[#C66B51] font-medium"
        >
          {t.back}
        </Link>

        <section className="mt-8 flex flex-col md:flex-row md:items-end justify-between gap-5">
          <div>
            <p className="text-sm uppercase tracking-widest text-[#C66B51] font-semibold">
              {t.eyebrow}
            </p>

            <h1 className="text-4xl md:text-5xl font-semibold mt-3">
              {t.title}
            </h1>

            <p className="mt-3 text-[#202B45]/65 max-w-xl">
              {t.description}
            </p>
          </div>

          <button
            onClick={() => setShowForm(true)}
            className="inline-flex items-center justify-center gap-2 bg-[#202B45] text-white px-6 py-3 rounded-xl hover:bg-[#C66B51] transition"
          >
            <Plus size={18} />
            {t.addApplication}
          </button>
        </section>

        <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5 mt-10">
          {summary.map((item, index) => {
            const Icon = item.icon;

            return (
              <div
                key={index}
                className="bg-white rounded-3xl p-6 border border-[#202B45]/10"
              >
                <div className="w-12 h-12 rounded-2xl bg-[#F4EBDD] flex items-center justify-center">
                  <Icon size={23} className="text-[#C66B51]" />
                </div>

                <h2 className="text-base font-semibold mt-5">
                  {item.title}
                </h2>

                <p className="text-3xl font-semibold mt-3">
                  {item.count}
                </p>
              </div>
            );
          })}
        </section>

        {showForm && (
          <section className="mt-8 bg-white rounded-3xl p-7 border border-[#202B45]/10">
            <div className="flex items-center justify-between gap-3">
              <div>
                <h2 className="text-2xl font-semibold">
                  {t.addTitle}
                </h2>

                <p className="text-sm text-[#202B45]/55 mt-2">
                  {t.chooseDescription}
                </p>
              </div>

              <button
                onClick={() => setShowForm(false)}
                className="p-2 rounded-xl hover:bg-[#F4EBDD]"
                aria-label={t.closeForm}
              >
                <X size={21} />
              </button>
            </div>

            {savedBenefits.length === 0 ? (
              <div className="mt-6 bg-[#F4EBDD] rounded-2xl p-6">
                <Bookmark size={25} className="text-[#C66B51]" />

                <h3 className="font-semibold mt-4">
                  {t.noSaved}
                </h3>

                <p className="text-sm text-[#202B45]/60 mt-2">
                  {t.saveFirst}
                </p>

                <Link
                  to="/schemes"
                  className="inline-flex items-center gap-2 mt-5 text-sm font-semibold text-[#C66B51]"
                >
                  {t.discover} <ArrowRight size={16} />
                </Link>
              </div>
            ) : (
              <form onSubmit={addApplication} className="mt-6">
                <label className="block text-sm font-semibold mb-2">
                  {t.selectScheme}
                </label>

                <select
                  value={selectedBenefit}
                  onChange={(e) => setSelectedBenefit(e.target.value)}
                  required
                  className="w-full border border-[#202B45]/15 rounded-xl px-4 py-3 bg-[#F4EBDD] outline-none focus:border-[#C66B51]"
                >
                  <option value="">{t.chooseScheme}</option>

                  {savedBenefits.map((benefit) => (
                    <option key={benefit.id} value={benefit.id}>
                      {benefit.name}
                    </option>
                  ))}
                </select>

                <div className="flex flex-wrap gap-3 mt-6">
                  <button
                    type="submit"
                    className="bg-[#202B45] text-white px-6 py-3 rounded-xl hover:bg-[#C66B51] transition"
                  >
                    {t.addTracker}
                  </button>

                  <button
                    type="button"
                    onClick={() => setShowForm(false)}
                    className="px-6 py-3 rounded-xl border border-[#202B45]/15 hover:bg-[#F4EBDD]"
                  >
                    {t.cancel}
                  </button>
                </div>
              </form>
            )}
          </section>
        )}

        <section className="mt-12">
          <h2 className="text-2xl font-semibold">
            {t.trackedTitle}
          </h2>

          <p className="text-sm text-[#202B45]/55 mt-2">
            {t.trackedDescription}
          </p>

          {applications.length === 0 ? (
            <div className="mt-6 bg-white rounded-3xl p-9 border border-[#202B45]/10 text-center">
              <ClipboardList
                size={38}
                className="mx-auto text-[#C66B51]"
              />

              <h3 className="text-xl font-semibold mt-5">
                {t.noApplications}
              </h3>

              <p className="text-sm text-[#202B45]/60 mt-2">
                {t.startTracking}
              </p>

              <Link
                to="/schemes"
                className="inline-flex items-center gap-2 mt-6 bg-[#202B45] text-white px-6 py-3 rounded-xl hover:bg-[#C66B51] transition"
              >
                {t.explore} <ArrowRight size={17} />
              </Link>
            </div>
          ) : (
            <div className="mt-6 space-y-4">
              {applications.map((app) => {
                const isExpanded = expandedIds.includes(app.id);
                const currentStatus = statuses.includes(app.status)
                  ? app.status
                  : 'Draft';

                return (
                  <article
                    key={app.id}
                    className="bg-white rounded-2xl p-6 border border-[#202B45]/10"
                  >
                    <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-5">

                      <div className="flex items-start gap-4">
                        <div className="w-12 h-12 shrink-0 rounded-2xl bg-[#F4EBDD] flex items-center justify-center">
                          <FileText
                            size={22}
                            className="text-[#C66B51]"
                          />
                        </div>

                        <div>
                          <h3 className="text-lg font-semibold">
                            {app.schemeName}
                          </h3>

                          <p className="text-sm text-[#202B45]/55 mt-1">
                            {app.category}
                          </p>

                          <p className="text-xs text-[#202B45]/40 mt-2">
                            {t.added} {formatDate(app.createdAt, language)}
                          </p>

                          <span
                            className={`inline-flex mt-3 px-3 py-1 rounded-full text-xs font-semibold ${statusStyles[currentStatus]}`}
                          >
                            {statusLabels[currentStatus]}
                          </span>
                        </div>
                      </div>

                      <div className="flex flex-wrap items-center gap-3">
                        <select
                          value={currentStatus}
                          onChange={(e) =>
                            updateStatus(app.id, e.target.value)
                          }
                          className="border border-[#202B45]/15 rounded-xl px-4 py-2.5 bg-[#F4EBDD] text-sm outline-none"
                          aria-label={`${t.title}: ${app.schemeName}`}
                        >
                          {statuses.map((status) => (
                            <option key={status} value={status}>
                              {statusLabels[status]}
                            </option>
                          ))}
                        </select>

                        <button
                          onClick={() => toggleDetails(app.id)}
                          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-[#202B45]/15 hover:bg-[#F4EBDD] text-sm transition"
                        >
                          {isExpanded ? <EyeOff size={17} /> : <Eye size={17} />}
                          {isExpanded ? t.hideDetails : t.details}
                        </button>

                        <button
                          onClick={() => deleteApplication(app.id)}
                          className="p-3 rounded-xl text-red-600 hover:bg-red-50 transition"
                          aria-label={`${t.deleteApplication}: ${app.schemeName}`}
                          title={t.deleteApplication}
                        >
                          <Trash2 size={19} />
                        </button>
                      </div>
                    </div>

                    {isExpanded && (
                      <div className="mt-7 pt-6 border-t border-[#202B45]/10">
                        <h4 className="font-semibold text-lg">
                          {t.applicationDetails}
                        </h4>

                        <p className="text-xs text-[#202B45]/50 mt-1 mb-5">
                          {t.optionalDetails}
                        </p>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                          <div>
                            <label className="block text-sm font-medium mb-2">
                              {t.reference}
                            </label>

                            <input
                              type="text"
                              value={app.referenceNumber || ''}
                              onChange={(e) =>
                                updateApplicationField(
                                  app.id,
                                  'referenceNumber',
                                  e.target.value
                                )
                              }
                              placeholder={t.referencePlaceholder}
                              className="w-full border border-[#202B45]/15 rounded-xl px-4 py-3 bg-[#F4EBDD] outline-none focus:border-[#C66B51]"
                            />
                          </div>

                          <div>
                            <label className="block text-sm font-medium mb-2">
                              {t.submissionDate}
                            </label>

                            <input
                              type="date"
                              value={app.submittedAt || ''}
                              onChange={(e) =>
                                updateApplicationField(
                                  app.id,
                                  'submittedAt',
                                  e.target.value
                                )
                              }
                              className="w-full border border-[#202B45]/15 rounded-xl px-4 py-3 bg-[#F4EBDD] outline-none focus:border-[#C66B51]"
                            />
                          </div>

                          <div className="md:col-span-2">
                            <label className="block text-sm font-medium mb-2">
                              {t.notes}
                            </label>

                            <textarea
                              rows={3}
                              value={app.notes || ''}
                              onChange={(e) =>
                                updateApplicationField(
                                  app.id,
                                  'notes',
                                  e.target.value
                                )
                              }
                              placeholder={t.notesPlaceholder}
                              className="w-full border border-[#202B45]/15 rounded-xl px-4 py-3 bg-[#F4EBDD] outline-none focus:border-[#C66B51] resize-y"
                            />
                          </div>
                        </div>
                      </div>
                    )}
                  </article>
                );
              })}
            </div>
          )}
        </section>

        <div className="mt-8 bg-white/60 border border-[#202B45]/10 rounded-2xl p-5">
          <p className="text-xs text-[#202B45]/60 leading-relaxed">
            <strong>{t.important}</strong> {t.localStorage}
          </p>
        </div>

      </div>
    </main>
  );
}
