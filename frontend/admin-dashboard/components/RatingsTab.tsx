'use client';

import { useState, useEffect } from 'react';
import { 
  getRatings, 
  approveRating, 
  approveRatingsBulk, 
  rejectRating, 
  editRating,
  type Rating,
  type RatingFilters 
} from '@/lib/api';
import { CheckCircle, XCircle, Edit2, Eye } from 'lucide-react';

export default function RatingsTab() {
  const [ratings, setRatings] = useState<Rating[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  
  // Filters
  const [filterRating, setFilterRating] = useState<'green' | 'yellow' | 'red' | ''>('');
  const [filterCategory, setFilterCategory] = useState('');
  const [filterConfidence, setFilterConfidence] = useState<number | null>(null);
  
  // Edit state
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTake, setEditTake] = useState('');
  const [editRatingValue, setEditRatingValue] = useState<'green' | 'yellow' | 'red'>('green');
  
  // Reject state
  const [rejectingId, setRejectingId] = useState<string | null>(null);
  const [rejectReason, setRejectReason] = useState('');
  const [rejectStatus, setRejectStatus] = useState('needs_retest');

  const fetchRatings = async () => {
    setLoading(true);
    try {
      const filters: RatingFilters = {
        page,
        limit: 25,
        is_published: false,
      };
      
      if (filterRating) filters.rating = filterRating;
      if (filterCategory) filters.category = filterCategory;
      if (filterConfidence) filters.min_confidence = filterConfidence;
      
      const data = await getRatings(filters);
      setRatings(data.items);
      setTotal(data.total);
      setPages(data.pages);
    } catch (error) {
      console.error('Failed to fetch ratings:', error);
      alert('Failed to fetch ratings');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRatings();
  }, [page, filterRating, filterCategory, filterConfidence]);

  const handleApprove = async (id: string) => {
    try {
      await approveRating(id);
      alert('Rating approved!');
      fetchRatings();
      setSelectedIds(prev => {
        const next = new Set(prev);
        next.delete(id);
        return next;
      });
    } catch (error) {
      console.error('Failed to approve rating:', error);
      alert('Failed to approve rating');
    }
  };

  const handleBulkApprove = async () => {
    if (selectedIds.size === 0) {
      alert('No ratings selected');
      return;
    }
    
    if (!confirm(`Approve ${selectedIds.size} ratings?`)) {
      return;
    }
    
    try {
      await approveRatingsBulk(Array.from(selectedIds));
      alert(`${selectedIds.size} ratings approved!`);
      setSelectedIds(new Set());
      fetchRatings();
    } catch (error) {
      console.error('Failed to bulk approve:', error);
      alert('Failed to bulk approve ratings');
    }
  };

  const handleReject = async () => {
    if (!rejectingId || !rejectReason) return;
    
    try {
      await rejectRating(rejectingId, rejectReason, rejectStatus);
      alert('Rating rejected');
      setRejectingId(null);
      setRejectReason('');
      fetchRatings();
    } catch (error) {
      console.error('Failed to reject rating:', error);
      alert('Failed to reject rating');
    }
  };

  const handleEdit = async () => {
    if (!editingId) return;
    
    try {
      await editRating(editingId, {
        one_sentence_take: editTake,
        rating: editRatingValue,
      });
      alert('Rating updated!');
      setEditingId(null);
      fetchRatings();
    } catch (error) {
      console.error('Failed to edit rating:', error);
      alert('Failed to edit rating');
    }
  };

  const startEdit = (rating: Rating) => {
    setEditingId(rating.id);
    setEditTake(rating.one_sentence_take);
    setEditRatingValue(rating.rating);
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

  const getRatingEmoji = (rating: string) => {
    switch (rating) {
      case 'green': return '🟢';
      case 'yellow': return '🟡';
      case 'red': return '🔴';
      default: return '';
    }
  };

  return (
    <div>
      {/* Filters */}
      <div className="bg-white p-4 rounded-lg shadow mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Rating
            </label>
            <select
              value={filterRating}
              onChange={(e) => setFilterRating(e.target.value as any)}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="">All Ratings</option>
              <option value="green">🟢 Green</option>
              <option value="yellow">🟡 Yellow</option>
              <option value="red">🔴 Red</option>
            </select>
          </div>
          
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
              Min Confidence
            </label>
            <input
              type="number"
              min="0"
              max="100"
              value={filterConfidence || ''}
              onChange={(e) => setFilterConfidence(e.target.value ? parseInt(e.target.value) : null)}
              placeholder="e.g., 70"
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            />
          </div>
          
          <div className="flex items-end">
            <button
              onClick={() => {
                setFilterRating('');
                setFilterCategory('');
                setFilterConfidence(null);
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
            {selectedIds.size} rating(s) selected
          </span>
          <button
            onClick={handleBulkApprove}
            className="btn btn-success"
          >
            Approve All Selected
          </button>
        </div>
      )}

      {/* Ratings List */}
      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
          <p className="mt-4 text-gray-600">Loading ratings...</p>
        </div>
      ) : ratings.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <p className="text-gray-600">No pending ratings found</p>
        </div>
      ) : (
        <div className="space-y-4">
          {ratings.map((rating) => (
            <div
              key={rating.id}
              className="bg-white rounded-lg shadow p-6 hover:shadow-md transition-shadow"
            >
              <div className="flex items-start gap-4">
                {/* Checkbox */}
                <input
                  type="checkbox"
                  checked={selectedIds.has(rating.id)}
                  onChange={() => toggleSelect(rating.id)}
                  className="mt-1 h-4 w-4"
                />

                {/* Content */}
                <div className="flex-1">
                  {editingId === rating.id ? (
                    // Edit Mode
                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          Rating
                        </label>
                        <select
                          value={editRatingValue}
                          onChange={(e) => setEditRatingValue(e.target.value as any)}
                          className="w-full border border-gray-300 rounded-md px-3 py-2"
                        >
                          <option value="green">🟢 Green</option>
                          <option value="yellow">🟡 Yellow</option>
                          <option value="red">🔴 Red</option>
                        </select>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          One-Sentence Take
                        </label>
                        <textarea
                          value={editTake}
                          onChange={(e) => setEditTake(e.target.value)}
                          rows={3}
                          className="w-full border border-gray-300 rounded-md px-3 py-2"
                        />
                      </div>
                      <div className="flex gap-2">
                        <button onClick={handleEdit} className="btn btn-success">
                          Save
                        </button>
                        <button onClick={() => setEditingId(null)} className="btn btn-secondary">
                          Cancel
                        </button>
                      </div>
                    </div>
                  ) : (
                    // View Mode
                    <>
                      <div className="flex items-start justify-between mb-2">
                        <div>
                          <h3 className="text-lg font-semibold text-gray-900">
                            {rating.tool_name}
                          </h3>
                          <p className="text-sm text-gray-500">{rating.tool_category}</p>
                        </div>
                        <span className={`rating-badge ${rating.rating}`}>
                          {getRatingEmoji(rating.rating)} {rating.rating.toUpperCase()}
                        </span>
                      </div>

                      <p className="text-gray-700 mb-4">{rating.one_sentence_take}</p>

                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm text-gray-600 mb-4">
                        <div>
                          <span className="font-medium">Duration:</span> {rating.test_duration_seconds}s
                        </div>
                        <div>
                          <span className="font-medium">Confidence:</span> {rating.confidence_score || 'N/A'}
                        </div>
                        <div>
                          <span className="font-medium">Tested by:</span> {rating.tested_by}
                        </div>
                        <div>
                          <span className="font-medium">Has Log:</span> {rating.has_test_log ? 'Yes' : 'No'}
                        </div>
                      </div>

                      {/* Actions */}
                      <div className="flex flex-wrap gap-2">
                        <button
                          onClick={() => handleApprove(rating.id)}
                          className="btn btn-success text-sm"
                        >
                          <CheckCircle className="w-4 h-4 mr-1" />
                          Approve
                        </button>
                        <button
                          onClick={() => startEdit(rating)}
                          className="btn btn-secondary text-sm"
                        >
                          <Edit2 className="w-4 h-4 mr-1" />
                          Edit
                        </button>
                        <button
                          onClick={() => setRejectingId(rating.id)}
                          className="btn btn-danger text-sm"
                        >
                          <XCircle className="w-4 h-4 mr-1" />
                          Reject
                        </button>
                        {rating.has_test_log && (
                          <a
                            href={`/test-log.html?rating_id=${rating.id}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="btn btn-secondary text-sm"
                          >
                            <Eye className="w-4 h-4 mr-1" />
                            View Test Log
                          </a>
                        )}
                      </div>
                    </>
                  )}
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
            Showing {ratings.length} of {total} ratings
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
            <h3 className="text-lg font-semibold mb-4">Reject Rating</h3>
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
                  placeholder="Explain why this rating is being rejected..."
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Set tool status to
                </label>
                <select
                  value={rejectStatus}
                  onChange={(e) => setRejectStatus(e.target.value)}
                  className="w-full border border-gray-300 rounded-md px-3 py-2"
                >
                  <option value="needs_retest">Needs Retest</option>
                  <option value="rejected">Rejected</option>
                </select>
              </div>
              <div className="flex gap-2">
                <button onClick={handleReject} className="btn btn-danger flex-1">
                  Reject
                </button>
                <button onClick={() => {
                  setRejectingId(null);
                  setRejectReason('');
                }} className="btn btn-secondary flex-1">
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
