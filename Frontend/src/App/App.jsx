
import { useEffect, useState } from 'react';
import { RouterProvider } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';

import router from './router';
import SplashScreen from '../components/common/SplashScreen';
import { LanguageProvider } from '../context/LanguageContext';

export default function App() {
  const [showSplash, setShowSplash] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setShowSplash(false);
    }, 2600);

    return () => clearTimeout(timer);
  }, []);

  return (
    <LanguageProvider>
      <RouterProvider router={router} />

      <AnimatePresence>
        {showSplash && <SplashScreen key="gramsetu-splash" />}
      </AnimatePresence>
    </LanguageProvider>
  );
}
