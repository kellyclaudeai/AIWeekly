'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { useRouter } from 'next/navigation';
import {
  getReviewDetail,
  saveDraft,
  publishReview as publishReviewAPI,
  type ReviewContent,
  type ReviewDetail,
} from '@/lib/api';
import {
  Save,
  Eye,
  Edit3,
  CheckCircle,
  XCircle,
  Clock,
  AlertCircle,
} from 'lucide-react';

interface ReviewEditorProps {
  reviewId: string;
  onClose: () => void;
}

interface SectionConfig {
  key: keyof ReviewContent;
  label: string;
  placeholder: string;
  rows: number;
  maxChars?: number;
  softLimit?: number;
}

const SECTIONS: SectionConfig[] = [
  {
    key: 'quick_take',
    label: 'Quick Take',
    placeholder: '2-3 sentences summarizing the tool...',
    rows: 3,
    maxChars: 300,
    softLimit: 240,
  },
  {
    key: 'what_it_does',
    label: 'What It Does',
    placeholder: 'Product description (100-200 words)...',
    rows: 6,
    maxChars: 1500,
    softLimit: 1200,
  },
  {
    key: 'installation_timeline',
    label: 'Installation Timeline',
    placeholder: 'Step-by-step installation process with timestamps...',
    rows: 8,
    maxChars: 2000,
    softLimit: 1600,
  },
  {
    key: 'use_cases',
    label: 'Use Cases',
    placeholder: '5+ real-world scenarios tested...',
    rows: 8,
    maxChars: 2000,
    softLimit: 1600,
  },
  {
    key: 'benchmarks',
    label: 'Benchmarks',
    placeholder: 'Performance metrics: speed, accuracy, cost...',
    rows: 6,
    maxChars: 1500,
    softLimit: 1200,
  },
  {
    key: 'strengths',
    label: 'Strengths',
    placeholder: '3-5 bullet points of strengths...',
    rows: 5,
    maxChars: 800,
    softLimit: 640,
  },
  {
    key: 'weaknesses',
    label: 'Weaknesses',
    placeholder: '3-5 bullet points of weaknesses...',
    rows: 5,
    maxChars: 800,
    softLimit: 640,
  },
  {
    key: 'gotchas',
    label: 'Gotchas',
    placeholder: 'Edge cases, compatibility issues, warnings...',
    rows: 5,
    maxChars: 1000,
    softLimit: 800,
  },
  {
    key: 'competitor_comparison',
    label: 'Competitor Comparison',
    placeholder: 'Compare vs 2-3 similar tools...',
    rows: 8,
    maxChars: 2000,
    softLimit: 1600,
  },
  {
    key: 'pricing_analysis',
    label: 'Pricing Analysis',
    placeholder: 'Free tier, paid tiers, value assessment...',
    rows: 6,
    maxChars: 1500,
    softLimit: 1200,
  },
  {
    key: 'who_should_use',
    label: 'Who Should Use This',
    placeholder: 'Target user personas...',
    rows: 5,
    maxChars: 800,
    softLimit: 640,
  },
  {
    key: 'who_should_skip',
    label: 'Who Should Skip This',
    placeholder: 'Anti-personas, use cases to avoid...',
    rows: 5,
    maxChars: 800,
    softLimit: 640,
  },
  {
    key: 'verdict',
    label: 'Verdict',
    placeholder: 'Final recommendation (2-3 sentences)...',
    rows: 4,
    maxChars: 400,
    softLimit: 320,
  },
];

