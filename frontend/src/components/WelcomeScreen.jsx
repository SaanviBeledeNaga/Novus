import React from 'react';
import { motion } from 'framer-motion';
import { Sparkles, ArrowRight } from 'lucide-react';

const WelcomeScreen = ({ onStart }) => {
  return (
    <div className="welcome-container">
      {/* Simplified Header */}


      <motion.div 
        className="welcome-content"
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
      >

          <h1 className="hero-title">
            Novus <br/>
            <span>Enterprise Knowledge Copilot</span>
          </h1>
          
          <div className="cta-section">
            <button className="cta-btn primary" onClick={onStart}>
              <span>Initialize Copilot</span>
              <ArrowRight size={18} />
            </button>
          </div>
      </motion.div>
    </div>
  );
};

export default WelcomeScreen;
