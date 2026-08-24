import { useState } from 'react';
import CitationBadge from './CitationBadge';
import SourcePreview from './SourcePreview';
import ContactReferral from './ContactReferral';
import FeedbackButtons from './FeedbackButtons';

/**
 * AnswerCard — Renders a single assistant response with:
 * - Plain-language answer text
 * - Citation badges (from chunk metadata, NEVER LLM-generated)
 * - Expandable source preview
 * - Contact referral if unknown
 * - Feedback buttons
 */
export default function AnswerCard({ message }) {
  const [activePreview, setActivePreview] = useState(null);
  const { content, citations = [], is_unknown, contact_referral, id } = message;

  const togglePreview = (index) => {
    setActivePreview(activePreview === index ? null : index);
  };

  return (
    <div className="animate-fade-in-up">
      {/* Answer text */}
      <div className="text-sm leading-relaxed whitespace-pre-wrap" style={{ color: 'var(--text-primary)' }}>
        {content}
      </div>

      {/* Citation badges */}
      {citations.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-2">
          {citations.map((citation, i) => (
            <CitationBadge
              key={i}
              citation={citation}
              index={i}
              isActive={activePreview === i}
              onClick={togglePreview}
            />
          ))}
        </div>
      )}

      {/* Source previews — one at a time */}
      {citations.map((citation, i) => (
        <SourcePreview
          key={i}
          citation={citation}
          isOpen={activePreview === i}
        />
      ))}

      {/* Contact referral for unknown answers */}
      {is_unknown && <ContactReferral referral={contact_referral} />}

      {/* Feedback */}
      {!is_unknown && id && <FeedbackButtons messageId={id} />}
    </div>
  );
}