export default function ReviewEditor({ reviewId, onClose }: ReviewEditorProps) {
  const router = useRouter();
  const [review, setReview] = useState<ReviewDetail | null>(null);
  const [content, setContent] = useState<ReviewContent>({
    quick_take: '',
    what_it_does: '',
    installation_timeline: '',
    use_cases: '',
    benchmarks: '',
    strengths: '',
    weaknesses: '',
    gotchas: '',
    competitor_comparison: '',
    pricing_analysis: '',
    who_should_use: '',
    who_should_skip: '',
    verdict: '',
  });

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [publishing, setPublishing] = useState(false);
  const [lastSaved, setLastSaved] = useState<Date | null>(null);
  const [previewMode, setPreviewMode] = useState(false);
  const [totalWordCount, setTotalWordCount] = useState(0);

  const autoSaveTimerRef = useRef<NodeJS.Timeout | null>(null);

  // Load review data
  useEffect(() => {
    const loadReview = async () => {
      setLoading(true);
      try {
        const data = await getReviewDetail(reviewId);
        setReview(data);
        setContent(data.content);
        updateTotalWordCount(data.content);
      } catch (error) {
        console.error('Failed to load review:', error);
        alert('Failed to load review');
      } finally {
        setLoading(false);
      }
    };

    loadReview();
  }, [reviewId]);

  // Calculate total word count
  const updateTotalWordCount = useCallback((content: ReviewContent) => {
    const count = Object.values(content).reduce(
      (sum, text) => sum + (text?.split(/\s+/).filter(Boolean).length || 0),
      0
    );
    setTotalWordCount(count);
  }, []);

  // Auto-save every 30 seconds
  useEffect(() => {
    if (autoSaveTimerRef.current) {
      clearTimeout(autoSaveTimerRef.current);
    }

    autoSaveTimerRef.current = setTimeout(() => {
      if (!previewMode && content) {
        handleSaveDraft(true); // Silent auto-save
      }
    }, 30000); // 30 seconds

    return () => {
      if (autoSaveTimerRef.current) {
        clearTimeout(autoSaveTimerRef.current);
      }
    };
  }, [content, previewMode]);

  const handleFieldChange = (key: keyof ReviewContent, value: string) => {
    const newContent = { ...content, [key]: value };
    setContent(newContent);
    updateTotalWordCount(newContent);
  };

  const handleSaveDraft = async (silent = false) => {
    setSaving(true);
    try {
      const result = await saveDraft(reviewId, content);
      setLastSaved(new Date());
      if (!silent) {
        alert('Draft saved successfully!');
      }
    } catch (error) {
      console.error('Failed to save draft:', error);
      if (!silent) {
        alert('Failed to save draft');
      }
    } finally {
      setSaving(false);
    }
  };

  const handlePublish = async () => {
    if (!confirm('Publish this review? It will be visible to users.')) {
      return;
    }

    setPublishing(true);
    try {
      await publishReviewAPI(reviewId, content);
      alert('Review published successfully!');
      router.push('/admin/review');
      onClose();
    } catch (error) {
      console.error('Failed to publish review:', error);
      alert('Failed to publish review');
    } finally {
      setPublishing(false);
    }
  };

  const handleCancel = () => {
    if (confirm('Discard unsaved changes?')) {
      onClose();
    }
  };

  const getCharCountColor = (count: number, softLimit?: number, maxChars?: number) => {
    if (!softLimit || !maxChars) return 'text-gray-600';
    
    const percentage = (count / maxChars) * 100;
    
    if (percentage >= 100) return 'text-red-600 font-bold';
    if (percentage >= 80) return 'text-orange-600 font-semibold';
    return 'text-gray-600';
  };

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading review...</p>
        </div>
      </div>
    );
  }

  if (!review) {
    return null;
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 overflow-y-auto p-4">
      <div className="bg-white rounded-lg shadow-2xl w-full max-w-6xl my-8">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 rounded-t-lg px-6 py-4 z-10">
          <div className="flex items-start justify-between">
            <div>
              <h2 className="text-2xl font-bold text-gray-900">{review.tool_name}</h2>
              <p className="text-sm text-gray-600 mt-1">{review.tool_category}</p>
            </div>
            <button
              onClick={handleCancel}
              className="text-gray-400 hover:text-gray-600"
            >
              <XCircle className="w-6 h-6" />
            </button>
          </div>

          {/* Status Bar */}
          <div className="mt-4 flex items-center justify-between text-sm">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-gray-500" />
                <span className="text-gray-700">
                  Word Count: <span className="font-semibold">{totalWordCount}</span>
                </span>
              </div>
              {lastSaved && (
                <div className="flex items-center gap-2 text-green-600">
                  <Save className="w-4 h-4" />
                  <span>Saved {lastSaved.toLocaleTimeString()}</span>
                </div>
              )}
              {saving && (
                <div className="flex items-center gap-2 text-blue-600">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                  <span>Saving...</span>
                </div>
              )}
            </div>

            {/* Action Buttons */}
            <div className="flex gap-2">
              <button
                onClick={() => setPreviewMode(!previewMode)}
                className={`px-4 py-2 rounded-md flex items-center gap-2 ${
                  previewMode
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                {previewMode ? (
                  <>
                    <Edit3 className="w-4 h-4" />
                    Edit
                  </>
                ) : (
                  <>
                    <Eye className="w-4 h-4" />
                    Preview
                  </>
                )}
              </button>
              <button
                onClick={() => handleSaveDraft(false)}
                disabled={saving}
                className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 disabled:opacity-50 flex items-center gap-2"
              >
                <Save className="w-4 h-4" />
                Save Draft
              </button>
              <button
                onClick={handlePublish}
                disabled={publishing}
                className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 flex items-center gap-2"
              >
                <CheckCircle className="w-4 h-4" />
                Publish
              </button>
            </div>
          </div>
        </div>

        {/* Content Area */}
        <div className="px-6 py-6 max-h-[calc(100vh-16rem)] overflow-y-auto">
          {previewMode ? (
            <PreviewMode content={content} toolName={review.tool_name} />
          ) : (
            <EditMode
              content={content}
              sections={SECTIONS}
              onFieldChange={handleFieldChange}
              getCharCountColor={getCharCountColor}
            />
          )}
        </div>
      </div>
    </div>
  );
}

// Preview Mode Component
function PreviewMode({ content, toolName }: { content: ReviewContent; toolName: string }) {
  return (
    <div className="prose prose-lg max-w-none">
      <h1>{toolName} - Deep Review</h1>

      <h2>Quick Take</h2>
      <p>{content.quick_take}</p>

      <h2>What It Does</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.what_it_does) }} />

      <h2>Installation Timeline</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.installation_timeline) }} />

      <h2>Use Cases</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.use_cases) }} />

      <h2>Benchmarks</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.benchmarks) }} />

      <h2>Strengths</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.strengths) }} />

      <h2>Weaknesses</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.weaknesses) }} />

      <h2>Gotchas</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.gotchas) }} />

      <h2>Competitor Comparison</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.competitor_comparison) }} />

      <h2>Pricing Analysis</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.pricing_analysis) }} />

      <h2>Who Should Use This</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.who_should_use) }} />

      <h2>Who Should Skip This</h2>
      <div dangerouslySetInnerHTML={{ __html: formatMarkdown(content.who_should_skip) }} />

      <h2>Verdict</h2>
      <p className="text-lg font-semibold">{content.verdict}</p>
    </div>
  );
}

// Edit Mode Component
function EditMode({
  content,
  sections,
  onFieldChange,
  getCharCountColor,
}: {
  content: ReviewContent;
  sections: SectionConfig[];
  onFieldChange: (key: keyof ReviewContent, value: string) => void;
  getCharCountColor: (count: number, softLimit?: number, maxChars?: number) => string;
}) {
  return (
    <div className="space-y-6">
      {sections.map((section) => {
        const value = content[section.key] || '';
        const charCount = value.length;
        const wordCount = value.split(/\s+/).filter(Boolean).length;

        return (
          <div key={section.key} className="border border-gray-200 rounded-lg p-4">
            <div className="flex items-start justify-between mb-2">
              <label className="block text-sm font-semibold text-gray-900">
                {section.label}
              </label>
              <div className="text-xs space-y-1 text-right">
                <div className={getCharCountColor(charCount, section.softLimit, section.maxChars)}>
                  {charCount}
                  {section.maxChars && ` / ${section.maxChars}`} chars
                </div>
                <div className="text-gray-600">{wordCount} words</div>
              </div>
            </div>

            <textarea
              value={value}
              onChange={(e) => onFieldChange(section.key, e.target.value)}
              rows={section.rows}
              placeholder={section.placeholder}
              maxLength={section.maxChars}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent font-mono"
            />

            {/* Warning for soft limit */}
            {section.softLimit && charCount > section.softLimit && (
              <div className="mt-2 flex items-center gap-2 text-xs text-orange-600">
                <AlertCircle className="w-4 h-4" />
                <span>Approaching character limit ({Math.round((charCount / (section.maxChars || 1)) * 100)}%)</span>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

// Simple markdown formatter (basic support for bold, italic, lists)
function formatMarkdown(text: string): string {
  if (!text) return '';
  
  return text
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/\n/g, '<br />');
}
