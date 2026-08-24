import { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import HomePage from './pages/HomePage';
import AdminPage from './pages/AdminPage';
import NotFoundPage from './pages/NotFoundPage';

/**
 * App — Root component with React Router and session management.
 */
function App() {
  const [sessionId, setSessionId] = useState('');

  useEffect(() => {
    // Generate or retrieve session ID for conversation continuity
    let stored = localStorage.getItem('benefits_session_id');
    if (!stored) {
      stored = crypto.randomUUID();
      localStorage.setItem('benefits_session_id', stored);
    }
    setSessionId(stored);
  }, []);

  const handleNewSession = (newId) => {
    setSessionId(newId);
  };

  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/ask" replace />} />
          <Route
            path="/ask"
            element={
              sessionId ? (
                <HomePage sessionId={sessionId} onNewSession={handleNewSession} />
              ) : null
            }
          />
          <Route path="/admin" element={<AdminPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
