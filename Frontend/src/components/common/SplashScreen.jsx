
import { motion } from 'framer-motion';

export default function SplashScreen() {
  return (
    <motion.main
      className="fixed inset-0 z-[9999] bg-[#202B45] flex flex-col items-center justify-center text-[#F4EBDD]"
      initial={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.7 }}
    >
      <motion.div
        initial={{ opacity: 0, scale: 0.5, rotate: -15 }}
        animate={{ opacity: 1, scale: 1, rotate: 0 }}
        transition={{ duration: 0.8, ease: 'easeOut' }}
        className="w-20 h-20 rounded-2xl bg-[#F4EBDD] text-[#202B45] flex items-center justify-center text-4xl font-bold"
      >
        <img
          src="/gramsetu-logo.svg"
          alt="GramSetu Logo"
          className="w-full h-full object-contain"
        />
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4, duration: 0.7 }}
        className="text-4xl font-semibold mt-6"
      >
        GramSetu<span className="text-[#C66B51]">.</span>
      </motion.h1>

      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.8, duration: 0.7 }}
        className="text-xs tracking-[0.25em] text-[#F4EBDD]/60 mt-3 uppercase"
      >
        Bridging people with possibilities
      </motion.p>

      <div className="w-32 h-1 bg-white/15 rounded-full mt-12 overflow-hidden">
        <motion.div
          className="h-full bg-[#C66B51] rounded-full"
          initial={{ width: '0%' }}
          animate={{ width: '100%' }}
          transition={{ duration: 1.8, ease: 'easeInOut' }}
        />
      </div>
    </motion.main>
  );
}
