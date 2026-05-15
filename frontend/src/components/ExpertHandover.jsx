import React from 'react';
import { motion } from 'framer-motion';
// v2.1 - Removed AnimatePresence to resolve ReferenceError crash
import { ShieldAlert, ArrowLeft, User, Clock, CheckCircle, MessageSquare } from 'lucide-react';

const ExpertHandover = ({ escalation = {}, onBack }) => {
  const [showChat, setShowChat] = React.useState(false);
  const [chatMessages, setChatMessages] = React.useState([
    { role: 'expert', content: 'Specialist joining... One moment.' }
  ]);
  const [inputText, setInputText] = React.useState('');

  const tier = escalation?.escalation_tier || 'Expert';
  const reason = escalation?.reason || 'Complex query requiring specialist review.';
  const contact = escalation?.escalation_contact || 'support@novus.com';
  const refId = escalation?.ticket_id || `NV-${Math.floor(Math.random() * 90000) + 10000}`;

  React.useEffect(() => {
    if (showChat) {
      const timer = setTimeout(() => {
        setChatMessages(prev => [...prev, { role: 'expert', content: `Hello, I'm the ${tier} on call. I'm reviewing your session context now.` }]);
      }, 1500);
      return () => clearTimeout(timer);
    }
  }, [showChat, tier]);

  const handleSend = () => {
    if (!inputText.trim()) return;
    setChatMessages(prev => [...prev, { role: 'user', content: inputText }]);
    setInputText('');
    
    setTimeout(() => {
      setChatMessages(prev => [...prev, { role: 'expert', content: 'Understood. Let me check the logs for your Kubernetes namespace...' }]);
    }, 2000);
  };

  return (
    <div className="expert-page">
      <header className="expert-header">
        <button className="back-btn" onClick={onBack}>
          <ArrowLeft size={20} />
          <span>Return to Chat</span>
        </button>
        <div className="status-pill">
          <div className="pulse-dot"></div>
          Expert Connection Active
        </div>
      </header>

      <main className="expert-content">
        <motion.div 
          className="expert-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="expert-icon-large">
            <ShieldAlert size={48} color="#f59e0b" />
          </div>
          <h1>Expert Escalation</h1>
          <p className="expert-subtitle">Your request has been prioritized for {tier} support.</p>

          <div className="handover-steps">
            <div className="handover-step completed">
              <CheckCircle size={18} className="step-icon" />
              <div className="step-info">
                <h3>Session Context Captured</h3>
                <p>Full conversation and metadata sent to expert.</p>
              </div>
            </div>
            <div className="handover-step active">
              <Clock size={18} className="step-icon" />
              <div className="step-info">
                <h3>Finding Available Specialist</h3>
                <p>Connecting with a {tier} engineer...</p>
              </div>
            </div>
            <div className="handover-step pending">
              <MessageSquare size={18} className="step-icon" />
              <div className="step-info">
                <h3>Live Collaboration</h3>
                <p>Secure channel will open once expert joins.</p>
              </div>
            </div>
          </div>

          <div className="escalation-details">
            <div className="detail-item">
              <span className="detail-label">Reason</span>
              <span className="detail-value">{reason}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Tier</span>
              <span className="detail-value">{tier}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Reference ID</span>
              <span className="detail-value">{refId}</span>
            </div>
          </div>

          <div className="expert-actions">
            <button className="primary-expert-btn" onClick={() => setShowChat(true)}>
              Send Direct Message
            </button>
          </div>
        </motion.div>

        {showChat && (
          <motion.div 
            className="expert-chat-overlay"
            initial={{ opacity: 0, scale: 0.9, y: 50 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
          >
            <div className="chat-header">
              <User size={16} />
              <span>Specialist: {tier} Level</span>
              <button className="close-chat" onClick={() => setShowChat(false)}>×</button>
            </div>
            <div className="chat-body">
              {chatMessages.map((m, i) => (
                <div key={i} className={`chat-msg ${m.role}`}>
                  {m.content}
                </div>
              ))}
            </div>
            <div className="chat-footer">
              <input 
                type="text" 
                placeholder="Type a message..." 
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              />
              <button onClick={handleSend}>Send</button>
            </div>
          </motion.div>
        )}
      </main>
    </div>
  );
};

export default ExpertHandover;
