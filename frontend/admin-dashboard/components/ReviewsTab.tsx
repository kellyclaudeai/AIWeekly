'use client';

import { useState, useEffect } from 'react';
import {
  getReviews,
  approveReview,
  approveReviewsBulk,
  rejectReview,
  editReview,
  type Review,
  type ReviewFilters
} from '@/lib/api';
import { CheckCircle, XCircle, Edit2, BookOpen } from 'lucide-react';
import ReviewEditor from './ReviewEditor';

export default function ReviewsTab() {
  const [reviews, setReviews] = useState<Review[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());

  // Filters
  const [filterCategory, setFilterCategory] = useState('');
  const [filterMinWords, setFilterMinWords] = useState<number | null>(null);

  // Editor state
  const [editingId, setEditingId] = useState<string | null>(null);

  // Reject state
  const [rejectingId, setRejectingId] = useState<string | null>(null);
  const [rejectReason, setRejectReason] = useState('');

  const fetchReviews = async () => {
    setLoading(true);
    try {
      const filters: ReviewFilters = {
        page,
        limit: 25,
        is_published: false,
      };

      if (filterCategory) filters.category = filterCategory;
      if (filterMinWords) filters.min_word_count = filterMinWords;

      const data = await getReviews(filters);
      setReviews(data.items);
      setTotal(data.total);
      setPages(data.pages);
    } catch (error) {
      console.error('Failed to fetch reviews:', error);
      alert('Failed to fetch reviews');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReviews();
  }, [page, filterCategory, filterMinWords]);

  const handleApprove = async (id: string) => {
    try {
      await approveReview(id);
      alert('Review approved!');
      fetchReviews();
      setSelectedIds(prev => {
        const next = new Set(prev);
        next.delete(id);
        return next;
      });
    } catch (error) {
      console.error('Failed to approve review:', error);
      alert('Failed to approve review');
    }
  };

  const handleBulkApprove = async () => {
    if (selectedIds.size === 0) {
      alert('No reviews selected');
      return;
    }

    if (!confirm(`Approve ${selectedIds.size} reviews?`)) {
      return;
    }

    try {
      await approveReviewsBulk(Array.from(selectedIds));
      alert(`${selectedIds.size} reviews approved!`);
      setSelectedIds(new Set());
      fetchReviews();
    } catch (error) {
      console.error('Failed to bulk approve:', error);
      alert('Failed to bulk approve reviews');
    }
  };

  const handleReject = async () => {
    if (!rejectingId || !rejectReason) return;

    try {
      await rejectReview(rejectingId, rejectReason);
      alert('Review rejected');
      setRejectingId(null);
      setRejectReason('');
      fetchReviews();
    } catch (error) {
      console.error('Failed to reject review:', error);
      alert('Failed to reject review');
    }
  };

  const startEdit = (reviewId: string) => {
    setEditingId(reviewId);
  };

  const closeEditor = () => {
    setEditingId(null);
    fetchReviews(); // Refresh list after editing
  };

  const toggleSelect = (id: string) => {
    setSelectedIds(prev => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  };

  return (
    <div>
      {/* Filters */}
      <div className="bg-white p-4 rounded-lg shadow mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Category
            </label>
            <input
              type="text"
              value={filterCategory}
              onChange={(e) => setFilterCategory(e.target.value)}
              placeholder="e.g., text-to-image"
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Min Word Count
            </label>
            <input
              type="number"
              min="0"
              value={filterMinWords || ''}
              onChange={(e) => setFilterMinWords(e.target.value ? parseInt(e.target.value) : null)}
              placeholder="e.g., 1000"
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            />
          </div>

          <div className="flex items-end">
            <button
              onClick={() => {
                setFilterCategory('');
                setFilterMinWords(null);
                setPage(1);
              }}
              className="btn btn-secondary w-full"
            >
              Clear Filters
            </button>
          </div>
        </div>
      </div>

      {/* Bulk Actions */}
      {selectedIds.size > 0 && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6 flex items-center justify-between">
          <span className="text-sm font-medium text-blue-900">
            {selectedIds.size} review(s) selected
          </span>
          <button
            onClick={handleBulkApprove}
            className="btn btn-success"
          >
            Approve All Selected
          </button>
        </div>
      )}

      {/* Reviews List */}
      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
          <p className="mt-4 text-gray-600">Loading reviews...</p>
        </div>
      ) : reviews.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <p className="text-gray-600">No pending reviews found</p>
        </div>
      ) : (
        <div className="space-y-4">
          {reviews.map((review) => (
            <div
              key={review.id}
              className="bg-white rounded-lg shadow p-6 hover:shadow-md transition-shadow"
            >
              <div className="flex items-start gap-4">
                {/* Checkbox */}
                <input
                  type="checkbox"
                  checked={selectedIds.has(review.id)}
                  onChange={() => toggleSelect(review.id)}
                  className="mt-1 h-4 w-4"
                />

                {/* Content */}
                <div className="flex-1">
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">
                        {review.tool_name}
                      </h3>
                      <p className="text-sm text-gray-500">{review.tool_category}</p>
                    </div>
                    <div className="flex items-center gap-2 text-sm text-gray-600">
                      <BookOpen className="w-4 h-4" />
                      {review.reading_time} min read
                    </div>
                  </div>

                  <h4 className="text-md font-medium text-gray-800 mb-2">
                    {review.title}
                  </h4>

                  <p className="text-gray-700 mb-4 italic">
                    {review.preview}
                  </p>

                  <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm text-gray-600 mb-4">
                    <div>
                      <span className="font-medium">Word Count:</span> {review.word_count}
                    </div>
                    <div>
                      <span className="font-medium">Author:</span> {review.author}
                    </div>
                    <div>
                      <span className="font-medium">Created:</span>{' '}
                      {new Date(review.created_at).toLocaleDateString()}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() => handleApprove(review.id)}
                      className="btn btn-success text-sm"
                    >
                      <CheckCircle className="w-4 h-4 mr-1" />
                      Approve
                    </button>
                    <button
                      onClick={() => startEdit(review.id)}
                      className="btn btn-secondary text-sm"
                    >
                      <Edit2 className="w-4 h-4 mr-1" />
                      Edit
                    </button>
                    <button
                      onClick={() => setRejectingId(review.id)}
                      className="btn btn-danger text-sm"
                    >
                      <XCircle className="w-4 h-4 mr-1" />
                      Reject
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {pages > 1 && (
        <div className="mt-6 flex items-center justify-between">
          <p className="text-sm text-gray-600">
            Showing {reviews.length} of {total} reviews
          </p>
          <div className="flex gap-2">
            <button
              onClick={() => setPage(p => Math.max(1, p - 1))}
              disabled={page === 1}
              className="btn btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Previous
            </button>
            <span className="px-4 py-2 text-sm text-gray-700">
              Page {page} of {pages}
            </span>
            <button
              onClick={() => setPage(p => Math.min(pages, p + 1))}
              disabled={page === pages}
              className="btn btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Next
            </button>
          </div>
        </div>
      )}

      {/* Reject Modal */}
      {rejectingId && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 className="text-lg font-semibold mb-4">Reject Review</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Reason for rejection
                </label>
                <textarea
                  value={rejectReason}
                  onChange={(e) => setRejectReason(e.target.value)}
                  rows={4}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                  placeholder="Explain why this review is being rejected..."
                />
              </div>
              <div className="flex gap-2">
                <button onClick={handleReject} className="btn btn-danger flex-1">
                  Reject
                </button>
                <button
                  onClick={() => {
                    setRejectingId(null);
                    setRejectReason('');
                  }}
                  className="btn btn-secondary flex-1"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Review Editor Modal */}
      {editingId && (
        <ReviewEditor reviewId={editingId} onClose={closeEditor} />
      )}
    </div>
  );
}
