
import { useState } from 'react';
import {
  ArrowRight,
  Bot,
  Globe,
  Mic,
  Send,
  Sparkles,
  User,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const translations = {
  en: {
    eyebrow: 'Your personal government support assistant',
    heading: 'Ask GramSetu.',
    description: 'Explain what you need in your own words. Discover relevant government support and understand the steps ahead.',
    chooseLanguage: 'Choose your language',
    assistant: 'GramSetu Assistant',
    assistantSubtitle: 'Government information and guidance',
    demo: 'Demo mode',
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
    response: 'Your question has been added. AI-powered responses and verified scheme recommendations will be available after the backend integration.',
    placeholder: 'Describe what support you need...',
    send: 'Send message',
    voiceTitle: 'Voice input will be enabled during integration',
    availability: 'Available in Marathi, Hindi and English. Voice input will be integrated later.',
    disclaimer: 'GramSetu provides guidance based on available government information. Final eligibility and approval are determined by the relevant authorities.',
  },

  mr: {
    eyebrow: 'तुमचा वैयक्तिक शासकीय सहाय्यक',
    heading: 'GramSetu ला विचारा.',
    description: 'तुम्हाला काय हवे आहे ते तुमच्या शब्दांत सांगा. संबंधित शासकीय योजना शोधा आणि पुढील प्रक्रिया समजून घ्या.',
    chooseLanguage: 'तुमची भाषा निवडा',
    assistant: 'GramSetu सहाय्यक',
    assistantSubtitle: 'शासकीय माहिती आणि मार्गदर्शन',
    demo: 'डेमो मोड',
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
    response: 'तुमचा प्रश्न नोंदवला आहे. बॅकएंड इंटिग्रेशन पूर्ण झाल्यानंतर AI आधारित उत्तरे आणि पडताळलेल्या योजनांच्या शिफारसी उपलब्ध होतील.',
    placeholder: 'तुम्हाला कोणत्या मदतीची गरज आहे ते सांगा...',
    send: 'संदेश पाठवा',
    voiceTitle: 'व्हॉइस इनपुट इंटिग्रेशनदरम्यान सुरू केले जाईल',
    availability: 'मराठी, हिंदी आणि इंग्रजीमध्ये उपलब्ध. व्हॉइस इनपुट नंतर जोडले जाईल.',
    disclaimer: 'GramSetu उपलब्ध शासकीय माहितीच्या आधारे मार्गदर्शन करते. अंतिम पात्रता आणि मंजुरी संबंधित शासकीय अधिकारी ठरवतात.',
  },

  hi: {
    eyebrow: 'आपका व्यक्तिगत सरकारी सहायता सहायक',
    heading: 'GramSetu से पूछें।',
    description: 'आपको क्या चाहिए, अपने शब्दों में बताएँ। संबंधित सरकारी योजनाएँ खोजें और आगे की प्रक्रिया समझें।',
    chooseLanguage: 'अपनी भाषा चुनें',
    assistant: 'GramSetu सहायक',
    assistantSubtitle: 'सरकारी जानकारी और मार्गदर्शन',
    demo: 'डेमो मोड',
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
    response: 'आपका प्रश्न जोड़ दिया गया है। बैकएंड इंटीग्रेशन पूरा होने के बाद AI आधारित उत्तर और सत्यापित योजना सुझाव उपलब्ध होंगे।',
    placeholder: 'बताएँ कि आपको किस सहायता की आवश्यकता है...',
    send: 'संदेश भेजें',
    voiceTitle: 'वॉइस इनपुट इंटीग्रेशन के दौरान उपलब्ध होगा',
    availability: 'मराठी, हिंदी और अंग्रेज़ी में उपलब्ध। वॉइस इनपुट बाद में जोड़ा जाएगा।',
    disclaimer: 'GramSetu उपलब्ध सरकारी जानकारी के आधार पर मार्गदर्शन प्रदान करता है। अंतिम पात्रता और मंज़ूरी संबंधित अधिकारी तय करते हैं।',
  },
};

const languages = [
  { code: 'en', label: 'English' },
  { code: 'mr', label: 'मराठी' },
  { code: 'hi', label: 'हिन्दी' },
];

export default function Assistant() {
  const { language, setLanguage } = useLanguage();
  const t = translations[language] || translations.en;

  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([]);

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!message.trim()) return;

    setMessages((previous) => [
      ...previous,
      {
        id: Date.now(),
        text: message.trim(),
      },
    ]);

    setMessage('');
  };

  const selectSuggestion = (suggestion) => {
    setMessage(suggestion);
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
        <section className="flex flex-wrap gap-2 mt-8">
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
              {t.demo}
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
                {messages.map((item) => (
                  <div key={item.id} className="flex justify-end">
                    <div className="max-w-[85%] bg-[#202B45] text-white rounded-2xl rounded-tr-sm px-5 py-4">
                      <div className="flex items-center gap-2 text-xs text-white/60 mb-2">
                        <User size={14} />
                        {t.you}
                      </div>
                      <p className="leading-relaxed text-sm">
                        {item.text}
                      </p>
                    </div>
                  </div>
                ))}

                <div className="flex items-start gap-3">
                  <div className="w-9 h-9 rounded-xl bg-[#F4EBDD] flex items-center justify-center shrink-0">
                    <Bot size={19} className="text-[#C66B51]" />
                  </div>

                  <div className="bg-[#F4EBDD]/80 rounded-2xl px-5 py-4 max-w-[85%]">
                    <p className="text-sm font-semibold">
                      {t.responseTitle}
                    </p>
                    <p className="text-sm text-[#202B45]/60 mt-2 leading-relaxed">
                      {t.response}
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Message Input */}
          <form
            onSubmit={handleSubmit}
            className="p-5 md:p-6 border-t border-[#202B45]/10"
          >
            <div className="flex items-center gap-3 bg-[#F4EBDD] rounded-2xl border border-[#202B45]/10 p-2">
              <input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder={t.placeholder}
                className="flex-1 min-w-0 bg-transparent px-3 py-3 outline-none text-sm"
              />

              <button
                type="button"
                disabled
                title={t.voiceTitle}
                aria-label={t.voiceTitle}
                className="p-3 rounded-xl text-[#202B45]/35 cursor-not-allowed"
              >
                <Mic size={20} />
              </button>

              <button
                type="submit"
                disabled={!message.trim()}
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
