# Frontend Documentation

## Architecture
The frontend is a Vite + React application, configured with `react-router-dom` for navigation and `axios` for HTTP requests.

## Setup & Running
```bash
npm install
npm run dev
```

## Environment
Create a `.env` file at the root of `frontend/`:
```env
VITE_API_BASE_URL=http://localhost:8000
```
This URL is used by the centralized API client.

## Pages & Routing
The application uses React Router with the following routes:
- `/ask` (Home Page)
- `/admin` (Admin Dashboard)
- `*` (Not Found)

## Testing
Tests use Vitest and React Testing Library.
```bash
npm test
```
