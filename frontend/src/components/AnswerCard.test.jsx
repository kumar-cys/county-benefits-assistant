import { render, screen } from '@testing-library/react';
import AnswerCard from './AnswerCard';

describe('AnswerCard Component', () => {
  it('renders answer text and citations', () => {
    const message = {
      content: 'The income limit is $2,500.',
      citations: [
        { section: 'Section 1', clause: '1.1', page: 12, content: 'Eligibility' },
      ],
      is_unknown: false,
    };

    render(<AnswerCard message={message} />);
    
    expect(screen.getByText('The income limit is $2,500.')).toBeInTheDocument();
    expect(screen.getByText(/p\.12/i)).toBeInTheDocument();
  });

  it('renders contact referral when answer is unknown', () => {
    const message = {
      content: "I don't know.",
      is_unknown: true,
      contact_referral: {
        topic: 'General',
        office_name: 'Eligibility Team',
        contact_info: '555-1234'
      }
    };

    render(<AnswerCard message={message} />);
    
    expect(screen.getByText("I don't know.")).toBeInTheDocument();
    expect(screen.getByText(/Eligibility Team/i)).toBeInTheDocument();
    expect(screen.getByText(/555-1234/i)).toBeInTheDocument();
  });
});
