import React from 'react';
import { 
  Sparkles, 
  Plus, 
  Settings,
  History,
  Info,
  Edit2,
  Trash2,
  ChevronDown
} from 'lucide-react';
import { motion } from 'framer-motion';

const Sidebar = ({ sessions, currentSession, onSelectSession, onNewChat, onDeleteSession, onRenameSession, onOpenSettings, onOpenHelp }) => {
  const [showArch, setShowArch] = React.useState(false);

  return (
    <nav className="novus-sidebar">


      <button className="new-chat-btn" onClick={onNewChat}>
        <Plus size={18} />
        <span>New Chat</span>
      </button>

      <div className="sidebar-nav">
        <div className="nav-label">Recent History</div>
        {sessions.map((s) => (
          <div 
            key={s.id} 
            className={`nav-item ${s.id === currentSession ? 'active' : ''}`}
            onClick={() => onSelectSession(s.id)}
          >
            <History size={16} />
            <span className="nav-text">{s.title}</span>
            <div className="nav-actions">
              <button onClick={(e) => { e.stopPropagation(); onRenameSession(s.id); }}>
                <Edit2 size={12} />
              </button>
              <button onClick={(e) => { e.stopPropagation(); onDeleteSession(s.id); }}>
                <Trash2 size={12} />
              </button>
            </div>
          </div>
        ))}
      </div>

      <div className="how-it-works">
        <button className="arch-toggle" onClick={() => setShowArch(!showArch)}>
          <Info size={14} />
          <span>How it works</span>
          <ChevronDown size={14} style={{ transform: showArch ? 'rotate(180deg)' : 'none', transition: 'transform 0.3s' }} />
        </button>
        
        {showArch && (
          <motion.div 
            className="info-card"
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
          >
            <p>1. Retrieves relevant documents</p>
            <p>2. Searches past tickets</p>
            <p>3. Generates grounded answer</p>
            <p>4. Provides citations</p>
          </motion.div>
        )}
      </div>

      <div className="sidebar-footer">
        <div className="nav-item" onClick={onOpenSettings}>
          <Settings size={18} />
          <span>Settings</span>
        </div>
        <div className="nav-item" onClick={onOpenHelp}>
          <Info size={18} />
          <span>Help</span>
        </div>
      </div>

    </nav>
  );
};

export default Sidebar;
