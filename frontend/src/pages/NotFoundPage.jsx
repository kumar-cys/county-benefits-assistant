import { Link } from 'react-router-dom';

export default function NotFoundPage() {
  return (
    <div className="flex flex-col items-center justify-center h-full space-y-6">
      <h1 className="text-4xl font-bold text-gray-300">404 - Page Not Found</h1>
      <p className="text-gray-400">The page you are looking for does not exist.</p>
      <Link
        to="/ask"
        className="px-6 py-2 bg-teal-600 hover:bg-teal-500 text-white rounded-lg transition-colors"
      >
        Go to Home
      </Link>
    </div>
  );
}
