
import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  ShieldCheck,
  LockKeyhole,
  ExternalLink,
  GraduationCap,
  CreditCard,
  Home,
  BriefcaseBusiness,
  ChevronRight,
  Cloud,
  ArrowUpRight,
  FolderCheck,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

const documentCategories = [
  { icon: CreditCard, key: 'identity' },
  { icon: GraduationCap, key: 'education' },
  { icon: Home, key: 'address' },
  { icon: BriefcaseBusiness, key: 'employment' },
];

const steps = ['visit', 'signin', 'access'];

const translations = {
  en: {
    home: 'Home',
    connectedServices: 'Connected Services',
    heading: 'Your documents.',
    highlight: 'Your control.',
    description:
      'Access your digital documents through DigiLocker and understand how they can support your government service applications.',
    open: 'Open DigiLocker',
    checklist: 'Document checklist',
    connection: 'DigiLocker connection',
    notConnected: 'Not connected',
    connectionInfo:
      'Your DigiLocker account has not been linked to GramSetu. You can still visit the official service independently.',
    credentialWarning:
      'Your DigiLocker credentials and OTP must only be entered on the official platform.',
    digitalRecords: 'Your digital records',
    documentHeading: 'Documents that may support your applications.',
    documentDescription:
      'Explore common document categories. Actual availability depends on the issuing organisation and your DigiLocker account.',
    categories: {
      identity: {
        title: 'Identity documents',
        description: 'Documents used to establish identity.',
        examples: 'Aadhaar, PAN, Voter ID',
      },
      education: {
        title: 'Education documents',
        description: 'Academic records and qualifications.',
        examples: 'Marksheets, certificates, degrees',
      },
      address: {
        title: 'Address documents',
        description: 'Documents used for address verification.',
        examples: 'Driving licence, address records',
      },
      employment: {
        title: 'Employment documents',
        description: 'Records that may support employment-related services.',
        examples: 'Skill certificates, relevant records',
      },
    },
    gettingStarted: 'Getting started',
    howHeading: 'How to access your documents',
    howDescription:
      'Follow these steps to access your digital records securely through the official DigiLocker service.',
    steps: {
      visit: {
        title: 'Visit DigiLocker',
        description: 'Open the official Government of India DigiLocker platform.',
      },
      signin: {
        title: 'Sign in securely',
        description: 'Use the official authentication process and your own account.',
      },
      access: {
        title: 'Access your documents',
        description: 'View and share available documents through DigiLocker.',
      },
    },
    continue: 'Continue to official DigiLocker',
    schemeHeading: 'Preparing for a government scheme?',
    schemeDescription:
      "Use GramSetu's document checklist to understand which documents may be required for a selected scheme before beginning your application.",
    viewChecklist: 'View checklist',
    privacy: 'Your privacy matters',
    privacyDescription:
      'GramSetu does not currently connect to or retrieve documents from your DigiLocker account. Direct integration requires authorised access, secure authentication and your explicit consent. Never share your OTP or login credentials with anyone claiming to connect your account.',
    tagline: 'Bridging Rural Citizens with Government Information',
    officialWebsite: 'Official DigiLocker website',
  },

  mr: {
    home: 'मुख्यपृष्ठ',
    connectedServices: 'जोडलेल्या सेवा',
    heading: 'तुमची कागदपत्रे.',
    highlight: 'तुमचा अधिकार.',
    description:
      'DigiLocker द्वारे तुमची डिजिटल कागदपत्रे पाहा आणि ती सरकारी सेवा व योजनांच्या अर्जांसाठी कशी उपयोगी ठरू शकतात हे समजून घ्या.',
    open: 'DigiLocker उघडा',
    checklist: 'कागदपत्रांची यादी',
    connection: 'DigiLocker जोडणी',
    notConnected: 'जोडलेले नाही',
    connectionInfo:
      'तुमचे DigiLocker खाते सध्या GramSetu शी जोडलेले नाही. तुम्ही अधिकृत सेवा स्वतंत्रपणे वापरू शकता.',
    credentialWarning:
      'तुमचे DigiLocker लॉगिन तपशील आणि OTP फक्त अधिकृत प्लॅटफॉर्मवरच टाका.',
    digitalRecords: 'तुमची डिजिटल कागदपत्रे',
    documentHeading: 'तुमच्या अर्जांसाठी उपयोगी ठरू शकणारी कागदपत्रे.',
    documentDescription:
      'कागदपत्रांच्या सामान्य श्रेणी पाहा. प्रत्यक्ष उपलब्धता संबंधित कागदपत्र जारी करणारी संस्था आणि तुमच्या DigiLocker खात्यावर अवलंबून असते.',
    categories: {
      identity: {
        title: 'ओळखपत्रे',
        description: 'ओळख सिद्ध करण्यासाठी वापरली जाणारी कागदपत्रे.',
        examples: 'आधार, PAN, मतदार ओळखपत्र',
      },
      education: {
        title: 'शैक्षणिक कागदपत्रे',
        description: 'शैक्षणिक नोंदी आणि पात्रतेची प्रमाणपत्रे.',
        examples: 'गुणपत्रिका, प्रमाणपत्रे, पदवी',
      },
      address: {
        title: 'पत्त्याची कागदपत्रे',
        description: 'पत्त्याची पडताळणी करण्यासाठी वापरली जाणारी कागदपत्रे.',
        examples: 'वाहनचालक परवाना, पत्त्याचे पुरावे',
      },
      employment: {
        title: 'रोजगारविषयक कागदपत्रे',
        description: 'रोजगाराशी संबंधित सेवांसाठी उपयोगी ठरू शकणाऱ्या नोंदी.',
        examples: 'कौशल्य प्रमाणपत्रे, संबंधित नोंदी',
      },
    },
    gettingStarted: 'सुरुवात कशी करावी',
    howHeading: 'तुमची कागदपत्रे कशी पाहावीत?',
    howDescription:
      'अधिकृत DigiLocker सेवेचा वापर करून तुमची डिजिटल कागदपत्रे सुरक्षितपणे पाहण्यासाठी या पायऱ्या वापरा.',
    steps: {
      visit: {
        title: 'DigiLocker ला भेट द्या',
        description: 'भारत सरकारचे अधिकृत DigiLocker प्लॅटफॉर्म उघडा.',
      },
      signin: {
        title: 'सुरक्षितपणे लॉगिन करा',
        description: 'अधिकृत प्रमाणीकरण प्रक्रिया वापरून तुमच्या स्वतःच्या खात्यात प्रवेश करा.',
      },
      access: {
        title: 'कागदपत्रे पाहा',
        description: 'DigiLocker द्वारे उपलब्ध कागदपत्रे पाहा आणि शेअर करा.',
      },
    },
    continue: 'अधिकृत DigiLocker वर जा',
    schemeHeading: 'सरकारी योजनेसाठी अर्जाची तयारी करत आहात?',
    schemeDescription:
      'अर्ज सुरू करण्यापूर्वी निवडलेल्या योजनेसाठी कोणती कागदपत्रे आवश्यक असू शकतात हे समजून घेण्यासाठी GramSetu ची कागदपत्रांची यादी वापरा.',
    viewChecklist: 'कागदपत्रांची यादी पाहा',
    privacy: 'तुमची गोपनीयता महत्त्वाची आहे',
    privacyDescription:
      'GramSetu सध्या तुमच्या DigiLocker खात्याशी जोडलेले नाही आणि तेथून कागदपत्रे मिळवत नाही. थेट जोडणीसाठी अधिकृत परवानगी, सुरक्षित प्रमाणीकरण आणि तुमची स्पष्ट संमती आवश्यक आहे. तुमचा OTP किंवा लॉगिन तपशील कोणाशीही शेअर करू नका.',
    tagline: 'ग्रामीण नागरिकांना सरकारी माहितीशी जोडणारा दुवा',
    officialWebsite: 'अधिकृत DigiLocker वेबसाइट',
  },

  hi: {
    home: 'होम',
    connectedServices: 'जुड़ी हुई सेवाएँ',
    heading: 'आपके दस्तावेज़।',
    highlight: 'आपका नियंत्रण।',
    description:
      'DigiLocker के माध्यम से अपने डिजिटल दस्तावेज़ देखें और समझें कि वे सरकारी सेवाओं और योजनाओं के आवेदनों में कैसे उपयोगी हो सकते हैं।',
    open: 'DigiLocker खोलें',
    checklist: 'दस्तावेज़ों की सूची',
    connection: 'DigiLocker कनेक्शन',
    notConnected: 'कनेक्ट नहीं है',
    connectionInfo:
      'आपका DigiLocker खाता अभी GramSetu से जुड़ा नहीं है। आप आधिकारिक सेवा का स्वतंत्र रूप से उपयोग कर सकते हैं।',
    credentialWarning:
      'अपना DigiLocker लॉगिन विवरण और OTP केवल आधिकारिक प्लेटफ़ॉर्म पर ही दर्ज करें।',
    digitalRecords: 'आपके डिजिटल रिकॉर्ड',
    documentHeading: 'आपके आवेदनों में उपयोगी हो सकने वाले दस्तावेज़।',
    documentDescription:
      'दस्तावेज़ों की सामान्य श्रेणियाँ देखें। वास्तविक उपलब्धता जारी करने वाली संस्था और आपके DigiLocker खाते पर निर्भर करती है।',
    categories: {
      identity: {
        title: 'पहचान दस्तावेज़',
        description: 'पहचान स्थापित करने के लिए उपयोग किए जाने वाले दस्तावेज़।',
        examples: 'आधार, PAN, मतदाता पहचान पत्र',
      },
      education: {
        title: 'शिक्षा दस्तावेज़',
        description: 'शैक्षणिक रिकॉर्ड और योग्यताओं से जुड़े दस्तावेज़।',
        examples: 'अंकपत्र, प्रमाणपत्र, डिग्री',
      },
      address: {
        title: 'पते के दस्तावेज़',
        description: 'पते के सत्यापन के लिए उपयोग किए जाने वाले दस्तावेज़।',
        examples: 'ड्राइविंग लाइसेंस, पते के रिकॉर्ड',
      },
      employment: {
        title: 'रोजगार दस्तावेज़',
        description: 'रोजगार संबंधी सेवाओं में उपयोगी हो सकने वाले रिकॉर्ड।',
        examples: 'कौशल प्रमाणपत्र, संबंधित रिकॉर्ड',
      },
    },
    gettingStarted: 'शुरुआत करें',
    howHeading: 'अपने दस्तावेज़ कैसे देखें?',
    howDescription:
      'आधिकारिक DigiLocker सेवा के माध्यम से अपने डिजिटल रिकॉर्ड सुरक्षित रूप से देखने के लिए इन चरणों का पालन करें।',
    steps: {
      visit: {
        title: 'DigiLocker पर जाएँ',
        description: 'भारत सरकार का आधिकारिक DigiLocker प्लेटफ़ॉर्म खोलें।',
      },
      signin: {
        title: 'सुरक्षित रूप से लॉगिन करें',
        description: 'आधिकारिक प्रमाणीकरण प्रक्रिया और अपने खाते का उपयोग करें।',
      },
      access: {
        title: 'अपने दस्तावेज़ देखें',
        description: 'DigiLocker के माध्यम से उपलब्ध दस्तावेज़ देखें और साझा करें।',
      },
    },
    continue: 'आधिकारिक DigiLocker पर जाएँ',
    schemeHeading: 'सरकारी योजना के लिए आवेदन की तैयारी कर रहे हैं?',
    schemeDescription:
      'आवेदन शुरू करने से पहले चुनी गई योजना के लिए आवश्यक हो सकने वाले दस्तावेज़ समझने हेतु GramSetu की दस्तावेज़ सूची का उपयोग करें।',
    viewChecklist: 'सूची देखें',
    privacy: 'आपकी गोपनीयता महत्वपूर्ण है',
    privacyDescription:
      'GramSetu वर्तमान में आपके DigiLocker खाते से जुड़ा नहीं है और वहाँ से दस्तावेज़ प्राप्त नहीं करता है। सीधे एकीकरण के लिए अधिकृत पहुँच, सुरक्षित प्रमाणीकरण और आपकी स्पष्ट सहमति आवश्यक है। अपना OTP या लॉगिन विवरण किसी के साथ साझा न करें।',
    tagline: 'ग्रामीण नागरिकों को सरकारी जानकारी से जोड़ना',
    officialWebsite: 'आधिकारिक DigiLocker वेबसाइट',
  },
};

