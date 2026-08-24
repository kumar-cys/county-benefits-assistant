import { useState } from 'react';
import { submitFeedback } from '../api/client';

/**
 * FeedbackButtons — Thumbs up/down for assistant messages.
 * Disables after first click, shows a "Thanks!" micro-animation.
 */
export default function FeedbackButtons({ messageId }) {
  const [submitted, setSubmitted] = useState(null); // 'up' | 'down' | null
  const [loading, setLoading] = useState(false);

  const handleFeedback = async (helpful) => {
    if (submitted || loading) return;
    setLoading(true);
    try {
      await submitFeedback(messageId, helpful);
      setSubmitted(helpful ? 'up' : 'down');
    } catch (err) {
      console.error('Feedback error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className="animate-fade-in flex items-center gap-2 mt-3">
        <span className="text-xs font-medium" style={{ color: 'var(--accent)' }}>
          {submitted === 'up' ? '👍' : '👎'} Thanks for your feedback!
        </span>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-1 mt-3">
      <span className="text-xs mr-2" style={{ color: 'var(--text-muted)' }}>
        Was this helpful?
      </span>
      <button
        onClick={() => handleFeedback(true)}
        disabled={loading}
        className="p-1.5 rounded-lg transition-all duration-200 hover:bg-green-500/10 hover:text-green-400"
        style={{ color: 'var(--text-muted)' }}
        title="Helpful"
      >
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M14 10h4.764a2 2 0 011.789 2.894l-3.5 7A2 2 0 0115.263 21h-4.017c-.163 0-.326-.02-.485-.06L7 20m7-10V5a2 2 0 00-2-2h-.095c-.5 0-.905.405-.905.905 0 .714-.211 1.412-.608 2.006L7 11v9m7-10h-2M7 20H5a2 2 0 01-2-2v-6a2 2 0 012-2h2.5" />
        </svg>
      </button>
      <button
        onClick={() => handleFeedback(false)}
        disabled={loading}
        className="p-1.5 rounded-lg transition-all duration-200 hover:bg-red-500/10 hover:text-red-400"
        style={{ color: 'var(--text-muted)' }}
        title="Not helpful"
      >
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M10 14H5.236a2 2 0 01-1.789-2.894l3.5-7A2 2 0 018.736 3h4.018a2 2 0 01.485.06l3.76.94m-7 10v5a2 2 0 002 2h.096c.5 0 .905-.405.905-.904 0-.715.211-1.413.608-2.008L17 13V4m-7 10h2m5-10h2a2 2 0 012 2v6a2 2 0 01-2 2h-2.5" />
        </svg>
      </button>
    </div>
  );
}
