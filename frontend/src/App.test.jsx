import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from './App';
import * as api from './api/client';

// Mock the API client
vi.mock('./api/client', () => ({
  askQuestion: vi.fn(),
}));

describe('App Routing & Navigation', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders the Ask Question page by default', () => {
    render(<App />);
    expect(screen.getByText('Ask a Question', { selector: 'h1' })).toBeInTheDocument();
  });

  it('validates empty questions', async () => {
    render(<App />);
    
    const input = screen.getByPlaceholderText(/Ask about county benefits policies.../i);
    const button = screen.getByRole('button', { name: /send/i });

    // Try sending empty question
    fireEvent.change(input, { target: { value: '   ' } });
    fireEvent.click(button);

    // API should not be called
    expect(api.askQuestion).not.toHaveBeenCalled();
  });
});
