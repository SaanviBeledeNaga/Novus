import React from 'react';
import { motion } from 'framer-motion';
import { ShieldAlert, ArrowRight } from 'lucide-react';

const EscalationBanner = ({ escalation, onHandover }) => {
  return (
    <motion.div 
      className="escalation-tag"
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
    >
      <ShieldAlert size={16} />
      <div className="escalation-info">
        <div className="escalation-row">
          <span className="escalation-label">Low Confidence Intervention Required</span>
          <span className="tier-badge">{escalation.escalation_tier}</span>
        </div>
        <span className="escalation-reason">{escalation.reason || 'Complex query requiring specialist review.'}</span>
      </div>
      <button 
        className="contact-btn" 
        onClick={(e) => {
          e.stopPropagation();
          e.preventDefault();
          onHandover && onHandover();
        }}
      >
        <span>Connect to Expert</span>
        <ArrowRight size={12} />
      </button>

    </motion.div>
  );
};

export default EscalationBanner;
