from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.modules.reviews.schemas import ReviewCreate, ReviewUpdate, ReviewResponse, ProductReviewStats
from app.modules.reviews.service import ReviewService

router = APIRouter(prefix="/reviews", tags=["Reviews"])

@router.post("/", response_model=ReviewResponse)
def create_review(
    payload: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = ReviewService(db)
    review = service.create_review(
        current_user.id,
        payload.product_id,
        payload.rating,
        payload.comment
    )
    if review.user:
        review.user_name = review.user.name
    return review

@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int,
    payload: ReviewUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = ReviewService(db)
    review = service.update_review(
        current_user.id,
        review_id,
        payload.rating,
        payload.comment
    )
    if review.user:
        review.user_name = review.user.name
    return review

@router.delete("/{review_id}")
def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    service = ReviewService(db)
    service.delete_review(current_user.id, review_id)
    return {"message": "Review deleted"}

@router.get("/product/{product_id}", response_model=list[ReviewResponse])
def get_product_reviews(
    product_id: int,
    limit: int = Query(None, ge=1, le=100),
    db: Session = Depends(get_db)
):
    service = ReviewService(db)
    reviews = service.get_product_reviews(product_id, limit)
    return reviews

@router.get("/product/{product_id}/stats", response_model=ProductReviewStats)
def get_product_review_stats(
    product_id: int,
    db: Session = Depends(get_db)
):
    service = ReviewService(db)
    return service.get_product_review_stats(product_id)
