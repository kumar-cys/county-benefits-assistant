import { useState, useEffect } from 'react';
import { getUnanswered, resolveQuestion } from '../../api/client';

/**
 * UnansweredQuestions — Sortable table of questions the system couldn't answer.
 */
export default function UnansweredQuestions({ token }) {
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showResolved, setShowResolved] = useState(false);

  const fetchQuestions = async () => {
    setLoading(true);
    try {
      const data = await getUnanswered(token, showResolved);
      setQuestions(data);
    } catch (err) {
      console.error('Failed to fetch unanswered questions:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQuestions();
  }, [showResolved]);

  const handleResolve = async (questionId) => {
    try {
      await resolveQuestion(questionId, token);
      fetchQuestions();
    } catch (err) {
      console.error('Failed to resolve question:', err);
    }
  };

  return (
    <div className="glass-card rounded-2xl overflow-hidden animate-fade-in-up">
      <div className="p-4 border-b flex items-center justify-between" style={{ borderColor: 'var(--border-glass)' }}>
        <h3 className="text-base font-semibold" style={{ color: 'var(--text-primary)' }}>
          Unanswered Questions
        </h3>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowResolved(false)}
            className={`text-xs px-3 py-1.5 rounded-lg transition-all ${!showResolved ? 'text-teal-300' : ''}`}
            style={!showResolved ? { background: 'var(--accent-soft)' } : { color: 'var(--text-muted)' }}
          >
            Open ({!showResolved ? questions.length : '...'})
          </button>
          <button
            onClick={() => setShowResolved(true)}
            className={`text-xs px-3 py-1.5 rounded-lg transition-all ${showResolved ? 'text-teal-300' : ''}`}
            style={showResolved ? { background: 'var(--accent-soft)' } : { color: 'var(--text-muted)' }}
          >
            Resolved
          </button>
        </div>
      </div>

      {loading ? (
        <div className="p-6 space-y-3">
          {[1, 2, 3].map(i => <div key={i} className="skeleton h-14 w-full" />)}
        </div>
      ) : questions.length === 0 ? (
        <div className="p-8 text-center">
          <p className="text-sm" style={{ color: 'var(--text-muted)' }}>
            {showResolved ? 'No resolved questions' : 'No unanswered questions — great!'}
          </p>
        </div>
      ) : (
        <div className="divide-y" style={{ borderColor: 'var(--border-glass)' }}>
          {questions.map((q) => (
            <div key={q.id} className="px-4 py-3 flex items-start justify-between gap-4 transition-colors duration-150"
              onMouseEnter={(e) => e.currentTarget.style.background = 'var(--bg-glass)'}
              onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
            >
              <div className="flex-1 min-w-0">
                <p className="text-sm" style={{ color: 'var(--text-primary)' }}>
                  "{q.question_text}"
                </p>
                <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>
                  {new Date(q.created_at).toLocaleString()}
                  {q.session_id && ` · Session: ${q.session_id.slice(0, 8)}...`}
                </p>
              </div>
              {!q.resolved && (
                <button
                  onClick={() => handleResolve(q.id)}
                  className="btn-ghost text-xs flex-shrink-0"
                  style={{ color: 'var(--accent)' }}
                >
                  Mark Resolved
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
