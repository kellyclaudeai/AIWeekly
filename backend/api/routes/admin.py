"""
AI Weekly - Admin API Routes
Story 2.8: Admin Review Dashboard

REST API endpoints for admin review dashboard (ratings and reviews management).
"""

import logging
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, HTTPException, status, Depends, Query
from pydantic import BaseModel, Field

from utils.database import db

logger = logging.getLogger(__name__)

router = APIRouter()


# ============================================================================
# Request/Response Models
# ============================================================================

class RatingFilter(BaseModel):
    """Filter parameters for ratings list."""
    rating: Optional[str] = None  # green, yellow, red
    category: Optional[str] = None
    min_confidence: Optional[int] = None
    is_published: bool = False
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=25, ge=1, le=100)


class ReviewFilter(BaseModel):
    """Filter parameters for reviews list."""
    category: Optional[str] = None
    min_word_count: Optional[int] = None
    is_published: bool = False
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=25, ge=1, le=100)


class ApproveRequest(BaseModel):
    """Request to approve a rating or review."""
    id: UUID


class BulkApproveRequest(BaseModel):
    """Request to approve multiple items."""
    ids: List[UUID]


class RejectRequest(BaseModel):
    """Request to reject a rating or review."""
    id: UUID
    reason: str = Field(..., min_length=10)
    set_status_to: str = Field(default="needs_retest")  # or "rejected"


class EditRatingRequest(BaseModel):
    """Request to edit a rating."""
    id: UUID
    one_sentence_take: Optional[str] = None
    rating: Optional[str] = None  # green, yellow, red
    confidence_score: Optional[int] = Field(None, ge=0, le=100)


class EditReviewRequest(BaseModel):
    """Request to edit a review."""
    id: UUID
    content_markdown: str = Field(..., min_length=100)


class ReviewContent(BaseModel):
    """Structured review content (13 sections)."""
    quick_take: str
    what_it_does: str
    installation_timeline: str
    use_cases: str
    benchmarks: str
    strengths: str
    weaknesses: str
    gotchas: str
    competitor_comparison: str
    pricing_analysis: str
    who_should_use: str
    who_should_skip: str
    verdict: str


class ReviewDetail(BaseModel):
    """Full review details for editing."""
    id: UUID
    tool_id: UUID
    tool_name: str
    tool_category: str
    rating_id: UUID
    content: ReviewContent
    word_count: int
    reading_time: int
    author: str
    is_published: bool
    created_at: datetime
    updated_at: Optional[datetime]


class SaveDraftRequest(BaseModel):
    """Request to save review draft."""
    id: UUID
    content: ReviewContent


class PublishReviewRequest(BaseModel):
    """Request to publish a review."""
    id: UUID
    content: Optional[ReviewContent] = None


class RatingListItem(BaseModel):
    """Rating item in admin list."""
    id: UUID
    tool_id: UUID
    tool_name: str
    tool_category: str
    rating: str
    one_sentence_take: str
    test_duration_seconds: Optional[int]
    confidence_score: Optional[int]
    tested_at: datetime
    tested_by: str
    has_test_log: bool


class ReviewListItem(BaseModel):
    """Review item in admin list."""
    id: UUID
    tool_id: UUID
    tool_name: str
    tool_category: str
    title: str
    word_count: int
    reading_time: int  # minutes
    preview: str  # first 200 chars
    author: str
    created_at: datetime


class PaginatedRatings(BaseModel):
    """Paginated ratings response."""
    items: List[RatingListItem]
    total: int
    page: int
    limit: int
    pages: int


class PaginatedReviews(BaseModel):
    """Paginated reviews response."""
    items: List[ReviewListItem]
    total: int
    page: int
    limit: int
    pages: int


# ============================================================================
# Authentication Dependency (Placeholder)
# ============================================================================

async def verify_admin(api_key: Optional[str] = None):
    """
    Verify admin authentication.
    
    In production, this would validate Supabase JWT and check admin role.
    For development/testing, we accept any request.
    """
    # TODO: Implement Supabase JWT validation
    # For now, accept all requests for testing
    return True


# ============================================================================
# Ratings Endpoints
# ============================================================================

