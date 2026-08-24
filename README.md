# The Grounded Answer — AI/RAG County Benefits Assistant

This project is a RAG (Retrieval-Augmented Generation) application designed for a county benefits office. It ingests policy PDFs, indexes them, and answers applicant questions strictly based on the policy text. If the answer is not found, the AI explicitly states that it does not know and provides contact information for a human agent.

## Project Structure

- `frontend/`: React + Vite application.
- `backend/`: FastAPI + ChromaDB + Groq + sentence-transformers.

## Getting Started

### 1. Clone the project
```bash
git clone <repository-url>
cd county-benefits-assistant
```

### 2. Install dependencies

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### 3. Configure `.env`
In the `backend` folder, copy `.env.example` to `.env` and fill in your API keys:
```bash
GROQ_API_KEY=your_groq_api_key_here
SIMILARITY_THRESHOLD=1.2
```

### 4. Start the backend
```bash
cd backend
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate     # Windows
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 5. Start the frontend
In a new terminal window:
```bash
cd frontend
npm run dev
```
Open `http://localhost:5173` in your browser.

### 6. Upload a policy
Navigate to the **Admin Dashboard** (`http://localhost:5173/admin/login`).
- **Username**: `admin`
- **Password**: `admin123`
Upload a valid policy PDF.

### 7. Ask a question
Return to the main page and type a question in the chat, for example:
- "What is the income limit for a household of one?"
- "How much is the monthly benefit?"

### 8. See the answer and citation
The system will return a plain-language answer backed by an exact citation from the PDF.

### 9. Test the "I don't know" case
Ask a question not covered by the manual, like:
- "Can I receive this benefit while living outside the country?"
The system will decline to answer and refer you to a human.
