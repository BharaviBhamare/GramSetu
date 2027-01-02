import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import {
  ArrowRight,
  Bot,
  Globe,
  Mic,
  MicOff,
  Send,
  Sparkles,
  User,
  Volume2,
  Loader2,
  ShieldAlert,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import {
  sendAssistantMessage,
  getAssistantConversations,
  getConversationMessages,
  synthesizeSpeech,
  checkSchemeScam,
} from '../../services/api';

const translations = {
  en: {
    eyebrow: 'Your personal government support assistant',
    heading: 'Ask GramSetu.',
    description: 'Explain what you need in your own words. Discover relevant government support and understand the steps ahead.',
    chooseLanguage: 'Choose your language',
    assistant: 'GramSetu Assistant',
    assistantSubtitle: 'Government information and guidance',
    statusConnected: 'Live AI',
    welcome: 'How can we help you today?',
    welcomeDescription: 'Start with a question or choose one of the suggestions below.',
    suggestions: [
      'What government schemes are available for farmers?',
      'I need financial support for my education.',
      'How can I find housing assistance?',
      'Which documents are needed for government schemes?',
    ],
    you: 'You',
    responseTitle: 'GramSetu Assistant',
    thinking: 'Searching verified sources...',
    errorFallback: 'Could not reach the GramSetu assistant service. Please make sure the backend is running and try again.',
    placeholder: 'Describe what support you need...',
    send: 'Send message',
    voiceStart: 'Start voice input',
    voiceStop: 'Stop voice input',
    voiceUnsupported: 'Voice input is not supported in this browser. Please use Google Chrome or Microsoft Edge, or type your question.',
    voiceInsecure: 'Microphone access requires HTTPS or localhost. Please open GramSetu on http://localhost:5173 or HTTPS.',
    voiceDenied: 'Microphone permission was denied. Please allow microphone access in your browser address bar and try again.',
    voiceNoMic: 'No microphone was detected or it is busy in another app. Please check your microphone and try again.',
    voiceNoSpeech: 'No speech was detected. Please speak clearly into the microphone and try again.',
    voiceNetwork: 'Speech recognition network error. Please check your internet connection (Chrome speech recognition needs internet) and try again.',
    voiceLangUnsupported: 'Selected voice recognition language is not supported by this browser. Try switching language or typing.',
    voiceError: 'Voice input stopped unexpectedly. Please try again or type your question.',
    voiceRequesting: 'Requesting microphone access...',
    voiceListening: 'Listening',
    sourcesLabel: 'Sources',
    speakLabel: 'Listen to response',
    schemeFoundLabel: 'Potentially Relevant Schemes',
    whyLabel: 'Why relevant',
    benefitsLabel: 'Benefits',
    eligibilityLabel: 'Eligibility',
    docsLabel: 'Required documents',
    stepsLabel: 'Application steps',
    portalLabel: 'Official portal',
    viewDetailsLabel: 'View Official Details',
    applyPortalLabel: 'Apply on Official Portal',
    openFormLabel: 'Open Registration Form',
    availability: 'Available in Marathi, Hindi and English.',
    disclaimer: 'GramSetu provides guidance based on available government information. Final eligibility and approval are determined by the relevant authorities.',
  },

  mr: {
    eyebrow: 'तुमचा वैयक्तिक शासकीय सहाय्यक',
    heading: 'GramSetu ला विचारा.',
    description: 'तुम्हाला काय हवे आहे ते तुमच्या शब्दांत सांगा. संबंधित शासकीय योजना शोधा आणि पुढील प्रक्रिया समजून घ्या.',
    chooseLanguage: 'तुमची भाषा निवडा',
    assistant: 'GramSetu सहाय्यक',
    assistantSubtitle: 'शासकीय माहिती आणि मार्गदर्शन',
    statusConnected: 'सक्रिय AI',
    welcome: 'आज आम्ही तुम्हाला कशी मदत करू शकतो?',
    welcomeDescription: 'प्रश्न विचारा किंवा खालील पर्यायांपैकी एक निवडा.',
    suggestions: [
      'शेतकऱ्यांसाठी कोणत्या शासकीय योजना उपलब्ध आहेत?',
      'माझ्या शिक्षणासाठी आर्थिक मदत हवी आहे.',
      'घरकुलासाठी मदत कशी मिळवता येईल?',
      'शासकीय योजनांसाठी कोणती कागदपत्रे आवश्यक आहेत?',
    ],
    you: 'तुम्ही',
    responseTitle: 'GramSetu सहाय्यक',
    thinking: 'उपलब्ध स्रोतांमध्ये शोध घेत आहे...',
    errorFallback: 'GramSetu सहाय्यक सेवेशी संपर्क साधता आला नाही. कृपया बॅकएंड सुरू असल्याची खात्री करून पुन्हा प्रयत्न करा.',
    placeholder: 'तुम्हाला कोणत्या मदतीची गरज आहे ते सांगा...',
    send: 'संदेश पाठवा',
    voiceStart: 'व्हॉइस इनपुट सुरू करा',
    voiceStop: 'व्हॉइस इनपुट थांबवा',
    voiceUnsupported: 'या ब्राउझरमध्ये व्हॉइस इनपुट उपलब्ध नाही. कृपया Google Chrome किंवा Microsoft Edge वापरा किंवा प्रश्न टाइप करा.',
    voiceInsecure: 'मायक्रोफोन वापरण्यासाठी HTTPS किंवा localhost आवश्यक आहे. कृपया http://localhost:5173 किंवा HTTPS वर उघडा.',
    voiceDenied: 'मायक्रोफोन परवानगी नाकारली गेली. ब्राउझरच्या अ‍ॅड्रेस बारमध्ये मायक्रोफोन परवानगी द्या आणि पुन्हा प्रयत्न करा.',
    voiceNoMic: 'मायक्रोफोन आढळला नाही किंवा तो इतर अ‍ॅपमध्ये वापरला जात आहे. कृपया मायक्रोफोन तपासा आणि पुन्हा प्रयत्न करा.',
    voiceNoSpeech: 'आवाज ऐकू आला नाही. कृपया मायक्रोफोनजवळ स्पष्टपणे बोला आणि पुन्हा प्रयत्न करा.',
    voiceNetwork: 'व्हॉइस ओळखण्यासाठी नेटवर्क त्रुटी आली. कृपया इंटरनेट कनेक्शन तपासा आणि पुन्हा प्रयत्न करा.',
    voiceLangUnsupported: 'निवडलेली व्हॉइस भाषा या ब्राउझरमध्ये समर्थित नाही. कृपया भाषा बदला किंवा टाइप करा.',
    voiceError: 'व्हॉइस इनपुट अचानक थांबले. कृपया पुन्हा प्रयत्न करा किंवा प्रश्न टाइप करा.',
    voiceRequesting: 'मायक्रोफोन परवानगी मागत आहे...',
    voiceListening: 'ऐकत आहे',
    sourcesLabel: 'स्रोत',
    speakLabel: 'उत्तर ऐका',
    schemeFoundLabel: 'संभाव्य उपयुक्त योजना',
    whyLabel: 'का उपयुक्त आहे',
    benefitsLabel: 'लाभ',
    eligibilityLabel: 'पात्रता',
    docsLabel: 'आवश्यक कागदपत्रे',
    stepsLabel: 'अर्ज प्रक्रिया',
    portalLabel: 'अधिकृत पोर्टल',
    viewDetailsLabel: 'अधिकृत तपशील पहा',
    applyPortalLabel: 'अधिकृत पोर्टलवर अर्ज करा',
    openFormLabel: 'नोंदणी अर्ज उघडा',
    availability: 'मराठी, हिंदी आणि इंग्रजीमध्ये उपलब्ध.',
    disclaimer: 'GramSetu उपलब्ध शासकीय माहितीच्या आधारे मार्गदर्शन करते. अंतिम पात्रता आणि मंजुरी संबंधित शासकीय अधिकारी ठरवतात.',
  },

  hi: {
    eyebrow: 'आपका व्यक्तिगत सरकारी सहायता सहायक',
    heading: 'GramSetu से पूछें।',
    description: 'आपको क्या चाहिए, अपने शब्दों में बताएँ। संबंधित सरकारी योजनाएँ खोजें और आगे की प्रक्रिया समझें।',
    chooseLanguage: 'अपनी भाषा चुनें',
    assistant: 'GramSetu सहायक',
    assistantSubtitle: 'सरकारी जानकारी और मार्गदर्शन',
    statusConnected: 'सक्रिय AI',
    welcome: 'आज हम आपकी कैसे मदद कर सकते हैं?',
    welcomeDescription: 'कोई प्रश्न पूछें या नीचे दिए गए सुझावों में से चुनें।',
    suggestions: [
      'किसानों के लिए कौन-सी सरकारी योजनाएँ उपलब्ध हैं?',
      'मुझे अपनी शिक्षा के लिए आर्थिक सहायता चाहिए।',
      'आवास सहायता कैसे प्राप्त कर सकते हैं?',
      'सरकारी योजनाओं के लिए कौन-से दस्तावेज़ चाहिए?',
    ],
    you: 'आप',
    responseTitle: 'GramSetu सहायक',
    thinking: 'उपलब्ध स्रोतों में खोज की जा रही है...',
    errorFallback: 'GramSetu सहायक सेवा से संपर्क नहीं हो सका। कृपया सुनिश्चित करें कि बैकएंड चल रहा है और फिर प्रयास करें।',
    placeholder: 'बताएँ कि आपको किस सहायता की आवश्यकता है...',
    send: 'संदेश भेजें',
    voiceStart: 'वॉइस इनपुट शुरू करें',
    voiceStop: 'वॉइस इनपुट रोकें',
    voiceUnsupported: 'इस ब्राउज़र में वॉइस इनपुट समर्थित नहीं है। कृपया Google Chrome या Microsoft Edge का उपयोग करें या प्रश्न टाइप करें।',
    voiceInsecure: 'माइक्रोफ़ोन एक्सेस के लिए HTTPS या localhost आवश्यक है। कृपया http://localhost:5173 या HTTPS पर खोलें।',
    voiceDenied: 'माइक्रोफ़ोन अनुमति अस्वीकार कर दी गई। ब्राउज़र के एड्रेस बार में अनुमति दें और फिर प्रयास करें।',
    voiceNoMic: 'कोई माइक्रोफ़ोन नहीं मिला या वह किसी अन्य ऐप में उपयोग हो रहा है। कृपया जाँचकर फिर प्रयास करें।',
    voiceNoSpeech: 'कोई आवाज़ सुनाई नहीं दी। कृपया माइक्रोफ़ोन में स्पष्ट रूप से बोलें और फिर प्रयास करें।',
    voiceNetwork: 'स्पीच रिकग्निशन में नेटवर्क त्रुटि हुई। कृपया इंटरनेट कनेक्शन जाँचें और फिर प्रयास करें।',
    voiceLangUnsupported: 'चयनित वॉइस भाषा इस ब्राउज़र में समर्थित नहीं है। कृपया भाषा बदलें या टाइप करें।',
    voiceError: 'वॉइस इनपुट अचानक रुक गया। कृपया फिर प्रयास करें या प्रश्न टाइप करें।',
    voiceRequesting: 'माइक्रोफ़ोन अनुमति ली जा रही है...',
    voiceListening: 'सुन रहे हैं',
    sourcesLabel: 'स्रोत',
    speakLabel: 'उत्तर सुनें',
    schemeFoundLabel: 'संभावित रूप से प्रासंगिक योजनाएँ',
    whyLabel: 'क्यों प्रासंगिक',
    benefitsLabel: 'लाभ',
    eligibilityLabel: 'पात्रता',
    docsLabel: 'आवश्यक दस्तावेज़',
    stepsLabel: 'आवेदन प्रक्रिया',
    portalLabel: 'आधिकारिक पोर्टल',
    viewDetailsLabel: 'आधिकारिक विवरण देखें',
    applyPortalLabel: 'आधिकारिक पोर्टल पर आवेदन करें',
    openFormLabel: 'पंजीकरण फ़ॉर्म खोलें',
    availability: 'मराठी, हिंदी और अंग्रेज़ी में उपलब्ध।',
    disclaimer: 'GramSetu उपलब्ध सरकारी जानकारी के आधार पर मार्गदर्शन प्रदान करता है। अंतिम पात्रता और मंज़ूरी संबंधित अधिकारी तय करते हैं।',
  },
};

const languages = [
  { code: 'en', label: 'English', speechCode: 'en-IN' },
  { code: 'mr', label: 'मराठी', speechCode: 'mr-IN' },
  { code: 'hi', label: 'हिन्दी', speechCode: 'hi-IN' },
];

export default function Assistant() {
  const { language, setLanguage } = useLanguage();
  const location = useLocation();
  const t = translations[language] || translations.en;

  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [listening, setListening] = useState(false);
  const [interimTranscript, setInterimTranscript] = useState('');
  const [voiceStatus, setVoiceStatus] = useState('');
  const [scamOpen, setScamOpen] = useState(true);
  const scamSectionRef = useRef(null);
  const [scamText, setScamText] = useState('');
  const [scamUrl, setScamUrl] = useState('');
  const [scamResult, setScamResult] = useState(null);
  const [scamLoading, setScamLoading] = useState(false);
  const [scamError, setScamError] = useState('');

  const recognitionRef = useRef(null);
  const baseMessageRef = useRef('');
  const userStoppedRef = useRef(false);
  const initialHandledRef = useRef(false);
  const bottomRef = useRef(null);

  // Restore latest persisted conversation for logged-in users
  useEffect(() => {
    const token = sessionStorage.getItem('gramsetu_token');
    if (!token) return;
    let active = true;

    getAssistantConversations()
      .then((res) => {
        if (!active || !res.conversations?.length) return null;
        const latest = res.conversations[0];
        setConversationId(latest.conversation_id);
        return getConversationMessages(latest.conversation_id);
      })
      .then((conv) => {
        if (!active || !conv?.messages?.length) return;
        const mapped = conv.messages.map((m) => ({
          id: m.message_id,
          role: m.sender_role,
          text: m.content,
          citations: m.metadata?.citations || [],
          recommendedSchemes: m.metadata?.recommended_schemes || [],
          provider: m.provider,
        }));
        setMessages((prev) => (prev.length === 0 ? mapped : prev));
      })
      .catch(() => {
        // Silent fallback if backend unreachable on initial mount
      });

    return () => {
      active = false;
    };
  }, []);

  // Pre-fill prompt if navigated with state.initialMessage
  useEffect(() => {
    const initMsg = location.state?.initialMessage;
    if (initMsg && !initialHandledRef.current) {
      initialHandledRef.current = true;
      setMessage(initMsg);
    }
  }, [location.state]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  // Stop active voice recognition cleanly if language changes
  useEffect(() => {
    if (recognitionRef.current && listening) {
      userStoppedRef.current = true;
      try {
        recognitionRef.current.abort();
      } catch {
        // ignore
      }
      recognitionRef.current = null;
      setListening(false);
      setInterimTranscript('');
      setVoiceStatus('');
    }
  }, [language]); // eslint-disable-line react-hooks/exhaustive-deps

  // Cleanup active voice recognition on unmount
  useEffect(() => {
    return () => {
      userStoppedRef.current = true;
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort();
        } catch {
          // ignore
        }
        recognitionRef.current = null;
      }
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const sendMessage = async (textToSend) => {
    const trimmed = (textToSend || '').trim();
    if (!trimmed || loading) return;

    setError('');
    const userMsg = {
      id: `u-${Date.now()}`,
      role: 'user',
      text: trimmed,
    };
    setMessages((prev) => [...prev, userMsg]);
    setMessage('');
    setLoading(true);

    try {
      const data = await sendAssistantMessage({
        message: trimmed,
        language,
        conversation_id: conversationId,
        use_rag: true,
      });

      if (data.conversation_id) {
        setConversationId(data.conversation_id);
      }

      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          text: data.ai_response,
          citations: data.citations || [],
          recommendedSchemes: data.recommended_schemes || [],
          followUps: data.follow_up_questions || [],
          provider: data.provider,
          grounded: data.grounded,
        },
      ]);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === 'string' ? detail : t.errorFallback);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage(message);
  };

  const selectSuggestion = (suggestion) => {
    setMessage(suggestion);
  };

  const handleScamCheck = async (e) => {
    e.preventDefault();
    if (!scamText.trim() && !scamUrl.trim()) return;
    setScamError('');
    setScamLoading(true);
    try {
      const res = await checkSchemeScam({
        text: scamText.trim() || scamUrl.trim(),
        url: scamUrl.trim() || undefined,
        language,
      });
      setScamResult(res);
    } catch {
      setScamError(
        language === 'mr'
          ? 'तपासणी करताना त्रुटी आली. कृपया बॅकएंड तपासा.'
          : language === 'hi'
          ? 'जाँच करते समय त्रुटि हुई। कृपया बैकएंड जाँचें।'
          : 'Could not run scam check. Please make sure the backend is running.'
      );
    } finally {
      setScamLoading(false);
    }
  };

  const toggleVoiceInput = async () => {
    setError('');

    // Stop cleanly if already listening
    if (listening && recognitionRef.current) {
      userStoppedRef.current = true;
      setVoiceStatus('');
      setInterimTranscript('');
      try {
        recognitionRef.current.stop();
      } catch {
        setListening(false);
      }
      return;
    }

    if (!window.isSecureContext) {
      setError(t.voiceInsecure);
      return;
    }

    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      setError(t.voiceUnsupported);
      return;
    }

    // Explicitly request microphone permission & verify a mic exists,
    // then release the temporary stream so SpeechRecognition can capture it.
    if (navigator.mediaDevices?.getUserMedia) {
      setVoiceStatus(t.voiceRequesting);
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        stream.getTracks().forEach((track) => track.stop());
      } catch (permErr) {
        setVoiceStatus('');
        const name = permErr?.name || '';
        if (name === 'NotAllowedError' || name === 'PermissionDeniedError') {
          setError(t.voiceDenied);
        } else if (name === 'NotFoundError' || name === 'DevicesNotFoundError' || name === 'NotReadableError') {
          setError(t.voiceNoMic);
        } else {
          setError(`${t.voiceError} (${name || 'mic'})`);
        }
        return;
      }
    }

    // Abort any stale instance before creating a fresh one
    if (recognitionRef.current) {
      try {
        recognitionRef.current.abort();
      } catch {
        // ignore
      }
      recognitionRef.current = null;
    }

    const langObj = languages.find((l) => l.code === language) || languages[0];
    baseMessageRef.current = message.trim();
    userStoppedRef.current = false;
    setInterimTranscript('');

    try {
      const recognition = new SpeechRec();
      recognition.lang = langObj.speechCode;
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.maxAlternatives = 1;

      let finalCaptured = '';

      recognition.onstart = () => {
        setListening(true);
        setVoiceStatus(`${t.voiceListening} (${langObj.speechCode})...`);
      };

      recognition.onresult = (event) => {
        let interim = '';
        let newlyFinal = '';
        for (let i = event.resultIndex; i < event.results.length; i += 1) {
          const piece = event.results[i]?.[0]?.transcript || '';
          if (event.results[i].isFinal) {
            newlyFinal += `${newlyFinal ? ' ' : ''}${piece.trim()}`;
          } else {
            interim += `${interim ? ' ' : ''}${piece}`;
          }
        }
        if (newlyFinal) {
          finalCaptured = `${finalCaptured} ${newlyFinal}`.trim();
          const combined = `${baseMessageRef.current} ${finalCaptured}`.trim();
          setMessage(combined);
        }
        setInterimTranscript(interim.trim());
      };

      recognition.onerror = (event) => {
        const code = event?.error || '';
        setListening(false);
        setInterimTranscript('');
        setVoiceStatus('');
        if (code === 'aborted' && userStoppedRef.current) {
          return;
        }
        if (code === 'not-allowed' || code === 'service-not-allowed') {
          setError(t.voiceDenied);
        } else if (code === 'audio-capture') {
          setError(t.voiceNoMic);
        } else if (code === 'no-speech') {
          setError(t.voiceNoSpeech);
        } else if (code === 'network') {
          setError(t.voiceNetwork);
        } else if (code === 'language-not-supported') {
          setError(t.voiceLangUnsupported);
        } else {
          setError(`${t.voiceError}${code ? ` (${code})` : ''}`);
        }
      };

      recognition.onend = () => {
        setListening(false);
        setInterimTranscript('');
        setVoiceStatus('');
        if (recognitionRef.current === recognition) {
          recognitionRef.current = null;
        }
      };

      recognitionRef.current = recognition;
      recognition.start();
    } catch (startErr) {
      recognitionRef.current = null;
      setListening(false);
      setInterimTranscript('');
      setVoiceStatus('');
      setError(`${t.voiceError} (${startErr?.name || 'start'})`);
    }
  };

  const speakResponse = async (text) => {
    if (!text) return;
    try {
      const blob = await synthesizeSpeech(text, language);
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onended = () => URL.revokeObjectURL(url);
      audio.play().catch(() => URL.revokeObjectURL(url));
    } catch {
      // Browser SpeechSynthesis fallback when server TTS is unavailable
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        const langObj = languages.find((l) => l.code === language) || languages[0];
        utterance.lang = langObj.speechCode;
        window.speechSynthesis.speak(utterance);
      }
    }
  };

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <div className="max-w-6xl mx-auto px-6 py-10 md:py-14">

        {/* Heading */}
        <section>
          <div className="flex items-center gap-2 text-[#C66B51]">
            <Sparkles size={19} />
            <p className="text-xs font-semibold uppercase tracking-[0.2em]">
              {t.eyebrow}
            </p>
          </div>

          <div className="flex flex-col md:flex-row md:items-end md:justify-between gap-5 mt-5">
            <div>
              <h1 className="text-4xl md:text-5xl font-semibold">
                {t.heading}
              </h1>

              <p className="text-[#202B45]/60 mt-4 max-w-2xl leading-relaxed">
                {t.description}
              </p>
            </div>

            <div className="flex items-center gap-2 text-sm text-[#202B45]/60">
              <Globe size={17} />
              <span>{t.chooseLanguage}</span>
            </div>
          </div>
        </section>

        {/* Language Selector */}
        <section className="flex flex-wrap items-center justify-between gap-3 mt-8">
          <div className="flex flex-wrap gap-2">
            {languages.map((item) => (
              <button
                key={item.code}
                type="button"
                onClick={() => setLanguage(item.code)}
                aria-pressed={language === item.code}
                className={`px-5 py-2.5 rounded-full text-sm font-medium border transition ${
                  language === item.code
                    ? 'bg-[#202B45] text-white border-[#202B45]'
                    : 'bg-white/70 border-[#202B45]/10 hover:border-[#C66B51]'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={() => {
              setScamOpen(true);
              setTimeout(() => scamSectionRef.current?.scrollIntoView({ behavior: 'smooth', block: 'center' }), 50);
            }}
            className="inline-flex items-center gap-2 rounded-full border border-[#C66B51]/40 bg-[#C66B51]/10 px-4 py-2.5 text-xs font-semibold text-[#C66B51] hover:bg-[#C66B51] hover:text-white transition"
          >
            <ShieldAlert size={15} />
            {language === 'mr'
              ? 'फसवणूक संदेश / लिंक तपासा'
              : language === 'hi'
              ? 'धोखाधड़ी संदेश / लिंक जाँचें'
              : 'Scam Detector'}
          </button>
        </section>

        {/* Innovation: Government Scheme Scam Detector (always visible directly below chat controls without disturbing chat) */}
        <section
          ref={scamSectionRef}
          id="scam-detector"
          className="mt-5 rounded-3xl border border-[#C66B51]/30 bg-white/90 p-5 md:p-6 shadow-sm"
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2.5 text-[#C66B51]">
              <ShieldAlert size={20} />
              <h2 className="text-base font-semibold text-[#202B45]">
                {language === 'mr'
                  ? 'शासकीय योजना फसवणूक तपासक (Scam Detector)'
                  : language === 'hi'
                  ? 'सरकारी योजना धोखाधड़ी जाँचक (Scam Detector)'
                  : 'Government Scheme Scam Detector'}
              </h2>
            </div>
            <button
              type="button"
              onClick={() => setScamOpen((prev) => !prev)}
              aria-expanded={scamOpen}
              className="inline-flex items-center gap-1 rounded-full bg-[#F4EBDD] px-3 py-1 text-[11px] font-semibold text-[#202B45]/75 hover:text-[#C66B51]"
            >
              {scamOpen
                ? language === 'mr' ? 'लपवा' : language === 'hi' ? 'छुपाएँ' : 'Hide'
                : language === 'mr' ? 'उघडा' : language === 'hi' ? 'खोलें' : 'Show'}
              {scamOpen ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            </button>
          </div>
          {scamOpen && (
            <>
              <p className="mt-1.5 text-xs text-[#202B45]/60">
                {language === 'mr'
                  ? 'संशयास्पद SMS, WhatsApp मेसेज किंवा लिंक पेस्ट करा. GramSetu अधिकृत शासकीय डोमेनशी तुलना करून धोका दाखवेल.'
                  : language === 'hi'
                  ? 'संदिग्ध SMS, WhatsApp संदेश या लिंक पेस्ट करें। GramSetu आधिकारिक सरकारी डोमेन से तुलना करके जोखिम बताएगा।'
                  : 'Paste any suspicious SMS, WhatsApp forward, fee request, or link to check red flags against official GramSetu government portals.'}
              </p>
              <form onSubmit={handleScamCheck} className="mt-4 space-y-3">
                <textarea
                  rows={2}
                  value={scamText}
                  onChange={(e) => setScamText(e.target.value)}
                  placeholder={
                    language === 'mr'
                      ? 'येथे संशयास्पद संदेश पेस्ट करा...'
                      : language === 'hi'
                      ? 'यहाँ संदिग्ध संदेश पेस्ट करें...'
                      : 'Paste suspicious SMS / WhatsApp message here...'
                  }
                  className="w-full rounded-2xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-2.5 text-sm outline-none focus:border-[#C66B51]"
                />
                <div className="flex flex-wrap gap-2">
                  <input
                    type="text"
                    value={scamUrl}
                    onChange={(e) => setScamUrl(e.target.value)}
                    placeholder="Optional URL (e.g. https://pmkisan.gov.in)"
                    className="flex-1 min-w-[200px] rounded-xl border border-[#202B45]/15 bg-[#F4EBDD]/50 px-4 py-2.5 text-xs outline-none focus:border-[#C66B51]"
                  />
                  <button
                    type="submit"
                    disabled={(!scamText.trim() && !scamUrl.trim()) || scamLoading}
                    className="rounded-xl bg-[#202B45] px-5 py-2.5 text-xs font-semibold text-white hover:bg-[#C66B51] transition disabled:opacity-40"
                  >
                    {scamLoading
                      ? '...'
                      : language === 'mr'
                      ? 'तपासा'
                      : language === 'hi'
                      ? 'जाँचें'
                      : 'Check Risk'}
                  </button>
                </div>
              </form>
              {scamError && (
                <p className="mt-3 text-xs text-[#C66B51]">{scamError}</p>
              )}
              {scamResult && (
                <div className="mt-4 rounded-2xl border border-[#202B45]/10 bg-[#F4EBDD]/60 p-4 space-y-2.5 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className={`font-semibold text-sm ${
                      scamResult.risk_level === 'high'
                        ? 'text-[#C66B51]'
                        : scamResult.risk_level === 'medium'
                        ? 'text-[#202B45]'
                        : 'text-[#789276]'
                    }`}>
                      {scamResult.risk_label}
                    </span>
                    <span className="rounded-full bg-white px-3 py-0.5 text-[11px] font-semibold">
                      Risk Score: {scamResult.risk_score}/100
                    </span>
                  </div>
                  {scamResult.red_flags?.length > 0 && (
                    <ul className="list-disc pl-5 space-y-1 text-[#C66B51]">
                      {scamResult.red_flags.map((rf) => (
                        <li key={rf}>{rf}</li>
                      ))}
                    </ul>
                  )}
                  {scamResult.matched_official_schemes?.length > 0 && (
                    <div className="rounded-xl bg-white p-3">
                      <p className="font-semibold text-[#789276]">
                        {language === 'mr'
                          ? 'जुळणारे अधिकृत पोर्टल:'
                          : language === 'hi'
                          ? 'मिलते-जुलते आधिकारिक पोर्टल:'
                          : 'Matched Official Portal(s) in GramSetu:'}
                      </p>
                      <ul className="mt-1 space-y-1">
                        {scamResult.matched_official_schemes.map((m) => (
                          <li key={m.scheme_code}>
                            {m.scheme_name} —{' '}
                            <a
                              href={m.official_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="underline text-[#202B45]"
                            >
                              {m.official_url}
                            </a>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  <ul className="list-disc pl-5 space-y-1 text-[#202B45]/70">
                    {scamResult.safe_actions?.map((a) => (
                      <li key={a}>{a}</li>
                    ))}
                  </ul>
                  <p className="text-[11px] text-[#202B45]/50">{scamResult.disclaimer}</p>
                </div>
              )}
            </>
          )}
        </section>

        {/* Chat Area */}
        <section className="mt-8 bg-white/75 border border-[#202B45]/10 rounded-3xl overflow-hidden">

          {/* Chat Header */}
          <div className="flex items-center justify-between px-6 py-5 border-b border-[#202B45]/10">
            <div className="flex items-center gap-3">
              <div className="w-11 h-11 rounded-2xl bg-[#202B45] text-white flex items-center justify-center">
                <Bot size={22} />
              </div>

              <div>
                <h2 className="font-semibold">{t.assistant}</h2>
                <p className="text-xs text-[#202B45]/50 mt-1">
                  {t.assistantSubtitle}
                </p>
              </div>
            </div>

            <span className="text-xs bg-[#F4EBDD] px-3 py-2 rounded-full text-[#C66B51]">
              {t.statusConnected}
            </span>
          </div>

          {/* Messages */}
          <div className="min-h-[340px] max-h-[520px] overflow-y-auto p-6 md:p-8">

            {messages.length === 0 ? (
              <div className="max-w-2xl mx-auto py-8">
                <div className="w-14 h-14 rounded-2xl bg-[#F4EBDD] text-[#C66B51] flex items-center justify-center mx-auto">
                  <Sparkles size={27} />
                </div>

                <h3 className="text-xl font-semibold text-center mt-5">
                  {t.welcome}
                </h3>

                <p className="text-sm text-[#202B45]/55 text-center mt-2">
                  {t.welcomeDescription}
                </p>

                <div className="grid sm:grid-cols-2 gap-3 mt-8">
                  {t.suggestions.map((item) => (
                    <button
                      key={item}
                      type="button"
                      onClick={() => selectSuggestion(item)}
                      className="text-left bg-[#F4EBDD]/70 border border-[#202B45]/10 rounded-2xl p-4 text-sm hover:border-[#C66B51] hover:bg-white transition"
                    >
                      <span>{item}</span>
                      <ArrowRight
                        size={15}
                        className="text-[#C66B51] mt-3"
                      />
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="space-y-6">
                {messages.map((item) =>
                  item.role === 'user' ? (
                    <div key={item.id} className="flex justify-end">
                      <div className="max-w-[85%] bg-[#202B45] text-white rounded-2xl rounded-tr-sm px-5 py-4">
                        <div className="flex items-center gap-2 text-xs text-white/60 mb-2">
                          <User size={14} />
                          {t.you}
                        </div>
                        <p className="leading-relaxed text-sm whitespace-pre-wrap">
                          {item.text}
                        </p>
                      </div>
                    </div>
                  ) : (
                    <div key={item.id} className="flex items-start gap-3">
                      <div className="w-9 h-9 rounded-xl bg-[#F4EBDD] flex items-center justify-center shrink-0">
                        <Bot size={19} className="text-[#C66B51]" />
                      </div>

                      <div className="bg-[#F4EBDD]/80 rounded-2xl px-5 py-4 max-w-[85%]">
                        <div className="flex items-center justify-between gap-4">
                          <p className="text-sm font-semibold">
                            {t.responseTitle}
                          </p>
                          <button
                            type="button"
                            onClick={() => speakResponse(item.text)}
                            title={t.speakLabel}
                            aria-label={t.speakLabel}
                            className="text-[#202B45]/50 hover:text-[#C66B51] transition"
                          >
                            <Volume2 size={16} />
                          </button>
                        </div>

                        <p className="text-sm text-[#202B45]/75 mt-2 leading-relaxed whitespace-pre-wrap">
                          {item.text}
                        </p>

                        {item.recommendedSchemes?.length > 0 && (
                          <div className="mt-4 space-y-3">
                            <p className="text-[11px] font-semibold uppercase tracking-wider text-[#C66B51]">
                              {t.schemeFoundLabel} ({item.recommendedSchemes.length})
                            </p>
                            {item.recommendedSchemes.map((s) => (
                              <div
                                key={s.scheme_id}
                                className="rounded-2xl border border-[#202B45]/10 bg-white/90 p-4 text-xs"
                              >
                                <div className="flex flex-wrap items-center justify-between gap-2">
                                  <p className="text-sm font-semibold text-[#202B45]">
                                    {s.scheme_name}
                                  </p>
                                  <span className="rounded-full bg-[#F4EBDD] px-2.5 py-0.5 text-[10px] font-semibold text-[#C66B51]">
                                    {s.verification_status}
                                  </span>
                                </div>
                                <p className="mt-1.5 text-[#202B45]/70">
                                  <strong>{t.whyLabel}:</strong> {s.relevance_reason}
                                </p>
                                {s.benefit_summary && (
                                  <p className="mt-1 text-[#202B45]/70">
                                    <strong>{t.benefitsLabel}:</strong> {s.benefit_summary}
                                  </p>
                                )}
                                <p className="mt-1 text-[#789276]">
                                  <strong>{t.eligibilityLabel}:</strong> {s.eligibility_status}
                                </p>
                                {s.required_documents?.length > 0 && (
                                  <p className="mt-1 text-[#202B45]/65">
                                    <strong>{t.docsLabel}:</strong> {s.required_documents.join(', ')}
                                  </p>
                                )}
                                {s.application_steps?.length > 0 && (
                                  <p className="mt-1 text-[#202B45]/65">
                                    <strong>{t.stepsLabel}:</strong> {s.application_steps.join(' → ')}
                                  </p>
                                )}
                                {(s.official_info_url || s.official_source || s.application_portal_url || s.application_url || s.direct_form_url) && (
                                  <div className="mt-2.5 flex flex-wrap gap-2">
                                    {(s.official_info_url || s.official_source) && (
                                      <a
                                        href={s.official_info_url || s.official_source}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="inline-flex items-center rounded-full border border-[#202B45]/15 bg-[#F4EBDD]/70 px-3 py-1 font-semibold text-[#202B45] hover:border-[#C66B51] hover:text-[#C66B51] transition"
                                      >
                                        {t.viewDetailsLabel}
                                      </a>
                                    )}
                                    {(s.application_portal_url || s.application_url) && (
                                      <a
                                        href={s.application_portal_url || s.application_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="inline-flex items-center rounded-full bg-[#202B45] px-3 py-1 font-semibold text-white hover:bg-[#C66B51] transition"
                                      >
                                        {t.applyPortalLabel}
                                      </a>
                                    )}
                                    {s.direct_form_url && (
                                      <a
                                        href={s.direct_form_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="inline-flex items-center rounded-full bg-[#C66B51] px-3 py-1 font-semibold text-white hover:bg-[#202B45] transition"
                                      >
                                        {t.openFormLabel}
                                      </a>
                                    )}
                                  </div>
                                )}
                              </div>
                            ))}
                          </div>
                        )}

                        {item.citations?.length > 0 && (
                          <div className="mt-3 pt-3 border-t border-[#202B45]/10">
                            <p className="text-[11px] font-semibold uppercase tracking-wider text-[#202B45]/50">
                              {t.sourcesLabel}
                            </p>
                            <ul className="mt-1 space-y-1">
                              {item.citations.map((c) => (
                                <li key={`${c.doc_id}-${c.citation_id}`} className="text-xs text-[#202B45]/60">
                                  [{c.citation_id}] {c.source_url ? (
                                    <a
                                      href={c.source_url}
                                      target="_blank"
                                      rel="noreferrer"
                                      className="underline hover:text-[#C66B51]"
                                    >
                                      {c.title}
                                    </a>
                                  ) : c.title}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}

                        {item.followUps?.length > 0 && (
                          <div className="flex flex-wrap gap-2 mt-3">
                            {item.followUps.slice(0, 3).map((q) => (
                              <button
                                key={q}
                                type="button"
                                onClick={() => selectSuggestion(q)}
                                className="text-xs bg-white/80 border border-[#202B45]/10 rounded-full px-3 py-1.5 hover:border-[#C66B51] transition"
                              >
                                {q}
                              </button>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  )
                )}

                {loading && (
                  <div className="flex items-start gap-3">
                    <div className="w-9 h-9 rounded-xl bg-[#F4EBDD] flex items-center justify-center shrink-0">
                      <Loader2 size={18} className="text-[#C66B51] animate-spin" />
                    </div>
                    <div className="bg-[#F4EBDD]/80 rounded-2xl px-5 py-4">
                      <p className="text-sm text-[#202B45]/60">{t.thinking}</p>
                    </div>
                  </div>
                )}

                <div ref={bottomRef} />
              </div>
            )}
          </div>

          {error && (
            <div className="mx-5 md:mx-6 mb-3 px-4 py-3 rounded-xl bg-[#C66B51]/10 border border-[#C66B51]/30 text-sm text-[#202B45]">
              {error}
            </div>
          )}

          {(voiceStatus || listening || interimTranscript) && (
            <div className="mx-5 md:mx-6 mb-3 flex items-center gap-2.5 rounded-xl border border-[#C66B51]/30 bg-[#C66B51]/10 px-4 py-2.5 text-xs text-[#202B45]">
              <span className="h-2.5 w-2.5 shrink-0 rounded-full bg-[#C66B51] animate-pulse" />
              <span className="font-semibold">
                {voiceStatus || `${t.voiceListening}...`}
              </span>
              {interimTranscript && (
                <span className="truncate italic text-[#202B45]/75">
                  &ldquo;{interimTranscript}&rdquo;
                </span>
              )}
            </div>
          )}

          {/* Message Input */}
          <form
            onSubmit={handleSubmit}
            className="p-5 md:p-6 border-t border-[#202B45]/10"
          >
            <div className="flex items-center gap-3 bg-[#F4EBDD] rounded-2xl border border-[#202B45]/10 p-2">
              <input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder={listening ? `${t.voiceListening}...` : t.placeholder}
                className="flex-1 min-w-0 bg-transparent px-3 py-3 outline-none text-sm"
              />

              <button
                type="button"
                onClick={toggleVoiceInput}
                title={listening ? t.voiceStop : t.voiceStart}
                aria-label={listening ? t.voiceStop : t.voiceStart}
                aria-pressed={listening}
                className={`p-3 rounded-xl transition ${
                  listening
                    ? 'bg-[#C66B51] text-white animate-pulse'
                    : 'text-[#202B45]/70 hover:bg-white/60 hover:text-[#C66B51]'
                }`}
              >
                {listening ? <MicOff size={20} /> : <Mic size={20} />}
              </button>

              <button
                type="submit"
                disabled={!message.trim() || loading}
                className="bg-[#202B45] text-white p-3 rounded-xl hover:bg-[#C66B51] transition disabled:opacity-40"
                aria-label={t.send}
                title={t.send}
              >
                <Send size={19} />
              </button>
            </div>

            <p className="text-xs text-[#202B45]/40 mt-3 text-center">
              {t.availability}
            </p>
          </form>
        </section>

        {/* Information Note */}
        <p className="text-xs text-[#202B45]/45 text-center mt-5 leading-relaxed">
          {t.disclaimer}
        </p>

      </div>
    </main>
  );
}
