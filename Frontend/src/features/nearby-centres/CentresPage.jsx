
import { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  ArrowLeft,
  MapPin,
  Search,
  Building2,
  Fingerprint,
  Navigation,
  Info,
  ExternalLink,
  LocateFixed,
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';
import { getCentres } from '../../services/api';

const centreTypes = [
  {
    id: 'aadhaar',
    icon: Fingerprint,
    color: '#7892B5',
    searchTerm: 'Aadhaar Seva Kendra',
  },
  {
    id: 'csc',
    icon: Building2,
    color: '#C66B51',
    searchTerm: 'Common Service Centre CSC',
  },
];

const translations = {
  en: {
    home: 'Home',
    eyebrow: 'Nearby Assistance',
    heading: 'Find assistance closer to you.',
    description:
      'Discover nearby service centres where you can get assistance with government services, identity services and documentation.',
    searchHeading: 'Where are you looking?',
    searchDescription: 'Enter your village, town, district or PIN code.',
    placeholder: 'Example: Dhule, Maharashtra or 424001',
    locationLabel: 'Enter your location',
    searchButton: 'Search centres',
    nearMe: 'Use my current location',
    locating: 'Requesting live location...',
    locReady: (acc) => `Using live laptop location${acc ? ` (±${Math.round(acc)}m)` : ''}.`,
    locDenied: 'Location permission denied. Please allow Location in your browser address bar, or type your city (e.g. Chhatrapati Sambhajinagar).',
    locUnavailable: 'Could not detect live location on this device. Please type your city or PIN code above.',
    locUnsupported: 'Geolocation is not supported by this browser. Please type your city or PIN code above.',
    openLiveMaps: 'Open on Google Maps',
    clearLive: 'Clear',
    filterHeading: 'Filter by service',
    filters: {
      all: 'All services',
      aadhaar: 'Aadhaar Seva Kendra',
      csc: 'CSC',
    },
    sectionEyebrow: 'Find local assistance',
    sectionHeading: 'Explore service centres',
    centres: {
      aadhaar: {
        title: 'Aadhaar Seva Kendras',
        description:
          'Find authorised centres for Aadhaar enrolment, updates and related services.',
        label: 'Identity Services',
        button: 'Find this centre',
      },
      csc: {
        title: 'Common Service Centres',
        description:
          'Find CSCs offering assisted access to digital and government services.',
        label: 'Citizen Services',
        button: 'Find this centre',
      },
    },
    notice:
      'Map results are provided by Google Maps. Confirm that a centre is authorised, check its available services and operating hours, and verify the details before visiting.',
  },

  mr: {
    home: 'मुख्यपृष्ठ',
    eyebrow: 'जवळील सहाय्य सेवा',
    heading: 'तुमच्या जवळील मदत केंद्र शोधा.',
    description:
      'सरकारी सेवा, ओळख सेवा आणि कागदपत्रांसाठी मदत मिळवता येणारी जवळील सेवा केंद्रे शोधा.',
    searchHeading: 'तुम्हाला कुठे शोधायचे आहे?',
    searchDescription: 'तुमचे गाव, शहर, जिल्हा किंवा पिन कोड टाका.',
    placeholder: 'उदा. धुळे, महाराष्ट्र किंवा 424001',
    locationLabel: 'तुमचे ठिकाण टाका',
    searchButton: 'केंद्रे शोधा',
    nearMe: 'माझे सध्याचे स्थान वापरा',
    locating: 'सध्याचे स्थान शोधत आहे...',
    locReady: (acc) => `थेट स्थान मिळाले${acc ? ` (±${Math.round(acc)}m)` : ''}.`,
    locDenied: 'लोकेशन परवानगी नाकारली गेली. कृपया ब्राउझरमध्ये परवानगी द्या किंवा शहर टाइप करा (उदा. छत्रपती संभाजीनगर).',
    locUnavailable: 'सध्याचे स्थान मिळाले नाही. कृपया वर शहर किंवा पिन कोड टाइप करा.',
    locUnsupported: 'या ब्राउझरमध्ये लोकेशन उपलब्ध नाही. कृपया शहर टाइप करा.',
    openLiveMaps: 'Google Maps वर उघडा',
    clearLive: 'हटवा',
    filterHeading: 'सेवेनुसार निवडा',
    filters: {
      all: 'सर्व सेवा',
      aadhaar: 'आधार सेवा केंद्र',
      csc: 'सीएससी',
    },
    sectionEyebrow: 'स्थानिक सहाय्य शोधा',
    sectionHeading: 'सेवा केंद्रे पाहा',
    centres: {
      aadhaar: {
        title: 'आधार सेवा केंद्रे',
        description:
          'आधार नोंदणी, अद्ययावत करणे आणि संबंधित सेवांसाठी अधिकृत केंद्रे शोधा.',
        label: 'ओळख सेवा',
        button: 'हे केंद्र शोधा',
      },
      csc: {
        title: 'सामान्य सेवा केंद्रे',
        description:
          'डिजिटल आणि सरकारी सेवांसाठी सहाय्य देणारी CSC केंद्रे शोधा.',
        label: 'नागरिक सेवा',
        button: 'हे केंद्र शोधा',
      },
    },
    notice:
      'नकाशावरील माहिती Google Maps द्वारे दिली जाते. भेट देण्यापूर्वी केंद्र अधिकृत आहे का, उपलब्ध सेवा आणि कामकाजाच्या वेळा तपासा.',
  },

  hi: {
    home: 'होम',
    eyebrow: 'आस-पास सहायता',
    heading: 'अपने नज़दीक सहायता केंद्र खोजें।',
    description:
      'सरकारी सेवाओं, पहचान सेवाओं और दस्तावेज़ों के लिए सहायता प्राप्त करने हेतु आस-पास के सेवा केंद्र खोजें।',
    searchHeading: 'आप कहाँ खोज रहे हैं?',
    searchDescription: 'अपने गाँव, शहर, जिले या PIN कोड दर्ज करें।',
    placeholder: 'उदाहरण: धुले, महाराष्ट्र या 424001',
    locationLabel: 'अपना स्थान दर्ज करें',
    searchButton: 'केंद्र खोजें',
    nearMe: 'मेरा वर्तमान स्थान उपयोग करें',
    locating: 'वर्तमान स्थान खोजा जा रहा है...',
    locReady: (acc) => `लाइव स्थान मिल गया${acc ? ` (±${Math.round(acc)}m)` : ''}.`,
    locDenied: 'लोकेशन अनुमति अस्वीकार की गई। ब्राउज़र एड्रेस बार में अनुमति दें या शहर लिखें (उदा. छत्रपति संभाजीनगर)।',
    locUnavailable: 'वर्तमान स्थान नहीं मिल सका। कृपया ऊपर अपना शहर या PIN कोड लिखें।',
    locUnsupported: 'इस ब्राउज़र में लोकेशन समर्थित नहीं है। कृपया शहर लिखें।',
    openLiveMaps: 'Google Maps पर खोलें',
    clearLive: 'हटाएँ',
    filterHeading: 'सेवा के अनुसार फ़िल्टर करें',
    filters: {
      all: 'सभी सेवाएँ',
      aadhaar: 'आधार सेवा केंद्र',
      csc: 'सीएससी',
    },
    sectionEyebrow: 'स्थानीय सहायता खोजें',
    sectionHeading: 'सेवा केंद्र देखें',
    centres: {
      aadhaar: {
        title: 'आधार सेवा केंद्र',
        description:
          'आधार नामांकन, अपडेट और संबंधित सेवाओं के लिए अधिकृत केंद्र खोजें।',
        label: 'पहचान सेवाएँ',
        button: 'यह केंद्र खोजें',
      },
      csc: {
        title: 'सामान्य सेवा केंद्र',
        description:
          'डिजिटल और सरकारी सेवाओं में सहायता देने वाले CSC केंद्र खोजें।',
        label: 'नागरिक सेवाएँ',
        button: 'यह केंद्र खोजें',
      },
    },
    notice:
      'मानचित्र के परिणाम Google Maps द्वारा दिए जाते हैं। जाने से पहले केंद्र की अधिकृत स्थिति, उपलब्ध सेवाओं और कामकाज के समय की पुष्टि करें।',
  },
};

export default function CentresPage() {
  const pageLocation = useLocation();
  const { language } = useLanguage();

  const content = translations[language] || translations.en;

  const initialType = pageLocation.state?.centreType || 'all';

  const [location, setLocation] = useState('');
  const [selectedType, setSelectedType] = useState(initialType);
  const [liveCoords, setLiveCoords] = useState(null);
  const [locating, setLocating] = useState(false);
  const [locError, setLocError] = useState('');

  const filteredCentres = centreTypes.filter((centre) => {
    return selectedType === 'all' || centre.id === selectedType;
  });

  const [serverCentres, setServerCentres] = useState([]);

  useEffect(() => {
    let active = true;
    const trimmed = location.trim();
    const params = trimmed ? { search: trimmed } : {};
    getCentres(params)
      .then((res) => {
        if (active) setServerCentres(res.centres || []);
      })
      .catch(() => {
        if (active) setServerCentres([]);
      });
    return () => {
      active = false;
    };
  }, [location]);

  function buildMapsUrl(searchTerm, coordsOverride = null) {
    const trimmed = location.trim();
    if (trimmed) {
      return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${searchTerm} near ${trimmed}`)}`;
    }
    const coords = coordsOverride || liveCoords;
    if (coords) {
      return `https://www.google.com/maps/search/${encodeURIComponent(searchTerm)}/@${coords.lat},${coords.lng},14z`;
    }
    return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${searchTerm} near me`)}`;
  }

  function requestFreshLocation(onSuccessTerm = null) {
    setLocError('');
    if (!navigator.geolocation) {
      setLocError(content.locUnsupported);
      return;
    }
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const coords = {
          lat: Number(pos.coords.latitude.toFixed(6)),
          lng: Number(pos.coords.longitude.toFixed(6)),
          accuracy: pos.coords.accuracy,
        };
        setLiveCoords(coords);
        setLocation('');
        setLocating(false);
        if (onSuccessTerm) {
          window.open(buildMapsUrl(onSuccessTerm, coords), '_blank', 'noopener,noreferrer');
        }
      },
      (err) => {
        setLocating(false);
        if (err?.code === 1) {
          setLocError(content.locDenied);
        } else {
          setLocError(content.locUnavailable);
        }
      },
      {
        enableHighAccuracy: true,
        timeout: 12000,
        maximumAge: 0, // Never reuse a stale cached location from days ago
      }
    );
  }

  function openMapSearch(searchTerm) {
    if (!location.trim() && !liveCoords) {
      requestFreshLocation(searchTerm);
      return;
    }
    window.open(buildMapsUrl(searchTerm), '_blank', 'noopener,noreferrer');
  }

  function searchAllCentres() {
    const query = 'Aadhaar Seva Kendra OR Common Service Centre';
    if (!location.trim() && !liveCoords) {
      requestFreshLocation(query);
      return;
    }
    window.open(buildMapsUrl(query), '_blank', 'noopener,noreferrer');
  }

  return (
    <main className="min-h-screen bg-[#F4EBDD] text-[#202B45]">
      <header className="border-b border-[#202B45]/10 px-6 py-5">
        <div className="mx-auto max-w-6xl">
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-sm text-[#202B45]/60 hover:text-[#C66B51]"
          >
            <ArrowLeft size={18} />
            {content.home}
          </Link>
        </div>
      </header>

      <section className="mx-auto max-w-6xl px-6 py-14">
        <div className="flex items-center gap-3 text-[#C66B51]">
          <MapPin size={21} />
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

        <section className="mt-10 rounded-3xl border border-[#202B45]/10 bg-white p-6 md:p-8">
          <h2 className="text-xl font-semibold">
            {content.searchHeading}
          </h2>

          <p className="mt-2 text-sm text-[#202B45]/55">
            {content.searchDescription}
          </p>

          <div className="mt-5 flex flex-col gap-3 md:flex-row">
            <div className="flex flex-1 items-center gap-3 rounded-2xl bg-[#F4EBDD] px-4 py-4">
              <MapPin size={20} className="shrink-0 text-[#C66B51]" />

              <input
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') searchAllCentres();
                }}
                placeholder={content.placeholder}
                className="w-full bg-transparent text-sm outline-none"
                aria-label={content.locationLabel}
              />
            </div>

            <button
              type="button"
              onClick={searchAllCentres}
              className="flex items-center justify-center gap-2 rounded-2xl bg-[#202B45] px-6 py-4 font-semibold text-white transition hover:bg-[#C66B51]"
            >
              <Search size={18} />
              {content.searchButton}
            </button>
          </div>

          <div className="mt-4 flex flex-wrap items-center gap-3">
            <button
              type="button"
              disabled={locating}
              onClick={() => requestFreshLocation(null)}
              className="inline-flex items-center gap-2 text-sm font-medium text-[#7892B5] hover:text-[#C66B51] disabled:opacity-50"
            >
              <LocateFixed size={17} className={locating ? 'animate-pulse text-[#C66B51]' : ''} />
              {locating ? content.locating : content.nearMe}
            </button>

            {liveCoords && (
              <span className="inline-flex items-center gap-2 rounded-full bg-[#789276]/15 px-3 py-1 text-xs font-medium text-[#789276]">
                {content.locReady(liveCoords.accuracy)}
                <a
                  href={buildMapsUrl('Aadhaar Seva Kendra')}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="underline font-semibold text-[#202B45]"
                >
                  {content.openLiveMaps}
                </a>
                <button
                  type="button"
                  onClick={() => setLiveCoords(null)}
                  className="text-[#202B45]/50 hover:text-[#C66B51]"
                >
                  × {content.clearLive}
                </button>
              </span>
            )}
          </div>

          {locError && (
            <p className="mt-3 rounded-xl border border-[#C66B51]/30 bg-[#C66B51]/10 px-4 py-2.5 text-xs text-[#202B45]">
              {locError}
            </p>
          )}

          <div className="mt-7">
            <p className="mb-3 text-sm font-semibold">
              {content.filterHeading}
            </p>

            <div className="flex flex-wrap gap-3">
              {[
                { value: 'all', label: content.filters.all },
                { value: 'aadhaar', label: content.filters.aadhaar },
                { value: 'csc', label: content.filters.csc },
              ].map((filter) => (
                <button
                  key={filter.value}
                  type="button"
                  onClick={() => setSelectedType(filter.value)}
                  className={`rounded-full border px-4 py-2 text-sm transition ${
                    selectedType === filter.value
                      ? 'border-[#202B45] bg-[#202B45] text-white'
                      : 'border-[#202B45]/15 hover:bg-[#F4EBDD]'
                  }`}
                >
                  {filter.label}
                </button>
              ))}
            </div>
          </div>
        </section>

        <section className="mt-12">
          <div>
            <p className="text-sm font-semibold uppercase tracking-widest text-[#C66B51]">
              {content.sectionEyebrow}
            </p>

            <h2 className="mt-2 text-2xl font-semibold">
              {content.sectionHeading}
            </h2>
          </div>

          <div className="mt-7 grid gap-6 md:grid-cols-2">
            {filteredCentres.map((centre) => {
              const Icon = centre.icon;
              const details = content.centres[centre.id];

              return (
                <article
                  key={centre.id}
                  className="rounded-3xl border border-[#202B45]/10 bg-white/85 p-7 transition hover:border-[#C66B51]/40"
                >
                  <div
                    className="flex h-12 w-12 items-center justify-center rounded-2xl"
                    style={{
                      backgroundColor: `${centre.color}20`,
                      color: centre.color,
                    }}
                  >
                    <Icon size={24} />
                  </div>

                  <p className="mt-7 text-xs font-semibold uppercase tracking-widest text-[#C66B51]">
                    {details.label}
                  </p>

                  <h3 className="mt-2 text-xl font-semibold">
                    {details.title}
                  </h3>

                  <p className="mt-3 text-sm leading-relaxed text-[#202B45]/60">
                    {details.description}
                  </p>

                  <button
                    type="button"
                    onClick={() => openMapSearch(centre.searchTerm)}
                    className="mt-7 inline-flex items-center gap-2 rounded-xl bg-[#202B45] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#C66B51]"
                  >
                    <Navigation size={17} />
                    {details.button}
                    <ExternalLink size={15} />
                  </button>
                </article>
              );
            })}
          </div>
        </section>

        {serverCentres.length > 0 && (
          <section className="mt-12">
            <div className="grid gap-5 md:grid-cols-2">
              {serverCentres.map((centre) => (
                <article
                  key={centre.location_id}
                  className="rounded-3xl border border-[#202B45]/10 bg-white/85 p-6"
                >
                  <p className="text-xs font-semibold uppercase tracking-widest text-[#C66B51]">
                    {centre.location_type}
                  </p>
                  <h3 className="mt-2 text-lg font-semibold">{centre.location_name}</h3>
                  <p className="mt-2 text-sm text-[#202B45]/60">{centre.address}</p>
                  <p className="mt-1 text-xs text-[#202B45]/50">
                    {centre.district}, {centre.state} {centre.pincode || ''}
                  </p>
                </article>
              ))}
            </div>
          </section>
        )}

        <div className="mt-10 flex items-start gap-3 rounded-2xl border border-[#7892B5]/20 bg-[#7892B5]/10 p-5">
          <Info size={21} className="mt-0.5 shrink-0 text-[#7892B5]" />

          <p className="text-sm leading-relaxed text-[#202B45]/70">
            {content.notice}
          </p>
        </div>
      </section>
    </main>
  );
}
