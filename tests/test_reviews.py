import pytest
from fastapi import status
from sqlalchemy.orm import Session

from app.modules.reviews.service import ReviewService
from app.modules.reviews.repository import ReviewRepository
from app.models.review import Review


class TestReviewRepository:
    """Tests for ReviewRepository."""
    
    def test_create_review(self, db: Session, test_user, test_product):
        """Test creating a review."""
        repo = ReviewRepository(db)
        review = Review(
            user_id=test_user.id,
            product_id=test_product.id,
            rating=5,
            comment="Great product!"
        )
        created = repo.create(review)
        assert created.id is not None
        assert created.rating == 5
    
    def test_get_by_id(self, db: Session, test_user, test_product):
        """Test getting review by ID."""
        repo = ReviewRepository(db)
        review = Review(
            user_id=test_user.id,
            product_id=test_product.id,
            rating=4,
            comment="Good"
        )
        db.add(review)
        db.commit()
        
        found = repo.get_by_id(review.id)
        assert found.id == review.id
    
    def test_get_user_review_for_product(self, db: Session, test_user, test_product):
        """Test getting user's review for a product."""
        repo = ReviewRepository(db)
        review = Review(
            user_id=test_user.id,
            product_id=test_product.id,
            rating=5,
            comment="Excellent"
        )
        db.add(review)
        db.commit()
        
        found = repo.get_user_review_for_product(test_user.id, test_product.id)
        assert found.id == review.id
    
    def test_get_product_reviews(self, db: Session, test_user, test_product):
        """Test getting all reviews for a product."""
        repo = ReviewRepository(db)
        # Create multiple reviews
        review1 = Review(
            user_id=test_user.id,
            product_id=test_product.id,
            rating=5,
            comment="Great"
        )
        db.add(review1)
        
        # Create another user and review
        from app.models.user import User
        other_user = User(
            email="other@example.com",
            password_hash="hash",
            name="Other User"
        )
        db.add(other_user)
        db.flush()
        
        review2 = Review(
            user_id=other_user.id,
            product_id=test_product.id,
            rating=4,
            comment="Good"
        )
        db.add(review2)
        db.commit()
        
        reviews = repo.get_product_reviews(test_product.id)
        assert len(reviews) == 2
    
    def test_get_product_review_stats(self, db: Session, test_user, test_product):
        """Test getting product review statistics."""
        repo = ReviewRepository(db)
        # Create reviews with different ratings
        for rating in [5, 5, 4, 3, 2]:
            review = Review(
                user_id=test_user.id,
                product_id=test_product.id,
                rating=rating,
                comment=f"Rating {rating}"
            )
            db.add(review)
        db.commit()
        
        stats = repo.get_product_review_stats(test_product.id)
        assert stats["total_reviews"] == 5
        assert stats["average_rating"] > 0
        assert len(stats["rating_distribution"]) == 5
    
    def test_get_product_review_stats_no_reviews(self, db: Session, test_product):
        """Test getting stats for product with no reviews."""
        repo = ReviewRepository(db)
        stats = repo.get_product_review_stats(test_product.id)
        assert stats["total_reviews"] == 0
        assert stats["average_rating"] == 0.0
    
    def test_update_review(self, db: Session, test_user, test_product):
        """Test updating a review."""
        repo = ReviewRepository(db)
        review = Review(
            user_id=test_user.id,
            product_id=test_product.id,
            rating=3,
            comment="Average"
        )
        db.add(review)
        db.commit()
        
        review.rating = 5
        review.comment = "Actually great!"
        updated = repo.update(review)
        assert updated.rating == 5
        assert updated.comment == "Actually great!"
    
    def test_delete_review(self, db: Session, test_user, test_product):
        """Test deleting a review."""
        repo = ReviewRepository(db)
        review = Review(
            user_id=test_user.id,
            product_id=test_product.id,
            rating=4,
            comment="Good"
        )
        db.add(review)
        db.commit()
        
        review_id = review.id
        repo.delete(review)
        
        # Verify deleted
        found = repo.get_by_id(review_id)
        assert found is None


