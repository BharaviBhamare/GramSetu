
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  Search,
  ClipboardCheck,
  FileText,
  Send,
  CheckCircle2,
  ArrowRight,
  Route,
  RotateCcw,
  Circle,
  Check,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import {
  getJourneys,
  updateJourneyTask,
  resetJourneyApi,
} from '../../services/api';

const STORAGE_KEY = 'gramsetu_journey_progress';

const icons = [Search, ClipboardCheck, FileText, Send, CheckCircle2];

const translations = {
  en: {
    home: 'Home',
    eyebrow: 'My Journey',
    heading: 'Your path to accessing benefits.',
    description:
      'Follow your progress from discovering a scheme to understanding the next steps in your application journey.',
    progressTitle: 'Your journey progress',
    completed: 'completed',
    stepsCompleted: 'steps completed',
    reset: 'Reset progress',
    resetConfirm: 'Are you sure you want to reset your journey progress?',
    roadmap: 'Your roadmap',
    roadmapHeading: 'Follow these five steps',
    step: 'STEP',
    completedStatus: 'Completed',
    markIncomplete: 'Mark incomplete',
    markCompleted: 'Mark completed',
    helpHeading: 'Need help with your next step?',
    helpDescription:
      'Describe what you are trying to access. GramSetu can help you understand possible options and where to begin.',
    ask: 'Ask GramSetu',
    helpPrompt:
      'Help me understand the next steps in my government benefits journey and guide me based on my situation.',
    disclaimer:
      'Progress is marked by the user and stored in this browser. It does not represent official government application status or approval.',
    steps: [
      {
        title: 'Discover benefits',
        description: 'Find government schemes that may match your needs.',
        status: 'Explore',
        action: 'Explore schemes',
        prompt: 'Help me discover government schemes that may match my needs.',
      },
      {
        title: 'Understand eligibility',
        description:
          'Review preliminary eligibility conditions and important requirements.',
        status: 'Review',
        action: 'Check eligibility',
        prompt: 'Help me understand the preliminary eligibility conditions.',
      },
      {
        title: 'Prepare documents',
        description:
          'Review the documents that may be needed for your application.',
        status: 'Prepare',
        action: 'Open Document Studio',
        prompt: 'Help me understand which documents I may need for my application.',
      },
      {
        title: 'Find the official application channel',
        description:
          'Get guidance on the appropriate government service or assistance centre.',
        status: 'Take action',
        action: 'Get application guidance',
        prompt: 'Help me find the appropriate official application channel.',
      },
      {
        title: 'Track your application',
        description:
          'Record and review your application progress where tracking is available.',
        status: 'Track',
        action: 'View applications',
        prompt: 'Help me understand how I can track my government application.',
      },
    ],
  },

  mr: {
    home: 'मुख्यपृष्ठ',
    eyebrow: 'माझा प्रवास',
    heading: 'सरकारी लाभ मिळवण्याचा तुमचा प्रवास.',
    description:
      'योजना शोधण्यापासून ते अर्जाच्या पुढील टप्प्यांपर्यंतचा तुमचा प्रगतीचा प्रवास पाहा.',
    progressTitle: 'तुमच्या प्रवासाची प्रगती',
    completed: 'पूर्ण',
    stepsCompleted: 'टप्पे पूर्ण',
    reset: 'प्रगती रीसेट करा',
    resetConfirm: 'तुम्हाला तुमच्या प्रवासाची प्रगती रीसेट करायची आहे का?',
    roadmap: 'तुमचा मार्गदर्शक प्रवास',
    roadmapHeading: 'हे पाच टप्पे पूर्ण करा',
    step: 'टप्पा',
    completedStatus: 'पूर्ण झाले',
    markIncomplete: 'अपूर्ण म्हणून चिन्हांकित करा',
    markCompleted: 'पूर्ण म्हणून चिन्हांकित करा',
    helpHeading: 'पुढील टप्प्यासाठी मदत हवी आहे?',
    helpDescription:
      'तुम्हाला कोणत्या योजनेचा किंवा सुविधेचा लाभ घ्यायचा आहे ते सांगा. GramSetu तुम्हाला उपलब्ध पर्याय आणि सुरुवात कुठून करावी हे समजून घेण्यास मदत करू शकते.',
    ask: 'GramSetu ला विचारा',
    helpPrompt:
      'माझ्या सरकारी योजनांचा लाभ मिळवण्याच्या प्रवासातील पुढील टप्पे समजावून सांगा आणि माझ्या परिस्थितीनुसार मार्गदर्शन करा.',
    disclaimer:
      'प्रगती वापरकर्त्याने स्वतः नोंदवलेली असून ती या ब्राउझरमध्ये साठवली जाते. ती सरकारी अर्जाची अधिकृत स्थिती किंवा मंजुरी दर्शवत नाही.',
    steps: [
      {
        title: 'योजनांचे लाभ शोधा',
        description: 'तुमच्या गरजांशी संबंधित असू शकणाऱ्या सरकारी योजना शोधा.',
        status: 'शोधा',
        action: 'योजना पाहा',
        prompt: 'माझ्या गरजांशी संबंधित सरकारी योजना शोधण्यात मला मदत करा.',
      },
      {
        title: 'पात्रता समजून घ्या',
        description:
          'प्राथमिक पात्रता अटी आणि महत्त्वाच्या आवश्यकतांची माहिती घ्या.',
        status: 'तपासा',
        action: 'पात्रता तपासा',
        prompt: 'मला प्राथमिक पात्रता अटी समजून घेण्यास मदत करा.',
      },
      {
        title: 'कागदपत्रे तयार करा',
        description: 'अर्जासाठी आवश्यक असू शकणाऱ्या कागदपत्रांची माहिती घ्या.',
        status: 'तयारी',
        action: 'कागदपत्र विभाग उघडा',
        prompt: 'माझ्या अर्जासाठी कोणती कागदपत्रे आवश्यक असू शकतात ते समजावून सांगा.',
      },
      {
        title: 'अधिकृत अर्ज प्रक्रिया शोधा',
        description:
          'योग्य सरकारी सेवा किंवा सहाय्य केंद्राबद्दल मार्गदर्शन मिळवा.',
        status: 'पुढील कृती',
        action: 'अर्जाबद्दल मार्गदर्शन मिळवा',
        prompt: 'योग्य अधिकृत अर्ज प्रक्रिया शोधण्यात मला मदत करा.',
      },
      {
        title: 'अर्जाचा मागोवा घ्या',
        description:
          'मागोवा घेण्याची सुविधा उपलब्ध असल्यास अर्जाची प्रगती नोंदवा आणि तपासा.',
        status: 'मागोवा',
        action: 'अर्ज पाहा',
        prompt: 'माझ्या सरकारी अर्जाचा मागोवा कसा घ्यायचा ते समजावून सांगा.',
      },
    ],
  },

  hi: {
    home: 'होम',
    eyebrow: 'मेरी यात्रा',
    heading: 'सरकारी लाभ प्राप्त करने का आपका सफर।',
    description:
      'योजना खोजने से लेकर आवेदन के अगले चरणों को समझने तक अपनी प्रगति देखें।',
    progressTitle: 'आपकी यात्रा की प्रगति',
    completed: 'पूरा',
    stepsCompleted: 'चरण पूरे हुए',
    reset: 'प्रगति रीसेट करें',
    resetConfirm: 'क्या आप अपनी यात्रा की प्रगति रीसेट करना चाहते हैं?',
    roadmap: 'आपका रोडमैप',
    roadmapHeading: 'इन पाँच चरणों का पालन करें',
    step: 'चरण',
    completedStatus: 'पूरा हुआ',
    markIncomplete: 'अधूरा चिह्नित करें',
    markCompleted: 'पूरा चिह्नित करें',
    helpHeading: 'अगले चरण में सहायता चाहिए?',
    helpDescription:
      'बताएँ कि आप किस सुविधा या योजना का लाभ लेना चाहते हैं। GramSetu आपको संभावित विकल्पों और शुरुआत करने के तरीके को समझने में मदद कर सकता है।',
    ask: 'GramSetu से पूछें',
    helpPrompt:
      'सरकारी योजनाओं का लाभ प्राप्त करने की मेरी यात्रा के अगले चरण समझाएँ और मेरी परिस्थिति के अनुसार मार्गदर्शन करें।',
    disclaimer:
      'प्रगति उपयोगकर्ता द्वारा दर्ज की जाती है और इस ब्राउज़र में सहेजी जाती है। यह सरकारी आवेदन की आधिकारिक स्थिति या स्वीकृति नहीं दर्शाती है।',
    steps: [
      {
        title: 'योजनाओं के लाभ खोजें',
        description: 'अपनी ज़रूरतों से मेल खाने वाली सरकारी योजनाएँ खोजें।',
        status: 'खोजें',
        action: 'योजनाएँ देखें',
        prompt: 'मेरी ज़रूरतों से मेल खाने वाली सरकारी योजनाएँ खोजने में मदद करें।',
      },
      {
        title: 'पात्रता समझें',
        description:
          'प्रारंभिक पात्रता शर्तों और महत्वपूर्ण आवश्यकताओं की जानकारी लें।',
        status: 'जाँचें',
        action: 'पात्रता जाँचें',
        prompt: 'मुझे प्रारंभिक पात्रता शर्तें समझने में मदद करें।',
      },
      {
        title: 'दस्तावेज़ तैयार करें',
        description:
          'अपने आवेदन के लिए आवश्यक हो सकने वाले दस्तावेज़ों की जानकारी लें।',
        status: 'तैयारी',
        action: 'दस्तावेज़ स्टूडियो खोलें',
        prompt: 'मेरे आवेदन के लिए कौन-से दस्तावेज़ आवश्यक हो सकते हैं, यह समझाएँ।',
      },
      {
        title: 'आधिकारिक आवेदन माध्यम खोजें',
        description:
          'उपयुक्त सरकारी सेवा या सहायता केंद्र के बारे में मार्गदर्शन प्राप्त करें।',
        status: 'कार्रवाई करें',
        action: 'आवेदन संबंधी मार्गदर्शन लें',
        prompt: 'उपयुक्त आधिकारिक आवेदन माध्यम खोजने में मेरी मदद करें।',
      },
      {
        title: 'अपने आवेदन की स्थिति देखें',
        description:
          'जहाँ स्थिति देखने की सुविधा उपलब्ध हो, वहाँ अपने आवेदन की प्रगति दर्ज करें और देखें।',
        status: 'ट्रैक करें',
        action: 'आवेदन देखें',
        prompt: 'मुझे अपने सरकारी आवेदन की स्थिति ट्रैक करने का तरीका समझाएँ।',
      },
    ],
  },
};

