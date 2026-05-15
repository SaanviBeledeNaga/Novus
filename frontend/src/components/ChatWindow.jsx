import React, { useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import MessageBubble from './MessageBubble';
import { Sparkles, Globe, Cpu, Zap, Shield, Database } from 'lucide-react';

const ChatWindow = ({ messages, isTyping, onOptionClick, onExpertHandover }) => {
  const scrollRef = useRef(null);

  // Auto-scroll logic (optional when physics is enabled, but good for UX)
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTo({
        top: scrollRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, [messages, isTyping]);

  if (messages.length === 0) {
    return (
      <div className="physics-container" ref={scrollRef}>
        <motion.div 
          className="welcome-center"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="welcome-logo">
            <Sparkles size={48} color="#818cf8" />
          </div>
          <h1 className="welcome-title">How can I help you today?</h1>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="physics-container" ref={scrollRef}>
      <AnimatePresence>
        {messages.map((msg) => (
          <motion.div
            key={msg.id}
            initial={{ 
              opacity: 0, 
              y: 20
            }}
            animate={{ 
              opacity: 1, 
              y: 0
            }}
            transition={{ duration: 0.3 }}
            className="gravity-item"
          >
            <MessageBubble 
              message={msg} 
              onOptionClick={onOptionClick} 
              onExpertHandover={onExpertHandover}
            />
          </motion.div>
        ))}
      </AnimatePresence>

      {isTyping && (
        <motion.div className="typing-indicator-wrapper">
          <div className="t-dot" />
          <div className="t-dot" />
          <div className="t-dot" />
        </motion.div>
      )}

    </div>
  );
};

export default ChatWindow;
