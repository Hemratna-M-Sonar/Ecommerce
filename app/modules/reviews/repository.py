from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.review import Review

class ReviewRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, review: Review):
        self.db.add(review)
        self.db.commit()
        self.db.refresh(review)
        return review
    
    def get_by_id(self, review_id: int):
        return self.db.query(Review).filter(Review.id == review_id).first()
    
    def get_user_review_for_product(self, user_id: int, product_id: int):
        return (
            self.db.query(Review)
            .filter(Review.user_id == user_id, Review.product_id == product_id)
            .first()
        )
    
    def get_product_reviews(self, product_id: int, limit: int = None):
        query = self.db.query(Review).filter(Review.product_id == product_id).order_by(Review.created_at.desc())
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def get_product_review_stats(self, product_id: int):
        reviews = self.db.query(Review).filter(Review.product_id == product_id).all()
        
        if not reviews:
            return {
                "average_rating": 0.0,
                "total_reviews": 0,
                "rating_distribution": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            }
        
        total = len(reviews)
        average = sum(r.rating for r in reviews) / total
        
        distribution = {i: 0 for i in range(1, 6)}
        for review in reviews:
            distribution[review.rating] += 1
        
        return {
            "average_rating": round(average, 2),
            "total_reviews": total,
            "rating_distribution": distribution
        }
    
    def update(self, review: Review):
        self.db.commit()
        self.db.refresh(review)
        return review
    
    def delete(self, review: Review):
        self.db.delete(review)
        self.db.commit()
