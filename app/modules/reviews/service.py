from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.review import Review
from app.modules.reviews.repository import ReviewRepository
from app.modules.products.repository import ProductRepository

class ReviewService:
    def __init__(self, db: Session):
        self.db = db
        self.review_repo = ReviewRepository(db)
        self.product_repo = ProductRepository(db)
    
    def create_review(self, user_id: int, product_id: int, rating: int, comment: str | None):
        # Check if product exists
        product = self.product_repo.get_product(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        
        # Check if user already reviewed this product
        existing_review = self.review_repo.get_user_review_for_product(user_id, product_id)
        if existing_review:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="You have already reviewed this product. Update your existing review instead."
            )
        
        review = Review(
            user_id=user_id,
            product_id=product_id,
            rating=rating,
            comment=comment
        )
        
        return self.review_repo.create(review)
    
    def update_review(self, user_id: int, review_id: int, rating: int | None, comment: str | None):
        review = self.review_repo.get_by_id(review_id)
        if not review:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
        
        if review.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own reviews")
        
        if rating is not None:
            review.rating = rating
        if comment is not None:
            review.comment = comment
        
        return self.review_repo.update(review)
    
    def delete_review(self, user_id: int, review_id: int):
        review = self.review_repo.get_by_id(review_id)
        if not review:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
        
        if review.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own reviews")
        
        self.review_repo.delete(review)
    
    def get_product_reviews(self, product_id: int, limit: int = None):
        product = self.product_repo.get_product(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        
        reviews = self.review_repo.get_product_reviews(product_id, limit)
        # Add user name to each review
        for review in reviews:
            if review.user:
                review.user_name = review.user.name
        return reviews
    
    def get_product_review_stats(self, product_id: int):
        product = self.product_repo.get_product(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        
        return self.review_repo.get_product_review_stats(product_id)
