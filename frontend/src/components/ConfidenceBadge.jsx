import React from 'react';
import { motion } from 'framer-motion';
import { Zap } from 'lucide-react';

const ConfidenceBadge = ({ confidence }) => {
  const percentage = Math.round(confidence * 100);
  const level = confidence >= 0.8 ? 'high' : confidence >= 0.6 ? 'medium' : 'low';
  
  const colors = {
    high: '#10b981',
    medium: '#f59e0b',
    low: '#ef4444'
  };

  return (
    <motion.div 
      className={`confidence-tag ${level}`}
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
    >
      <Zap size={12} />
      <span>{percentage}% Confidence</span>
      
    </motion.div>
  );
};

export default ConfidenceBadge;