class TestReviewService:
    """Tests for ReviewService."""
    
    def test_create_review_success(self, db: Session, test_user, test_product):
        """Test successful review creation."""
        service = ReviewService(db)
        review = service.create_review(
            test_user.id,
            test_product.id,
            5,
            "Excellent product!"
        )
        assert review.id is not None
        assert review.rating == 5
        assert review.comment == "Excellent product!"
    
    def test_create_review_product_not_found(self, db: Session, test_user):
        """Test creating review for non-existent product."""
        service = ReviewService(db)
        with pytest.raises(Exception) as exc_info:
            service.create_review(test_user.id, 99999, 5, "Comment")
        assert "not found" in str(exc_info.value).lower()
    
    def test_create_review_duplicate(self, db: Session, test_user, test_product):
        """Test creating duplicate review."""
        service = ReviewService(db)
        # Create first review
        service.create_review(test_user.id, test_product.id, 5, "First review")
        
        # Try to create another review
        with pytest.raises(Exception) as exc_info:
            service.create_review(test_user.id, test_product.id, 4, "Second review")
        assert "already reviewed" in str(exc_info.value).lower()
    
    def test_update_review_success(self, db: Session, test_user, test_product):
        """Test successful review update."""
        service = ReviewService(db)
        # Create review first
        review = service.create_review(
            test_user.id,
            test_product.id,
            3,
            "Average"
        )
        
        # Update review
        updated = service.update_review(
            test_user.id,
            review.id,
            5,
            "Actually great!"
        )
        assert updated.rating == 5
        assert updated.comment == "Actually great!"
    
    def test_update_review_not_found(self, db: Session, test_user):
        """Test updating non-existent review."""
        service = ReviewService(db)
        with pytest.raises(Exception) as exc_info:
            service.update_review(test_user.id, 99999, 5, "Comment")
        assert "not found" in str(exc_info.value).lower()
    
    def test_update_review_unauthorized(self, db: Session, test_user, test_product):
        """Test updating another user's review."""
        service = ReviewService(db)
        # Create review
        review = service.create_review(
            test_user.id,
            test_product.id,
            5,
            "Great"
        )
        
        # Create another user
        from app.models.user import User
        other_user = User(
            email="other@example.com",
            password_hash="hash",
            name="Other User"
        )
        db.add(other_user)
        db.commit()
        
        # Try to update review as other user
        with pytest.raises(Exception) as exc_info:
            service.update_review(other_user.id, review.id, 1, "Bad")
        assert "only update your own" in str(exc_info.value).lower()
    
    def test_delete_review_success(self, db: Session, test_user, test_product):
        """Test successful review deletion."""
        service = ReviewService(db)
        review = service.create_review(
            test_user.id,
            test_product.id,
            4,
            "Good"
        )
        
        service.delete_review(test_user.id, review.id)
        
        # Verify deleted
        repo = ReviewRepository(db)
        found = repo.get_by_id(review.id)
        assert found is None
    
    def test_delete_review_unauthorized(self, db: Session, test_user, test_product):
        """Test deleting another user's review."""
        service = ReviewService(db)
        review = service.create_review(
            test_user.id,
            test_product.id,
            5,
            "Great"
        )
        
        # Create another user
        from app.models.user import User
        other_user = User(
            email="other@example.com",
            password_hash="hash",
            name="Other User"
        )
        db.add(other_user)
        db.commit()
        
        with pytest.raises(Exception) as exc_info:
            service.delete_review(other_user.id, review.id)
        assert "only delete your own" in str(exc_info.value).lower()
    
    def test_get_product_reviews(self, db: Session, test_user, test_product):
        """Test getting product reviews."""
        service = ReviewService(db)
        # Create multiple reviews
        service.create_review(test_user.id, test_product.id, 5, "Great")
        
        # Create another user and review
        from app.models.user import User
        other_user = User(
            email="other@example.com",
            password_hash="hash",
            name="Other User"
        )
        db.add(other_user)
        db.commit()
        
        review2 = Review(
            user_id=other_user.id,
            product_id=test_product.id,
            rating=4,
            comment="Good"
        )
        db.add(review2)
        db.commit()
        
        reviews = service.get_product_reviews(test_product.id)
        assert len(reviews) == 2
    
    def test_get_product_review_stats(self, db: Session, test_user, test_product):
        """Test getting product review statistics."""
        service = ReviewService(db)
        # Create reviews
        for rating in [5, 5, 4, 3]:
            review = Review(
                user_id=test_user.id,
                product_id=test_product.id,
                rating=rating,
                comment=f"Rating {rating}"
            )
            db.add(review)
        db.commit()
        
        stats = service.get_product_review_stats(test_product.id)
        assert stats["total_reviews"] == 4
        assert stats["average_rating"] > 0
        assert 5 in stats["rating_distribution"]


class TestReviewsAPI:
    """Tests for Reviews API endpoints."""
    
    def test_create_review(self, client, auth_headers, test_product):
        """Test creating a review via API."""
        response = client.post(
            "/api/v1/reviews/",
            headers=auth_headers,
            json={
                "product_id": test_product.id,
                "rating": 5,
                "comment": "Excellent product!"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["rating"] == 5
        assert data["comment"] == "Excellent product!"
    
    def test_create_review_invalid_rating(self, client, auth_headers, test_product):
        """Test creating review with invalid rating."""
        response = client.post(
            "/api/v1/reviews/",
            headers=auth_headers,
            json={
                "product_id": test_product.id,
                "rating": 6,  # Invalid, should be 1-5
                "comment": "Comment"
            }
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_update_review(self, client, auth_headers, db, test_user, test_product):
        """Test updating a review via API."""
        # Create review first
        from app.modules.reviews.service import ReviewService
        service = ReviewService(db)
        review = service.create_review(
            test_user.id,
            test_product.id,
            3,
            "Average"
        )
        
        response = client.put(
            f"/api/v1/reviews/{review.id}",
            headers=auth_headers,
            json={
                "rating": 5,
                "comment": "Actually great!"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["rating"] == 5
    
    def test_delete_review(self, client, auth_headers, db, test_user, test_product):
        """Test deleting a review via API."""
        # Create review first
        from app.modules.reviews.service import ReviewService
        service = ReviewService(db)
        review = service.create_review(
            test_user.id,
            test_product.id,
            4,
            "Good"
        )
        
        response = client.delete(
            f"/api/v1/reviews/{review.id}",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
    
    def test_get_product_reviews(self, client, db, test_user, test_product):
        """Test getting product reviews."""
        # Create reviews
        from app.modules.reviews.service import ReviewService
        service = ReviewService(db)
        service.create_review(test_user.id, test_product.id, 5, "Great")
        
        response = client.get(f"/api/v1/reviews/product/{test_product.id}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
    
    def test_get_product_review_stats(self, client, db, test_user, test_product):
        """Test getting product review statistics."""
        # Create reviews
        from app.modules.reviews.service import ReviewService
        service = ReviewService(db)
        service.create_review(test_user.id, test_product.id, 5, "Great")
        
        response = client.get(f"/api/v1/reviews/product/{test_product.id}/stats")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "average_rating" in data
        assert "total_reviews" in data
        assert "rating_distribution" in data