function readProgress() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');

    if (!Array.isArray(saved)) return [];

    return [...new Set(saved.filter((number) =>
      ['01', '02', '03', '04', '05'].includes(number)
    ))];
  } catch {
    return [];
  }
}

const stepPaths = [
  '/schemes',
  '/eligibility',
  '/documents',
  '/assistant',
  '/my-applications',
];

export default function MyJourney() {
  const { language } = useLanguage();
  const content = translations[language] || translations.en;

  const [completedSteps, setCompletedSteps] = useState(readProgress);
  const [serverJourneys, setServerJourneys] = useState([]);
  const [journeyError, setJourneyError] = useState('');
  const isGuest = !sessionStorage.getItem('gramsetu_token');

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(completedSteps));
  }, [completedSteps]);

  // Fetch authenticated user's persisted benefit journeys from PostgreSQL
  useEffect(() => {
    const token = sessionStorage.getItem('gramsetu_token');
    if (!token) return;
    let active = true;

    getJourneys()
      .then((res) => {
        if (!active) return;
        setServerJourneys(res.journeys || []);
      })
      .catch(() => {
        if (active) setJourneyError('');
      });

    return () => {
      active = false;
    };
  }, []);

  async function toggleServerTask(journeyId, task) {
    const nextStatus = task.task_status === 'completed' ? 'pending' : 'completed';
    try {
      const updated = await updateJourneyTask(journeyId, task.task_id, nextStatus);
      setServerJourneys((prev) =>
        prev.map((j) => (j.journey_id === journeyId ? updated : j))
      );
    } catch {
      setJourneyError('Could not update journey task right now.');
    }
  }

  async function resetServerJourney(journeyId) {
    if (!window.confirm(content.resetConfirm)) return;
    try {
      const updated = await resetJourneyApi(journeyId);
      setServerJourneys((prev) =>
        prev.map((j) => (j.journey_id === journeyId ? updated : j))
      );
    } catch {
      setJourneyError('Could not reset journey right now.');
    }
  }

  const completedCount = completedSteps.length;
  const progress = Math.round((completedCount / 5) * 100);

  function toggleStep(number) {
    setCompletedSteps((previous) =>
      previous.includes(number)
        ? previous.filter((item) => item !== number)
        : [...previous, number]
    );
  }

  function resetJourney() {
    if (window.confirm(content.resetConfirm)) {
      setCompletedSteps([]);
    }
  }

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <header className="border-b border-[#202B45]/10 px-6 py-5">
        <div className="mx-auto max-w-6xl">
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-sm text-[#202B45]/65 hover:text-[#C66B51]"
          >
            <ArrowLeft size={18} />
            {content.home}
          </Link>
        </div>
      </header>

      <section className="mx-auto max-w-5xl px-6 py-14">
        <div className="flex items-center gap-3 text-[#C66B51]">
          <Route size={21} />
          <span className="text-sm font-semibold uppercase tracking-widest">
            {content.eyebrow}
          </span>
        </div>

        <h1 className="mt-5 text-4xl font-semibold md:text-5xl">
          {content.heading}
        </h1>

        <p className="mt-5 max-w-2xl leading-relaxed text-[#202B45]/60">
          {content.description}
        </p>

        {isGuest && (
          <div className="mt-8 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#7892B5]/25 bg-white/80 px-5 py-4">
            <p className="text-sm text-[#202B45]/75">
              Viewing Guest Mode roadmap. Sign in to create and save your personal benefit journey.
            </p>
            <Link
              to="/login"
              state={{ from: '/my-journey' }}
              className="inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-4 py-2 text-xs font-semibold text-white hover:bg-[#C66B51] transition"
            >
              Sign In
              <ArrowRight size={14} />
            </Link>
          </div>
        )}

        <section className="mt-10 rounded-3xl border border-[#202B45]/10 bg-white/85 p-7 md:p-9">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-sm text-[#202B45]/55">
                {content.progressTitle}
              </p>

              <h2 className="mt-2 text-3xl font-semibold">
                {progress}%
                <span className="ml-2 text-sm font-normal text-[#202B45]/50">
                  {content.completed}
                </span>
              </h2>
            </div>

            <div className="rounded-2xl bg-[#F4EBDD] p-4 text-[#C66B51]">
              <Route size={27} />
            </div>
          </div>

          <div
            className="mt-6 h-3 overflow-hidden rounded-full bg-[#202B45]/10"
            role="progressbar"
            aria-valuenow={progress}
            aria-valuemin={0}
            aria-valuemax={100}
            aria-label={content.progressTitle}
          >
            <div
              className="h-full rounded-full bg-[#C66B51] transition-all duration-500"
              style={{ width: `${progress}%` }}
            />
          </div>

          <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
            <p className="text-sm text-[#202B45]/55">
              {completedCount} / 5 {content.stepsCompleted}
            </p>

            <button
              onClick={resetJourney}
              disabled={completedCount === 0}
              className="inline-flex items-center gap-2 text-sm font-semibold text-[#C66B51] transition hover:text-[#202B45] disabled:cursor-not-allowed disabled:opacity-40"
            >
              <RotateCcw size={15} />
              {content.reset}
            </button>
          </div>
        </section>

        <section className="mt-12">
          <div className="mb-6">
            <p className="text-sm font-semibold uppercase tracking-widest text-[#C66B51]">
              {content.roadmap}
            </p>

            <h2 className="mt-2 text-2xl font-semibold">
              {content.roadmapHeading}
            </h2>
          </div>

          <div className="space-y-5">
            {content.steps.map((step, index) => {
              const Icon = icons[index];
              const number = `0${index + 1}`;
              const completed = completedSteps.includes(number);

              return (
                <article
                  key={number}
                  className={`rounded-3xl border p-6 transition duration-300 md:p-8 ${
                    completed
                      ? 'border-[#789276]/40 bg-[#789276]/[0.07]'
                      : 'border-[#202B45]/10 bg-white/85'
                  }`}
                >
                  <div className="flex flex-col gap-5 sm:flex-row">
                    <div
                      className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl ${
                        completed
                          ? 'bg-[#789276]/15 text-[#789276]'
                          : 'bg-[#7892B5]/15 text-[#7892B5]'
                      }`}
                    >
                      {completed ? <Check size={25} /> : <Icon size={25} />}
                    </div>

                    <div className="min-w-0 flex-1">
                      <div className="flex flex-wrap items-center gap-3">
                        <span className="text-xs font-semibold text-[#C66B51]">
                          {content.step} {number}
                        </span>

                        <span className="rounded-full bg-[#F4EBDD] px-3 py-1.5 text-xs text-[#202B45]/65">
                          {completed ? content.completedStatus : step.status}
                        </span>
                      </div>

                      <h3 className="mt-3 text-xl font-semibold">
                        {step.title}
                      </h3>

                      <p className="mt-2 text-sm leading-relaxed text-[#202B45]/60">
                        {step.description}
                      </p>

                      <div className="mt-5 flex flex-wrap gap-3">
                        <Link
                          to={stepPaths[index]}
                          state={
                            index === 3
                              ? { initialMessage: step.prompt }
                              : undefined
                          }
                          className="inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-4 py-3 text-sm font-semibold text-white transition hover:bg-[#344563]"
                        >
                          {step.action}
                          <ArrowRight size={16} />
                        </Link>

                        <button
                          onClick={() => toggleStep(number)}
                          aria-pressed={completed}
                          className={`inline-flex items-center gap-2 rounded-xl border px-4 py-3 text-sm font-semibold transition ${
                            completed
                              ? 'border-[#789276]/40 text-[#789276] hover:bg-[#789276]/10'
                              : 'border-[#202B45]/15 text-[#202B45] hover:border-[#C66B51]'
                          }`}
                        >
                          {completed ? (
                            <>
                              <Circle size={16} />
                              {content.markIncomplete}
                            </>
                          ) : (
                            <>
                              <CheckCircle2 size={16} />
                              {content.markCompleted}
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        </section>

        {journeyError && (
          <div className="mt-6 rounded-2xl border border-[#C66B51]/30 bg-[#C66B51]/10 px-5 py-3 text-sm text-[#202B45]">
            {journeyError}
          </div>
        )}

        {serverJourneys.length > 0 && (
          <section className="mt-12 space-y-5">
            {serverJourneys.map((journey) => (
              <article
                key={journey.journey_id}
                className="rounded-3xl border border-[#202B45]/10 bg-white/85 p-6 md:p-8"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-widest text-[#C66B51]">
                      {content.eyebrow}
                    </p>
                    <h3 className="mt-1 text-xl font-semibold">
                      {journey.journey_title}
                    </h3>
                  </div>

                  <div className="flex items-center gap-3">
                    <span className="rounded-full bg-[#F4EBDD] px-3 py-1.5 text-xs font-semibold text-[#202B45]">
                      {journey.progress?.percentage ?? 0}%
                    </span>
                    <button
                      type="button"
                      onClick={() => resetServerJourney(journey.journey_id)}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-[#C66B51] hover:text-[#202B45]"
                    >
                      <RotateCcw size={14} />
                      {content.reset}
                    </button>
                  </div>
                </div>

                <div className="mt-4 h-2.5 overflow-hidden rounded-full bg-[#202B45]/10">
                  <div
                    className="h-full rounded-full bg-[#789276] transition-all duration-300"
                    style={{ width: `${journey.progress?.percentage ?? 0}%` }}
                  />
                </div>

                <div className="mt-5 space-y-2.5">
                  {(journey.tasks || []).map((task) => {
                    const done = task.task_status === 'completed';
                    return (
                      <button
                        key={task.task_id}
                        type="button"
                        onClick={() => toggleServerTask(journey.journey_id, task)}
                        className={`flex w-full items-center gap-3 rounded-2xl border p-3.5 text-left transition ${
                          done
                            ? 'border-[#789276]/40 bg-[#789276]/[0.07]'
                            : 'border-[#202B45]/10 bg-white hover:border-[#C66B51]/40'
                        }`}
                      >
                        {done ? (
                          <CheckCircle2 size={18} className="shrink-0 text-[#789276]" />
                        ) : (
                          <Circle size={18} className="shrink-0 text-[#202B45]/30" />
                        )}
                        <span className="text-sm font-medium">{task.task_title}</span>
                      </button>
                    );
                  })}
                </div>
              </article>
            ))}
          </section>
        )}

        <section className="mt-12 rounded-3xl bg-[#202B45] p-8 text-white md:p-10">
          <h2 className="text-2xl font-semibold">
            {content.helpHeading}
          </h2>

          <p className="mt-3 max-w-xl leading-relaxed text-white/65">
            {content.helpDescription}
          </p>

          <Link
            to="/assistant"
            state={{ initialMessage: content.helpPrompt }}
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-[#C66B51] px-6 py-3 font-semibold transition hover:bg-[#D47B60]"
          >
            {content.ask}
            <ArrowRight size={17} />
          </Link>
        </section>

        <p className="mt-7 text-center text-xs leading-relaxed text-[#202B45]/45">
          {content.disclaimer}
        </p>
      </section>
    </main>
  );
}
