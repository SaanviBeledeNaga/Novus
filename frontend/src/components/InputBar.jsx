import React, { useState, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Send, Paperclip, Mic, Globe } from 'lucide-react';

const InputBar = ({ onSend, onUpload, disabled }) => {
  const [text, setText] = useState('');
  const textareaRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = textareaRef.current.scrollHeight + 'px';
    }
  }, [text]);

  const handleSend = () => {
    if (text.trim() && !disabled) {
      onSend(text); // Remove webSearch parameter
      setText('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file && onUpload) {
      onUpload(file);
      e.target.value = '';
    }
  };

  return (
    <div className="input-wrapper">
      <input 
        type="file" 
        ref={fileInputRef} 
        style={{ display: 'none' }} 
        onChange={handleFileChange}
        accept=".pdf,.md,.txt"
      />
      <button className="input-action-btn" onClick={handleFileClick} disabled={disabled}>
        <Paperclip size={20} />
      </button>

      <textarea
        ref={textareaRef}
        className="chat-textarea"
        placeholder="Ask about docs, tickets, or internal issues..."
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={disabled}
        rows={1}
      />

      <div className="input-right-actions">
        <button 
          className="send-btn" 
          onClick={handleSend}
          disabled={!text.trim() || disabled}
        >
          <Send size={18} />
        </button>
      </div>

    </div>
  );
};

export default InputBar;
