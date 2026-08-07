import React, { useState, useRef, useEffect } from 'react';
import { HeartHandshake, User, Send, Trash2, Copy, Check, MessageSquare } from 'lucide-react';

export default function Chatbot({ messages, onSendMessage, isAsking, onClearChat }) {
  const [inputQuery, setInputQuery] = useState('');
  const [copiedIndex, setCopiedIndex] = useState(null);
  const messagesEndRef = useRef(null);

  const patientQuestions = [
    'Explain my diagnosis in simple terms',
    'How much do I need to pay?',
    'What medications do I need to take?',
    'What procedures was I billed for?',
    'Who is listed as the patient?',
    'Which hospital generated this bill?',
    'Summarize my medical record'
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isAsking]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!inputQuery.trim() || isAsking) return;
    onSendMessage(inputQuery.trim());
    setInputQuery('');
  };

  const handleCopy = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(idx);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  return (
    <div className="glass-card chat-card">
      <div className="card-header">
        <div className="card-title">
          <MessageSquare size={20} className="text-blue" />
          <span>Patient Health Assistant Chatbot</span>
        </div>
        <button
          className="btn-sample"
          onClick={onClearChat}
          title="Clear Chat"
          style={{ display: 'flex', alignItems: 'center', gap: 4 }}
        >
          <Trash2 size={14} /> Clear
        </button>
      </div>

      {/* Chat Messages */}
      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chat-bubble-container ${msg.sender}`}>
            <div className={`avatar ${msg.sender}`}>
              {msg.sender === 'bot' ? <HeartHandshake size={22} /> : <User size={22} />}
            </div>
            <div>
              <div className="chat-bubble">
                <div style={{ whiteSpace: 'pre-wrap' }}>{msg.text}</div>
                {msg.sender === 'bot' && (
                  <button
                    onClick={() => handleCopy(msg.text, idx)}
                    style={{
                      position: 'absolute',
                      top: 8,
                      right: 8,
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      color: 'var(--text-muted)'
                    }}
                    title="Copy answer"
                  >
                    {copiedIndex === idx ? <Check size={14} style={{ color: '#10b981' }} /> : <Copy size={14} />}
                  </button>
                )}
              </div>
              <div className="chat-timestamp">{msg.time}</div>
            </div>
          </div>
        ))}

        {isAsking && (
          <div className="chat-bubble-container bot">
            <div className="avatar bot">
              <HeartHandshake size={22} />
            </div>
            <div className="chat-bubble">
              <div className="typing-container">
                <div className="typing-dots">
                  <span className="dot"></span>
                  <span className="dot"></span>
                  <span className="dot"></span>
                </div>
                <span>Reviewing your medical record...</span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Patient Example Question Chips */}
      <div className="example-questions">
        {patientQuestions.map((q, i) => (
          <button
            key={i}
            className="chip-question"
            onClick={() => onSendMessage(q)}
            disabled={isAsking}
          >
            {q}
          </button>
        ))}
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="chat-input-form">
        <input
          type="text"
          className="chat-input"
          placeholder="Ask any question about your medical bill or discharge summary..."
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          disabled={isAsking}
        />
        <button type="submit" className="btn-send" disabled={isAsking || !inputQuery.trim()}>
          <Send size={20} />
        </button>
      </form>
    </div>
  );
}
