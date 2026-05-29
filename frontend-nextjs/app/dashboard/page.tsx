'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import ProtectedRoute from '@/components/ProtectedRoute';
import Navbar from '@/components/Navbar';
import Footer from '@/components/Footer';
import { useAuth } from '@/contexts/AuthContext';
import { productAPI } from '@/lib/api';

interface SearchHistory {
  id: number;
  query: string;
  created_at: string;
}

export default function DashboardPage() {
  const { user } = useAuth();
  const [history, setHistory] = useState<SearchHistory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      const response = await productAPI.getHistory(20);
      setHistory(response.history || []);
    } catch (err: any) {
      setError(err.message || 'Error loading history');
    } finally {
      setLoading(false);
    }
  };

  return (
    <ProtectedRoute>
      <div className="bg-gray-50 min-h-screen flex flex-col">
        <Navbar />
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 flex-1">
          <h1 className="text-3xl font-bold text-gray-800 mb-8">Your Dashboard</h1>

          {/* User Info Card */}
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-xl font-semibold text-gray-800 mb-4">Account Information</h2>
            {user ? (
              <div className="text-gray-600">
                <p>
                  <strong>Username:</strong> {user.username}
                </p>
                <p>
                  <strong>Email:</strong> {user.email}
                </p>
                <p>
                  <strong>Member since:</strong>{' '}
                  {new Date(user.created_at).toLocaleDateString()}
                </p>
              </div>
            ) : (
              <p>Loading...</p>
            )}
          </div>

          {/* Search History */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-4">Recent Searches</h2>
            {loading ? (
              <p className="text-gray-500">Loading...</p>
            ) : error ? (
              <p className="text-red-500">Error loading history: {error}</p>
            ) : history.length === 0 ? (
              <p className="text-gray-500">
                No search history yet. Start searching to see your history here!
              </p>
            ) : (
              <div className="space-y-2">
                {history.map((search) => {
                  const date = new Date(search.created_at).toLocaleString();
                  return (
                    <div
                      key={search.id}
                      className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                    >
                      <div>
                        <p className="font-medium text-gray-800">{search.query}</p>
                        <p className="text-sm text-gray-500">{date}</p>
                      </div>
                      <Link
                        href={`/compare?q=${encodeURIComponent(search.query)}`}
                        className="text-blue-600 hover:text-blue-700 font-semibold"
                      >
                        View →
                      </Link>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </main>
        <Footer />
      </div>
    </ProtectedRoute>
  );
}

