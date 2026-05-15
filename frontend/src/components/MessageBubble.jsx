import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Sparkles, User, Info, FileText, Brain, ChevronDown, CheckCircle2 } from 'lucide-react';
import SourceCard from './SourceCard';
import EscalationBanner from './EscalationBanner';

const MessageBubble = ({ message, onOptionClick, onExpertHandover }) => {
  const isUser = message.role === 'user';
  const [showReasoning, setShowReasoning] = React.useState(false);

  const hasReasoning = !isUser && (message.thought || message.steps?.length > 0);

  return (
    <div className={`msg-bubble ${isUser ? 'user' : 'bot'}`}>
      {!isUser && (
        <div className="msg-header">
          <div style={{ width: '18px', height: '18px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <img src="/logo.png" alt="Novus" style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
          </div>
          <span className="msg-label">Novus Assistant</span>
          {hasReasoning && (
            <button 
              className={`reasoning-toggle ${showReasoning ? 'active' : ''}`}
              onClick={() => setShowReasoning(!showReasoning)}
            >
              <Brain size={12} />
              <span>Reasoning</span>
              <ChevronDown size={12} className="chevron" />
            </button>
          )}
        </div>
      )}

      {hasReasoning && showReasoning && (
        <div className="reasoning-box">
          <div className="thought-text">{message.thought}</div>
          {message.steps?.length > 0 && (
            <div className="steps-list">
              {message.steps.map((step, idx) => (
                <div key={idx} className="step-item">
                  <CheckCircle2 size={12} color="#10b981" />
                  <span>{step}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
      
      <div className="msg-content">
        <div className="msg-sub-label">{isUser ? 'Query:' : 'Answer:'}</div>
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {message.content}
        </ReactMarkdown>
      </div>

      {!isUser && (
        <div className="msg-footer">
          {message.citations?.length > 0 && (
            <div className="sources-wrapper">
              <div className="msg-sub-label">Sources:</div>
              <div className="sources-list">
                {message.citations.map((c, i) => (
                  <SourceCard key={i} citation={c} />
                ))}
              </div>
            </div>
          )}
          {message.confidence !== undefined && (
            <div className="confidence-chip">
              <Info size={12} />
              <span>{Math.round(message.confidence * 100)}% Match</span>
            </div>
          )}
          {message.escalation?.escalate && (
            <div className="escalation-wrapper">
              <EscalationBanner 
                escalation={message.escalation} 
                onHandover={() => onExpertHandover && onExpertHandover(message.escalation)}
              />
            </div>
          )}
          {message.needs_clarification && message.clarification_options?.length > 0 && (
            <div className="clarification-wrapper">
              {message.clarification_options.map((opt, i) => (
                <button 
                  key={i} 
                  className="clarification-btn"
                  onClick={() => onOptionClick && onOptionClick(opt)}
                >
                  {opt}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

    </div>
  );
};

export default MessageBubble;