@router.get(
    "/admin/ratings",
    response_model=PaginatedRatings,
    summary="Get pending ratings",
    description="Get paginated list of ratings (default: unpublished only) with filters"
)
async def get_ratings(
    rating: Optional[str] = Query(None, description="Filter by rating (green/yellow/red)"),
    category: Optional[str] = Query(None, description="Filter by tool category"),
    min_confidence: Optional[int] = Query(None, ge=0, le=100, description="Minimum confidence score"),
    is_published: bool = Query(False, description="Show published ratings"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(25, ge=1, le=100, description="Items per page"),
    _admin: bool = Depends(verify_admin)
):
    """Get paginated list of ratings for admin review."""
    
    try:
        # Build query
        query = db.supabase.table("ratings").select(
            "id, tool_id, rating, one_sentence_take, test_duration_seconds, "
            "confidence_score, tested_at, tested_by, "
            "tools!inner(id, name, category), "
            "test_logs(id)"
        )
        
        # Apply filters
        query = query.eq("is_published", is_published)
        
        if rating:
            query = query.eq("rating", rating)
        
        if category:
            query = query.eq("tools.category", category)
        
        if min_confidence:
            query = query.gte("confidence_score", min_confidence)
        
        # Get total count
        count_query = db.supabase.table("ratings").select("id", count="exact")
        count_query = count_query.eq("is_published", is_published)
        if rating:
            count_query = count_query.eq("rating", rating)
        if category:
            count_query = count_query.eq("tools.category", category)
        if min_confidence:
            count_query = count_query.gte("confidence_score", min_confidence)
        
        count_result = count_query.execute()
        total = count_result.count or 0
        
        # Apply pagination
        offset = (page - 1) * limit
        query = query.range(offset, offset + limit - 1)
        query = query.order("tested_at", desc=True)
        
        result = query.execute()
        
        # Transform data
        items = []
        for row in result.data:
            items.append(RatingListItem(
                id=row['id'],
                tool_id=row['tool_id'],
                tool_name=row['tools']['name'],
                tool_category=row['tools']['category'],
                rating=row['rating'],
                one_sentence_take=row['one_sentence_take'],
                test_duration_seconds=row['test_duration_seconds'],
                confidence_score=row['confidence_score'],
                tested_at=row['tested_at'],
                tested_by=row['tested_by'],
                has_test_log=len(row.get('test_logs', [])) > 0
            ))
        
        pages = (total + limit - 1) // limit
        
        return PaginatedRatings(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages
        )
    
    except Exception as e:
        logger.error(f"Error fetching ratings: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/ratings/approve",
    summary="Approve rating",
    description="Approve a rating for publication"
)
async def approve_rating(
    request: ApproveRequest,
    _admin: bool = Depends(verify_admin)
):
    """Approve a rating (set is_published=true, published_at=NOW())."""
    
    try:
        result = db.supabase.table("ratings").update({
            "is_published": True,
            "published_at": datetime.utcnow().isoformat()
        }).eq("id", str(request.id)).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Rating not found"}
            )
        
        return {"success": True, "id": str(request.id), "message": "Rating approved"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving rating: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/ratings/approve-bulk",
    summary="Bulk approve ratings",
    description="Approve multiple ratings at once"
)
async def approve_ratings_bulk(
    request: BulkApproveRequest,
    _admin: bool = Depends(verify_admin)
):
    """Bulk approve multiple ratings."""
    
    try:
        ids = [str(id) for id in request.ids]
        result = db.supabase.table("ratings").update({
            "is_published": True,
            "published_at": datetime.utcnow().isoformat()
        }).in_("id", ids).execute()
        
        return {
            "success": True,
            "approved_count": len(result.data),
            "message": f"Approved {len(result.data)} ratings"
        }
    
    except Exception as e:
        logger.error(f"Error bulk approving ratings: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/ratings/reject",
    summary="Reject rating",
    description="Reject a rating and set tool status"
)
async def reject_rating(
    request: RejectRequest,
    _admin: bool = Depends(verify_admin)
):
    """Reject a rating and update tool status."""
    
    try:
        # Get rating to find tool_id
        rating_result = db.supabase.table("ratings").select("tool_id").eq("id", str(request.id)).execute()
        
        if not rating_result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Rating not found"}
            )
        
        tool_id = rating_result.data[0]['tool_id']
        
        # Update tool status
        db.supabase.table("tools").update({
            "status": request.set_status_to,
            "metadata": {
                "rejection_reason": request.reason,
                "rejected_at": datetime.utcnow().isoformat()
            }
        }).eq("id", tool_id).execute()
        
        # Optionally delete the rating or mark as rejected
        # For now, just leave it unpublished
        
        return {
            "success": True,
            "id": str(request.id),
            "message": f"Rating rejected, tool status set to {request.set_status_to}"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rejecting rating: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.put(
    "/admin/ratings/edit",
    summary="Edit rating",
    description="Edit rating fields"
)
async def edit_rating(
    request: EditRatingRequest,
    _admin: bool = Depends(verify_admin)
):
    """Edit a rating's fields."""
    
    try:
        update_data = {}
        
        if request.one_sentence_take:
            update_data["one_sentence_take"] = request.one_sentence_take
        
        if request.rating:
            if request.rating not in ["green", "yellow", "red"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"error": "invalid_rating", "message": "Rating must be green, yellow, or red"}
                )
            update_data["rating"] = request.rating
        
        if request.confidence_score is not None:
            update_data["confidence_score"] = request.confidence_score
        
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "no_changes", "message": "No fields to update"}
            )
        
        result = db.supabase.table("ratings").update(update_data).eq("id", str(request.id)).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Rating not found"}
            )
        
        return {"success": True, "id": str(request.id), "message": "Rating updated"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error editing rating: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


# ============================================================================
# Reviews Endpoints
# ============================================================================

@router.get(
    "/admin/reviews",
    response_model=PaginatedReviews,
    summary="Get pending reviews",
    description="Get paginated list of reviews (default: unpublished only) with filters"
)
async def get_reviews(
    category: Optional[str] = Query(None, description="Filter by tool category"),
    min_word_count: Optional[int] = Query(None, ge=0, description="Minimum word count"),
    is_published: bool = Query(False, description="Show published reviews"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(25, ge=1, le=100, description="Items per page"),
    _admin: bool = Depends(verify_admin)
):
    """Get paginated list of reviews for admin review."""
    
    try:
        # Build query
        query = db.supabase.table("reviews").select(
            "id, tool_id, content_markdown, word_count, author, created_at, "
            "tools!inner(id, name, category)"
        )
        
        # Apply filters
        query = query.eq("is_published", is_published)
        
        if category:
            query = query.eq("tools.category", category)
        
        if min_word_count:
            query = query.gte("word_count", min_word_count)
        
        # Get total count
        count_query = db.supabase.table("reviews").select("id", count="exact")
        count_query = count_query.eq("is_published", is_published)
        if category:
            count_query = count_query.eq("tools.category", category)
        if min_word_count:
            count_query = count_query.gte("word_count", min_word_count)
        
        count_result = count_query.execute()
        total = count_result.count or 0
        
        # Apply pagination
        offset = (page - 1) * limit
        query = query.range(offset, offset + limit - 1)
        query = query.order("created_at", desc=True)
        
        result = query.execute()
        
        # Transform data
        items = []
        for row in result.data:
            content = row['content_markdown']
            preview = content[:200] + "..." if len(content) > 200 else content
            
            # Extract title from content (first line/heading)
            title = content.split('\n')[0].replace('#', '').strip()
            if len(title) > 100:
                title = title[:100] + "..."
            
            reading_time = (row['word_count'] or 0) // 200  # 200 words per minute
            if reading_time < 1:
                reading_time = 1
            
            items.append(ReviewListItem(
                id=row['id'],
                tool_id=row['tool_id'],
                tool_name=row['tools']['name'],
                tool_category=row['tools']['category'],
                title=title,
                word_count=row['word_count'] or 0,
                reading_time=reading_time,
                preview=preview,
                author=row['author'],
                created_at=row['created_at']
            ))
        
        pages = (total + limit - 1) // limit
        
        return PaginatedReviews(
            items=items,
            total=total,
            page=page,
            limit=limit,
            pages=pages
        )
    
    except Exception as e:
        logger.error(f"Error fetching reviews: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/reviews/approve",
    summary="Approve review",
    description="Approve a review for publication"
)
async def approve_review(
    request: ApproveRequest,
    _admin: bool = Depends(verify_admin)
):
    """Approve a review (set is_published=true, published_at=NOW())."""
    
    try:
        result = db.supabase.table("reviews").update({
            "is_published": True,
            "published_at": datetime.utcnow().isoformat()
        }).eq("id", str(request.id)).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Review not found"}
            )
        
        return {"success": True, "id": str(request.id), "message": "Review approved"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error approving review: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/reviews/approve-bulk",
    summary="Bulk approve reviews",
    description="Approve multiple reviews at once"
)
async def approve_reviews_bulk(
    request: BulkApproveRequest,
    _admin: bool = Depends(verify_admin)
):
    """Bulk approve multiple reviews."""
    
    try:
        ids = [str(id) for id in request.ids]
        result = db.supabase.table("reviews").update({
            "is_published": True,
            "published_at": datetime.utcnow().isoformat()
        }).in_("id", ids).execute()
        
        return {
            "success": True,
            "approved_count": len(result.data),
            "message": f"Approved {len(result.data)} reviews"
        }
    
    except Exception as e:
        logger.error(f"Error bulk approving reviews: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/reviews/reject",
    summary="Reject review",
    description="Reject a review and optionally delete it"
)
async def reject_review(
    request: RejectRequest,
    _admin: bool = Depends(verify_admin)
):
    """Reject a review."""
    
    try:
        # Get review to find tool_id
        review_result = db.supabase.table("reviews").select("tool_id").eq("id", str(request.id)).execute()
        
        if not review_result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Review not found"}
            )
        
        tool_id = review_result.data[0]['tool_id']
        
        # Update tool metadata with rejection reason
        db.supabase.table("tools").update({
            "metadata": {
                "review_rejection_reason": request.reason,
                "review_rejected_at": datetime.utcnow().isoformat()
            }
        }).eq("id", tool_id).execute()
        
        # Optionally delete the review
        # For now, just leave it unpublished
        
        return {
            "success": True,
            "id": str(request.id),
            "message": "Review rejected"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error rejecting review: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.put(
    "/admin/reviews/edit",
    summary="Edit review",
    description="Edit review content"
)
async def edit_review(
    request: EditReviewRequest,
    _admin: bool = Depends(verify_admin)
):
    """Edit a review's content."""
    
    try:
        result = db.supabase.table("reviews").update({
            "content_markdown": request.content_markdown
        }).eq("id", str(request.id)).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Review not found"}
            )
        
        return {"success": True, "id": str(request.id), "message": "Review updated"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error editing review: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.get(
    "/admin/reviews/{review_id}",
    response_model=ReviewDetail,
    summary="Get review details",
    description="Get full review details for editing (13 sections)"
)
async def get_review_detail(
    review_id: UUID,
    _admin: bool = Depends(verify_admin)
):
    """Get full review details including 13-section content."""
    
    try:
        result = db.supabase.table("reviews").select(
            "id, tool_id, rating_id, content, word_count, author, "
            "is_published, created_at, updated_at, "
            "tools!inner(id, name, category)"
        ).eq("id", str(review_id)).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Review not found"}
            )
        
        row = result.data[0]
        
        # Parse content JSONB
        content_data = row.get('content', {})
        
        # Ensure all 13 sections exist (default to empty strings if missing)
        content = ReviewContent(
            quick_take=content_data.get('quick_take', ''),
            what_it_does=content_data.get('what_it_does', ''),
            installation_timeline=content_data.get('installation_timeline', ''),
            use_cases=content_data.get('use_cases', ''),
            benchmarks=content_data.get('benchmarks', ''),
            strengths=content_data.get('strengths', ''),
            weaknesses=content_data.get('weaknesses', ''),
            gotchas=content_data.get('gotchas', ''),
            competitor_comparison=content_data.get('competitor_comparison', ''),
            pricing_analysis=content_data.get('pricing_analysis', ''),
            who_should_use=content_data.get('who_should_use', ''),
            who_should_skip=content_data.get('who_should_skip', ''),
            verdict=content_data.get('verdict', '')
        )
        
        reading_time = (row['word_count'] or 0) // 200
        if reading_time < 1:
            reading_time = 1
        
        return ReviewDetail(
            id=row['id'],
            tool_id=row['tool_id'],
            tool_name=row['tools']['name'],
            tool_category=row['tools']['category'],
            rating_id=row['rating_id'],
            content=content,
            word_count=row['word_count'] or 0,
            reading_time=reading_time,
            author=row['author'],
            is_published=row['is_published'],
            created_at=row['created_at'],
            updated_at=row.get('updated_at')
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching review detail: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/reviews/{review_id}/draft",
    summary="Save review draft",
    description="Save review changes without publishing (auto-save endpoint)"
)
async def save_review_draft(
    review_id: UUID,
    request: SaveDraftRequest,
    _admin: bool = Depends(verify_admin)
):
    """Save review draft (auto-save, no publishing)."""
    
    try:
        # Convert ReviewContent to dict
        content_dict = request.content.dict()
        
        # Calculate word count from all sections
        total_words = sum(len(str(v).split()) for v in content_dict.values())
        
        result = db.supabase.table("reviews").update({
            "content": content_dict,
            "word_count": total_words,
            "updated_at": datetime.utcnow().isoformat()
        }).eq("id", str(review_id)).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Review not found"}
            )
        
        return {
            "success": True,
            "id": str(review_id),
            "word_count": total_words,
            "message": "Draft saved"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving review draft: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )


@router.post(
    "/admin/reviews/{review_id}/publish",
    summary="Publish review",
    description="Save and publish review (set is_published=true)"
)
async def publish_review(
    review_id: UUID,
    request: PublishReviewRequest,
    _admin: bool = Depends(verify_admin)
):
    """Publish a review (optionally save changes first)."""
    
    try:
        update_data = {
            "is_published": True,
            "published_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # If content provided, save it before publishing
        if request.content:
            content_dict = request.content.dict()
            total_words = sum(len(str(v).split()) for v in content_dict.values())
            update_data["content"] = content_dict
            update_data["word_count"] = total_words
        
        result = db.supabase.table("reviews").update(update_data).eq("id", str(review_id)).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "not_found", "message": "Review not found"}
            )
        
        return {
            "success": True,
            "id": str(review_id),
            "message": "Review published successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error publishing review: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "database_error", "message": str(e)}
        )
