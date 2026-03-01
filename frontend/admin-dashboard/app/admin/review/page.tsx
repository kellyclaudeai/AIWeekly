'use client';

import { useState } from 'react';
import RatingsTab from '@/components/RatingsTab';
import ReviewsTab from '@/components/ReviewsTab';

type Tab = 'ratings' | 'reviews';

export default function AdminReviewPage() {
  const [activeTab, setActiveTab] = useState<Tab>('ratings');

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <h1 className="text-3xl font-bold text-gray-900">
            AI Weekly Admin Dashboard
          </h1>
          <p className="mt-2 text-sm text-gray-600">
            Review and approve AI-generated ratings and deep reviews
          </p>
        </div>
      </header>

      {/* Tabs */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8" aria-label="Tabs">
            <button
              onClick={() => setActiveTab('ratings')}
              className={`
                ${activeTab === 'ratings'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }
                whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm
              `}
            >
              Ratings
            </button>
            <button
              onClick={() => setActiveTab('reviews')}
              className={`
                ${activeTab === 'reviews'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }
                whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm
              `}
            >
              Reviews
            </button>
          </nav>
        </div>

        {/* Tab Content */}
        <div className="mt-6">
          {activeTab === 'ratings' ? <RatingsTab /> : <ReviewsTab />}
        </div>
      </div>
    </div>
  );
}
