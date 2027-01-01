
import { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Mic, MicOff, Send, Sparkles } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const SPEECH_CODES = { en: 'en-IN', mr: 'mr-IN', hi: 'hi-IN' };

const promptContent = {
  en: {
    title: 'GramSetu Assistant',
    heading: 'What support are you looking for?',
    description:
      "Describe your situation in your own words. You don't need to know the scheme name.",
    placeholder: 'Tell us what support you need...',
    ask: 'Ask',
    voice: 'Voice input',
    availability: 'Available in Marathi, Hindi and English.',
  },

  mr: {
    title: 'ग्रामसेतू सहाय्यक',
    heading: 'तुम्हाला कोणत्या प्रकारची मदत हवी आहे?',
    description:
      'तुमची परिस्थिती तुमच्या शब्दांत सांगा. तुम्हाला योजनेचे नाव माहीत असण्याची गरज नाही.',
    placeholder: 'तुम्हाला कोणती मदत हवी आहे ते सांगा...',
    ask: 'विचारा',
    voice: 'आवाजाद्वारे इनपुट',
    availability: 'मराठी, हिंदी आणि इंग्रजीमध्ये उपलब्ध.',
  },

  hi: {
    title: 'ग्रामसेतु सहायक',
    heading: 'आप किस प्रकार की सहायता चाहते हैं?',
    description:
      'अपनी स्थिति अपने शब्दों में बताएं। आपको योजना का नाम जानने की आवश्यकता नहीं है।',
    placeholder: 'बताएं कि आपको किस सहायता की आवश्यकता है...',
    ask: 'पूछें',
    voice: 'आवाज़ से इनपुट',
    availability: 'मराठी, हिंदी और अंग्रेज़ी में उपलब्ध।',
  },
};

export default function AssistantPrompt() {
  const [message, setMessage] = useState('');
  const [listening, setListening] = useState(false);
  const recognitionRef = useRef(null);
  const navigate = useNavigate();
  const { language } = useLanguage();

  const content = promptContent[language] || promptContent.en;

  const handleVoice = () => {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      navigate('/assistant');
      return;
    }
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    try {
      const recognition = new SpeechRec();
      recognition.lang = SPEECH_CODES[language] || 'en-IN';
      recognition.interimResults = false;
      recognition.onstart = () => setListening(true);
      recognition.onresult = (event) => {
        const transcript = event.results?.[0]?.[0]?.transcript || '';
        if (transcript) {
          setMessage((prev) => (prev ? `${prev} ${transcript}` : transcript));
        }
      };
      recognition.onerror = () => setListening(false);
      recognition.onend = () => setListening(false);
      recognitionRef.current = recognition;
      recognition.start();
    } catch {
      setListening(false);
      navigate('/assistant');
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!message.trim()) return;

    navigate('/assistant', {
      state: { initialMessage: message },
    });
  };

  return (
    <section className="max-w-5xl mx-auto px-6 pb-20">
      <div className="bg-white/70 border border-[#202B45]/10 rounded-3xl p-7 md:p-10 shadow-sm">

        <div className="flex items-center gap-2 text-[#C66B51] mb-4">
          <Sparkles size={19} />
          <span className="text-sm font-semibold uppercase tracking-widest">
            {content.title}
          </span>
        </div>

        <h2 className="text-2xl md:text-3xl font-semibold mb-3">
          {content.heading}
        </h2>

        <p className="text-[#202B45]/60 mb-7">
          {content.description}
        </p>

        <form onSubmit={handleSubmit}>
          <div className="flex flex-col md:flex-row gap-3">
            <input
              type="text"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder={content.placeholder}
              aria-label={content.placeholder}
              className="flex-1 min-w-0 bg-[#F4EBDD] rounded-2xl px-5 py-4 outline-none border border-transparent focus:border-[#7892B5]"
            />

            <div className="flex gap-3">
              <button
                type="button"
                onClick={handleVoice}
                aria-label={content.voice}
                title={content.voice}
                className={`p-4 rounded-2xl border transition ${
                  listening
                    ? 'bg-[#C66B51] text-white border-[#C66B51]'
                    : 'border-[#202B45]/15 hover:bg-[#F4EBDD]'
                }`}
              >
                {listening ? <MicOff size={21} /> : <Mic size={21} />}
              </button>

              <button
                type="submit"
                disabled={!message.trim()}
                className="flex items-center justify-center gap-2 bg-[#202B45] text-white px-6 py-4 rounded-2xl hover:bg-[#C66B51] transition disabled:opacity-40"
              >
                {content.ask} <Send size={17} />
              </button>
            </div>
          </div>
        </form>

        <p className="text-xs text-[#202B45]/45 mt-4">
          {content.availability}
        </p>

      </div>
    </section>
  );
}
