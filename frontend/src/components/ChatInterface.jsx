import { useState, useRef, useEffect } from 'react';
import { askQuestion, getConversation } from '../api/client';
import AnswerCard from './AnswerCard';

/**
 * ChatInterface — Main chat UI with message history and input bar.
 * Manages the conversation session and RAG query flow.
 * Loads existing conversation on mount for session continuity.
 */
export default function ChatInterface({ sessionId, onNewSession }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const [showClearConfirm, setShowClearConfirm] = useState(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  // Load existing conversation on mount
  useEffect(() => {
    async function loadHistory() {
      if (!sessionId) return;
      try {
        const data = await getConversation(sessionId);
        if (data?.messages?.length > 0) {
          const formatted = data.messages.map((msg) => ({
            role: msg.role,
            content: msg.content,
            citations: msg.citations || [],
            is_unknown: msg.is_unknown,
            id: msg.id,
            created_at: msg.created_at,
          }));
          setMessages(formatted);
        }
      } catch {
        // No existing conversation — start fresh
      } finally {
        setInitialLoading(false);
      }
    }
    loadHistory();
  }, [sessionId]);

  const handleClear = () => {
    if (showClearConfirm) {
      setMessages([]);
      setShowClearConfirm(false);
    } else {
      setShowClearConfirm(true);
      setTimeout(() => setShowClearConfirm(false), 3000);
    }
  };

  const handleNewConversation = () => {
    const newId = crypto.randomUUID();
    localStorage.setItem('benefits_session_id', newId);
    setMessages([]);
    if (onNewSession) onNewSession(newId);
  };

  const handleSend = async () => {
    const question = input.trim();
    if (!question || loading) return;

    const userMsg = { role: 'user', content: question, created_at: new Date().toISOString() };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const response = await askQuestion(question, sessionId);
      const assistantMsg = {
        role: 'assistant',
        content: response.answer,
        citations: response.citations || [],
        is_unknown: response.is_unknown,
        contact_referral: response.contact_referral,
        id: response.message_id,
        created_at: new Date().toISOString(),
      };
      setMessages(prev => [...prev, assistantMsg]);
    } catch (err) {
      let errorMessage = 'Sorry, an error occurred while processing your question. Please try again.';
      
      if (err.message.includes('Network error') || err.message.includes('fetch')) {
        errorMessage = 'Network failure: Unable to reach the server. Please check your connection and try again.';
      } else if (err.status === 503 || err.status === 502) {
        errorMessage = 'Backend unavailable: The server is currently down or restarting. Please try again in a few moments.';
      } else if (err.status === 408 || err.message.includes('timeout')) {
        errorMessage = 'Request timeout: The server took too long to respond. Please try a simpler question.';
      } else if (err.status >= 400 && err.status < 500) {
        errorMessage = `Invalid request (${err.status}): ${err.data?.detail || 'Please rephrase your question.'}`;
      } else if (err.status >= 500) {
        errorMessage = `Server error (${err.status}): The backend encountered an unexpected problem.`;
      }

      const errorMsg = {
        role: 'assistant',
        content: errorMessage,
        is_unknown: true,
        citations: [],
        created_at: new Date().toISOString(),
      };
      setMessages(prev => [...prev, errorMsg]);
      console.error('Ask error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const formatTimestamp = (isoString) => {
    if (!isoString) return '';
    try {
      const date = new Date(isoString);
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch {
      return '';
    }
  };

  const suggestedQuestions = [
    'What documents do I need to apply for benefits?',
    'What are the income limits for CalFresh?',
    'How do I appeal a denied application?',
    'When do I need to renew my benefits?',
  ];

  if (initialLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="flex items-center gap-3 animate-fade-in">
          <div className="flex gap-1" aria-hidden="true">
            <div className="w-2 h-2 rounded-full bg-teal-400 animate-bounce" style={{ animationDelay: '0ms' }} />
            <div className="w-2 h-2 rounded-full bg-teal-400 animate-bounce" style={{ animationDelay: '150ms' }} />
            <div className="w-2 h-2 rounded-full bg-teal-400 animate-bounce" style={{ animationDelay: '300ms' }} />
          </div>
          <span className="text-sm font-medium text-teal-300">Loading conversation...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full relative">
      {/* Action buttons (top right) */}
      <div className="absolute top-2 right-4 z-10 flex items-center gap-2">
        {messages.length > 0 && (
          <button
            onClick={handleClear}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
              showClearConfirm 
                ? 'bg-red-500 hover:bg-red-600 text-white' 
                : 'bg-gray-800/50 hover:bg-gray-700 text-gray-300'
            }`}
            aria-label="Clear conversation"
          >
            {showClearConfirm ? 'Confirm Clear?' : 'Clear Chat'}
          </button>
        )}
        <button
          onClick={handleNewConversation}
          className="px-3 py-1.5 rounded-lg text-xs font-medium bg-gray-800/50 hover:bg-gray-700 text-gray-300 transition-colors"
          aria-label="New conversation"
        >
          <svg className="w-3.5 h-3.5 inline mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
          </svg>
          New Chat
        </button>
      </div>

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-6">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full min-h-[400px] animate-fade-in">
            {/* Welcome */}
            <div className="w-16 h-16 rounded-2xl flex items-center justify-center mb-6"
              style={{ background: 'var(--accent-soft)', border: '1px solid rgba(20, 184, 166, 0.2)' }}
              aria-hidden="true"
            >
              <svg className="w-8 h-8 text-teal-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M9.879 7.519c1.171-1.025 3.071-1.025 4.242 0 1.172 1.025 1.172 2.687 0 3.712-.203.179-.43.326-.67.442-.745.361-1.45.999-1.45 1.827v.75M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-9 5.25h.008v.008H12v-.008z" />
              </svg>
            </div>
            <h2 className="text-xl font-semibold mb-2" style={{ color: 'var(--text-primary)' }}>
              County Benefits Assistant
            </h2>
            <p className="text-sm text-center max-w-md mb-8" style={{ color: 'var(--text-secondary)' }}>
              Ask any question about county benefits policies. I'll provide answers
              with exact policy citations so you can verify the information.
            </p>

            {/* Suggested questions */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full max-w-lg">
              {suggestedQuestions.map((q, i) => (
                <button
                  key={i}
                  onClick={() => { setInput(q); inputRef.current?.focus(); }}
                  className="glass-card-hover p-3 text-left text-sm transition-all duration-200"
                  style={{ color: 'var(--text-secondary)' }}
                  aria-label={`Ask: ${q}`}
                >
                  <span className="text-teal-400 mr-2" aria-hidden="true">→</span>
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in-up`}
            style={{ animationDelay: `${i * 0.05}s` }}
          >
            <div className="flex flex-col max-w-[85%]">
              <div
                className={`rounded-2xl px-4 py-3 ${
                  msg.role === 'user'
                    ? 'rounded-br-md'
                    : 'rounded-bl-md'
                }`}
                style={
                  msg.role === 'user'
                    ? {
                        background: 'linear-gradient(135deg, rgba(20, 184, 166, 0.15), rgba(13, 148, 136, 0.1))',
                        border: '1px solid rgba(20, 184, 166, 0.2)',
                      }
                    : {
                        background: 'var(--bg-glass)',
                        border: '1px solid var(--border-glass)',
                      }
                }
              >
                {msg.role === 'user' ? (
                  <p className="text-sm" style={{ color: 'var(--text-primary)' }}>
                    {msg.content}
                  </p>
                ) : (
                  <AnswerCard message={msg} />
                )}
              </div>
              {/* Timestamp */}
              {msg.created_at && (
                <span
                  className={`text-[10px] mt-1 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}
                  style={{ color: 'var(--text-muted)' }}
                >
                  {formatTimestamp(msg.created_at)}
                </span>
              )}
            </div>
          </div>
        ))}

        {/* Loading indicator */}
        {loading && (
          <div className="flex justify-start animate-fade-in" role="status" aria-label="Loading answer">
            <div className="glass-card px-4 py-3 rounded-2xl rounded-bl-md border border-teal-500/30 bg-teal-500/5">
              <div className="flex items-center gap-3">
                <div className="flex gap-1" aria-hidden="true">
                  <div className="w-2 h-2 rounded-full bg-teal-400 animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 rounded-full bg-teal-400 animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 rounded-full bg-teal-400 animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
                <span className="text-sm font-medium text-teal-300">
                  Searching policy documents...
                </span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input bar */}
      <div className="border-t p-4" style={{ borderColor: 'var(--border-glass)', background: 'var(--bg-secondary)' }}>
        <div className="flex items-end gap-3 max-w-4xl mx-auto">
          <div className="flex-1 relative">
            <label htmlFor="question-input" className="sr-only">Ask a question</label>
            <textarea
              id="question-input"
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask about county benefits policies..."
              rows={1}
              className="input-field resize-none pr-12 focus:ring-2 focus:ring-teal-500/50"
              style={{
                minHeight: '48px',
                maxHeight: '120px',
              }}
              disabled={loading}
              aria-invalid="false"
            />
          </div>
          <button
            onClick={handleSend}
            disabled={!input.trim() || loading}
            className="btn-primary h-12 px-4 focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-teal-500"
            aria-label="Send question"
          >
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2} aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.27 20.876L5.999 12zm0 0h7.5" />
            </svg>
          </button>
        </div>
        <p className="text-center mt-2 text-xs" style={{ color: 'var(--text-muted)' }}>
          Answers are based on the official policy manual. Always verify important decisions with a caseworker.
        </p>
      </div>
    </div>
  );
}
