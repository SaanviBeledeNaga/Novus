import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Plus, 
  MessageSquare, 
  Send, 
  Search, 
  Database, 
  Settings,
  Sparkles,
  Zap,
  Globe,
  Shield
} from 'lucide-react';
import Sidebar from './components/Sidebar';
import ChatWindow from './components/ChatWindow';
import InputBar from './components/InputBar';
import WelcomeScreen from './components/WelcomeScreen';
import ExpertHandover from './components/ExpertHandover';
import GlowBackground from './components/GlowBackground';
import { sendQuery, fetchHealth, uploadFile } from './utils/api';

const App = () => {
  const [sessions, setSessions] = useState(() => {
    try {
      const saved = localStorage.getItem('novus_sessions');
      return saved ? JSON.parse(saved) : [{ id: 'session-1', title: 'New Chat', timestamp: new Date() }];
    } catch (e) {
      console.error("Failed to parse sessions from localStorage:", e);
      return [{ id: 'session-1', title: 'New Chat', timestamp: new Date() }];
    }
  });
  const [currentSession, setCurrentSession] = useState(() => {
    return localStorage.getItem('novus_current_session') || 'session-1';
  });
  const [messages, setMessages] = useState(() => {
    try {
      const saved = localStorage.getItem(`novus_messages_${currentSession}`);
      return saved ? JSON.parse(saved) : [];
    } catch (e) {
      console.error("Failed to parse messages from localStorage:", e);
      return [];
    }
  });
  const [isTyping, setIsTyping] = useState(false);
  const [health, setHealth] = useState({ status: 'offline' });
  const [hasStarted, setHasStarted] = useState(false);
  const [isInitializing, setIsInitializing] = useState(false);
  const [loadingMessage, setLoadingMessage] = useState('');
  const [activeExpertSession, setActiveExpertSession] = useState(null);
  const [showSettings, setShowSettings] = useState(false);
  const [showHelp, setShowHelp] = useState(false);

  // Persistence Hooks
  useEffect(() => {
    localStorage.setItem('novus_sessions', JSON.stringify(sessions));
  }, [sessions]);

  useEffect(() => {
    if (currentSession) {
      localStorage.setItem('novus_current_session', currentSession);
      try {
        const savedMsgs = localStorage.getItem(`novus_messages_${currentSession}`);
        setMessages(savedMsgs ? JSON.parse(savedMsgs) : []);
      } catch (e) {
        console.error("Failed to parse messages from localStorage in effect:", e);
        setMessages([]);
      }
    } else {
      localStorage.removeItem('novus_current_session');
      setMessages([]);
    }
  }, [currentSession]);

  useEffect(() => {
    if (currentSession) {
      localStorage.setItem(`novus_messages_${currentSession}`, JSON.stringify(messages));
    }
  }, [messages, currentSession]);

  useEffect(() => {
    fetchHealth().then(setHealth).catch(() => setHealth({ status: 'error' }));
  }, []);

  const handleSendMessage = async (text, webSearch = false) => {
    let activeId = currentSession;
    
    if (!activeId) {
      activeId = `session-${Date.now()}`;
      const newSession = { id: activeId, title: 'New Chat', timestamp: new Date() };
      setSessions([newSession]);
      setCurrentSession(activeId);
    }

    const userMsg = { 
      id: `u-${Date.now()}`, 
      role: 'user', 
      content: text,
      isWeb: webSearch
    };
    setMessages(prev => [...prev, userMsg]);
    setIsTyping(true);



    try {
      const response = await sendQuery({ 
        query: text, 
        sessionId: activeId,
        webSearch: webSearch 
      });

      if (response.suggested_title) {
        setSessions(prev => prev.map(s => 
          (s.id === currentSession && s.title === 'New Chat') 
            ? { ...s, title: response.suggested_title } 
            : s
        ));
      }

      setIsTyping(false); // Clear dots BEFORE adding the bubble

      setMessages(prev => [...prev, {
        id: `b-${Date.now()}`,
        role: 'bot',
        content: response.answer,
        thought: response.thought,
        steps: response.steps,
        confidence: response.confidence,
        citations: response.citations,
        escalation: response.escalation,
        needs_clarification: response.needs_clarification,
        clarification_options: response.clarification_options
      }]);
    } catch (error) {
      setIsTyping(false);
      setMessages(prev => [...prev, {
        id: `e-${Date.now()}`,
        role: 'bot',
        content: `Connection Error: ${error.message}`,
        isError: true
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleFileUpload = async (file) => {
    setIsTyping(true);
    const loadingMsgId = `l-${Date.now()}`;
    setMessages(prev => [...prev, {
      id: loadingMsgId,
      role: 'bot',
      content: `### 📂 Ingesting Knowledge...\nReading \`${file.name}\`. This will be added to my enterprise intelligence layer.`,
    }]);

    try {
      const result = await uploadFile(file);
      
      setMessages(prev => prev.map(m => m.id === loadingMsgId ? {
        ...m,
        content: `### ✅ Ingestion Complete!\nI have indexed \`${file.name}\` (${result.chunks_added} chunks).\n\n---\n\n### 📝 Document Summary\n${result.summary}`,
      } : m));
    } catch (error) {
      setMessages(prev => prev.map(m => m.id === loadingMsgId ? {
        ...m,
        content: `### ❌ Ingestion Failed\nCould not process \`${file.name}\`. Error: ${error.message}`,
        isError: true
      } : m));
    } finally {
      setIsTyping(false);
    }
  };

  const handleDeleteSession = (id) => {
    const updated = sessions.filter(s => s.id !== id);
    setSessions(updated);
    if (currentSession === id && updated.length > 0) {
      setCurrentSession(updated[0].id);
    } else if (updated.length === 0) {
      setCurrentSession(null);
      setMessages([]);
    }
  };

  const handleRenameSession = (id) => {
    const newName = prompt("Enter new chat title:");
    if (newName) {
      setSessions(prev => prev.map(s => s.id === id ? { ...s, title: newName } : s));
    }
  };

  const handleNewChat = () => {
    const id = `session-${Date.now()}`;
    setSessions([{ id, title: 'New Chat', timestamp: new Date() }, ...sessions]);
    setCurrentSession(id);
    setMessages([]);
  };

  return (
    <>
      <GlowBackground />
      <AnimatePresence mode="wait">
        {!hasStarted ? (
          <motion.div
            key="welcome-wrapper"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5 }}
            className="welcome-container"
          >
            <WelcomeScreen onStart={async () => {
              setIsInitializing(true);
              const steps = [
                "Initializing knowledge engine...",
                "Connecting to enterprise data...",
                "Mounting vector stores...",
                "Securing neural pathways...",
                "Novus is ready."
              ];
              for (const step of steps) {
                setLoadingMessage(step);
                await new Promise(r => setTimeout(r, 400)); // Faster snappy initialization
              }
              setIsInitializing(false);
              setHasStarted(true);
              if (sessions.length === 0) handleNewChat();
            }} />
          </motion.div>
        ) : isInitializing ? (
          <motion.div
            key="initializing"
            className="initializing-container"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <div className="loader-wrapper">
              <Sparkles className="loader-icon spin" size={64} color="#818cf8" />
              <div className="loader-text">{loadingMessage}</div>
              <div className="loader-bar">
                <motion.div 
                  className="loader-progress"
                  initial={{ width: 0 }}
                  animate={{ width: '100%' }}
                  transition={{ duration: 4, ease: "linear" }}
                />
              </div>
            </div>
          </motion.div>
        ) : activeExpertSession ? (
          <motion.div
            key="expert-handover"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="expert-page-wrapper"
          >
            <ExpertHandover 
              escalation={activeExpertSession} 
              onBack={() => setActiveExpertSession(null)} 
            />
          </motion.div>
        ) : (
          <motion.div 
            key="app"
            className="novus-app"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5 }}
          >
          {/* Sidebar */}
          <Sidebar 
            sessions={sessions} 
            currentSession={currentSession} 
            onSelectSession={setCurrentSession}
            onNewChat={handleNewChat}
            onDeleteSession={handleDeleteSession}
            onRenameSession={handleRenameSession}
            onOpenSettings={() => setShowSettings(true)}
            onOpenHelp={() => setShowHelp(true)}
          />

          <main className="chat-main">
            {/* Anti-Gravity Physics Container */}
            <ChatWindow 
              messages={messages} 
              isTyping={isTyping} 
              onOptionClick={(opt) => {
                const steeringText = opt === 'Search the Web' ? `Search the web for: ${messages[messages.length-2].content}` : messages[messages.length-2].content;
                handleSendMessage(steeringText);
              }}
              onExpertHandover={setActiveExpertSession}
            />

            {/* GPT Style Input Bar */}
            <div className="input-area">
              <InputBar 
                onSend={handleSendMessage} 
                onUpload={handleFileUpload}
                disabled={isTyping} 
              />
              
              {messages.length === 0 && (
                <div className="suggestion-footer">
                  <p className="suggestion-label">Try asking:</p>
                  <div className="suggestion-grid">
                    {[
                      "Why is my Kubernetes pod restarting?",
                      "VPN not connecting issue fix",
                      "How to deploy Docker container?",
                    ].map((text, i) => (
                      <button key={i} className="suggestion-chip" onClick={() => handleSendMessage(text)}>
                        {text}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              <div className="system-badges">
                <span>AI Grounded</span>
                <span className="dot">•</span>
                <span>Source Citations</span>
                <span className="dot">•</span>
                <span>Ticket Intelligence</span>
              </div>
            </div>
          </main>

          {/* Settings Modal */}
          {showSettings && (
            <div className="modal-overlay" onClick={() => setShowSettings(false)} style={{ display: 'flex' }}>
              <motion.div 
                className="modal-content"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 20 }}
                onClick={(e) => e.stopPropagation()}
                style={{ background: 'white', color: '#0f172a' }}
              >
                <h2>Settings</h2>
                <div className="setting-row">
                  <div>
                    <label>AI Model</label>
                    <p>Using Groq llama-3.3-70b</p>
                  </div>
                  <div className="status-badge">Active</div>
                </div>
                <div className="setting-row">
                  <div>
                    <label>Enterprise Privacy</label>
                    <p>All data is encrypted and local</p>
                  </div>
                  <Shield size={16} color="#10b981" />
                </div>
                <button className="modal-close" onClick={() => setShowSettings(false)}>Close</button>
              </motion.div>
            </div>
          )}

          {/* Help Modal */}
          {showHelp && (
            <div className="modal-overlay" onClick={() => setShowHelp(false)} style={{ display: 'flex' }}>
              <motion.div 
                className="modal-content"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 20 }}
                onClick={(e) => e.stopPropagation()}
                style={{ background: 'white', color: '#0f172a' }}
              >
                <h2>Help & Guides</h2>
                <div className="help-section">
                  <h3>How to use Novus</h3>
                  <p>1. Type any enterprise question.</p>
                  <p>2. Click 'Reasoning' to see AI thinking.</p>
                  <p>3. Use citations to verify sources.</p>
                </div>
                <button className="modal-close" onClick={() => setShowHelp(false)}>Got it</button>
              </motion.div>
            </div>
          )}
        </motion.div>
      )}
    </AnimatePresence>
  </>
  );
};

export default App;