export default function DigiLocker() {
  const { language } = useLanguage();
  const content = translations[language] || translations.en;

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <header className="px-6 py-5 border-b border-[#202B45]/10">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <Link
            to="/"
            className="flex items-center gap-2 text-sm font-medium hover:text-[#C66B51] transition"
          >
            <ArrowLeft size={18} />
            {content.home}
          </Link>

          <span className="text-sm font-semibold tracking-wide">
            GRAMSETU
          </span>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-6 py-12 md:py-16">
        <section className="grid lg:grid-cols-[1.3fr_0.7fr] gap-10 items-center">
          <div>
            <p className="text-sm uppercase tracking-[0.2em] text-[#C66B51] font-semibold">
              {content.connectedServices}
            </p>

            <h1 className="text-4xl md:text-5xl lg:text-6xl font-semibold leading-tight mt-5">
              {content.heading}
              <span className="block text-[#7892B5]">
                {content.highlight}
              </span>
            </h1>

            <p className="text-[#202B45]/65 mt-6 max-w-xl leading-relaxed text-base md:text-lg">
              {content.description}
            </p>

            <div className="flex flex-wrap gap-3 mt-8">
              <a
                href="https://www.digilocker.gov.in/"
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 bg-[#202B45] text-white px-6 py-3.5 rounded-xl hover:bg-[#C66B51] transition font-medium"
              >
                {content.open}
                <ExternalLink size={17} />
              </a>

              <Link
                to="/documents"
                className="inline-flex items-center gap-2 border border-[#202B45]/20 px-6 py-3.5 rounded-xl hover:bg-white transition font-medium"
              >
                {content.checklist}
                <ChevronRight size={17} />
              </Link>
            </div>
          </div>

          <div className="bg-white rounded-3xl border border-[#202B45]/10 p-7 md:p-8 shadow-sm">
            <div className="w-14 h-14 rounded-2xl bg-[#7892B5]/15 flex items-center justify-center text-[#7892B5]">
              <Cloud size={29} />
            </div>

            <p className="text-sm text-[#202B45]/50 mt-7">
              {content.connection}
            </p>

            <div className="flex items-center gap-2 mt-2">
              <span className="w-2.5 h-2.5 rounded-full bg-[#C66B51]" />
              <h2 className="text-2xl font-semibold">
                {content.notConnected}
              </h2>
            </div>

            <p className="text-sm text-[#202B45]/60 mt-4 leading-relaxed">
              {content.connectionInfo}
            </p>

            <div className="mt-6 pt-5 border-t border-[#202B45]/10 flex items-start gap-3">
              <LockKeyhole
                size={20}
                className="text-[#789276] shrink-0 mt-0.5"
              />
              <p className="text-xs text-[#202B45]/55 leading-relaxed">
                {content.credentialWarning}
              </p>
            </div>
          </div>
        </section>

        <section className="mt-20">
          <div className="max-w-2xl">
            <p className="text-sm uppercase tracking-widest text-[#C66B51] font-semibold">
              {content.digitalRecords}
            </p>

            <h2 className="text-3xl md:text-4xl font-semibold mt-3">
              {content.documentHeading}
            </h2>

            <p className="text-[#202B45]/60 mt-4 leading-relaxed">
              {content.documentDescription}
            </p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mt-9">
            {documentCategories.map((item) => {
              const Icon = item.icon;
              const category = content.categories[item.key];

              return (
                <div
                  key={item.key}
                  className="bg-white rounded-2xl border border-[#202B45]/10 p-6 hover:-translate-y-1 hover:shadow-md transition duration-300"
                >
                  <div className="w-12 h-12 rounded-xl bg-[#7892B5]/15 text-[#7892B5] flex items-center justify-center">
                    <Icon size={24} />
                  </div>

                  <h3 className="font-semibold text-lg mt-5">
                    {category.title}
                  </h3>

                  <p className="text-sm text-[#202B45]/60 mt-2 leading-relaxed">
                    {category.description}
                  </p>

                  <p className="text-xs text-[#C66B51] mt-4 font-medium">
                    {category.examples}
                  </p>
                </div>
              );
            })}
          </div>
        </section>

        <section className="mt-20 bg-[#202B45] text-white rounded-3xl p-8 md:p-12">
          <p className="text-sm uppercase tracking-widest text-[#D8A18E] font-semibold">
            {content.gettingStarted}
          </p>

          <h2 className="text-3xl md:text-4xl font-semibold mt-3">
            {content.howHeading}
          </h2>

          <p className="text-white/60 mt-4 max-w-2xl leading-relaxed">
            {content.howDescription}
          </p>

          <div className="grid md:grid-cols-3 gap-8 mt-10">
            {steps.map((step, index) => (
              <div key={step}>
                <span className="text-3xl font-semibold text-[#D8A18E]">
                  0{index + 1}
                </span>

                <h3 className="text-xl font-semibold mt-4">
                  {content.steps[step].title}
                </h3>

                <p className="text-sm text-white/60 mt-3 leading-relaxed">
                  {content.steps[step].description}
                </p>
              </div>
            ))}
          </div>

          <a
            href="https://www.digilocker.gov.in/"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 mt-10 bg-[#F4EBDD] text-[#202B45] px-6 py-3 rounded-xl hover:bg-white transition font-medium"
          >
            {content.continue}
            <ArrowUpRight size={17} />
          </a>
        </section>

        <section className="mt-16 grid md:grid-cols-[1fr_auto] gap-6 items-center bg-white border border-[#202B45]/10 rounded-3xl p-7 md:p-9">
          <div className="flex gap-4">
            <div className="w-12 h-12 rounded-xl bg-[#789276]/15 text-[#789276] flex items-center justify-center shrink-0">
              <FolderCheck size={25} />
            </div>

            <div>
              <h2 className="text-xl md:text-2xl font-semibold">
                {content.schemeHeading}
              </h2>

              <p className="text-sm text-[#202B45]/60 mt-2 leading-relaxed max-w-2xl">
                {content.schemeDescription}
              </p>
            </div>
          </div>

          <Link
            to="/documents"
            className="inline-flex items-center justify-center gap-2 bg-[#C66B51] text-white px-5 py-3 rounded-xl hover:bg-[#202B45] transition whitespace-nowrap"
          >
            {content.viewChecklist}
            <ChevronRight size={17} />
          </Link>
        </section>

        <section className="mt-8 flex gap-3 bg-[#7892B5]/10 border border-[#7892B5]/20 rounded-2xl p-5">
          <ShieldCheck size={22} className="shrink-0 text-[#7892B5] mt-0.5" />

          <div>
            <h3 className="font-semibold text-sm">
              {content.privacy}
            </h3>

            <p className="text-sm text-[#202B45]/65 mt-1 leading-relaxed">
              {content.privacyDescription}
            </p>
          </div>
        </section>

        <footer className="mt-14 pt-6 border-t border-[#202B45]/10 flex flex-col sm:flex-row justify-between gap-3 text-xs text-[#202B45]/45">
          <p>GramSetu · {content.tagline}</p>

          <a
            href="https://www.digilocker.gov.in/"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 hover:text-[#C66B51]"
          >
            {content.officialWebsite}
            <ExternalLink size={13} />
          </a>
        </footer>
      </div>
    </main>
  );
}
