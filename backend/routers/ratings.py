from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import Rating, Movie, User
from routers.auth import get_current_user

router = APIRouter()

# Pydantic models
class RatingCreate(BaseModel):
    rating: int
    review: Optional[str] = None

class RatingResponse(BaseModel):
    id: int
    movie_id: int
    user_id: int
    rating: int
    review: Optional[str]
    created_at: str
    updated_at: str
    user: Optional[dict]

class PaginatedRatingResponse(BaseModel):
    items: List[RatingResponse]
    page: int
    limit: int
    total: int
    total_pages: int

def update_movie_ratings_stats(db: Session, movie_id: int):
    """Update denormalized rating statistics for a movie"""
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        return
    
    # Calculate new stats
    ratings_query = db.query(Rating).filter(Rating.movie_id == movie_id)
    ratings_count = ratings_query.count()
    ratings_avg = ratings_query.with_entities(func.avg(Rating.rating)).scalar() or 0.0
    
    # Update movie
    movie.ratings_count = ratings_count
    movie.ratings_avg = float(ratings_avg)
    
    db.commit()

@router.post("/movies/{movie_id}/ratings", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
async def create_or_update_rating(
    movie_id: int,
    rating_data: RatingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add or update a rating for a movie (protected)"""
    
    # Validate rating
    if rating_data.rating < 1 or rating_data.rating > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rating must be between 1 and 5"
        )
    
    # Check if movie exists
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found"
        )
    
    # Check if user already rated this movie
    existing_rating = db.query(Rating).filter(
        Rating.movie_id == movie_id,
        Rating.user_id == current_user.id
    ).first()
    
    if existing_rating:
        # Update existing rating
        existing_rating.rating = rating_data.rating
        existing_rating.review = rating_data.review
        db.commit()
        db.refresh(existing_rating)
        
        # Update movie stats
        update_movie_ratings_stats(db, movie_id)
        
        return RatingResponse(**existing_rating.to_dict())
    else:
        # Create new rating
        rating = Rating(
            movie_id=movie_id,
            user_id=current_user.id,
            rating=rating_data.rating,
            review=rating_data.review
        )
        
        db.add(rating)
        db.commit()
        db.refresh(rating)
        
        # Update movie stats
        update_movie_ratings_stats(db, movie_id)
        
        return RatingResponse(**rating.to_dict())

@router.get("/movies/{movie_id}/ratings", response_model=PaginatedRatingResponse)
async def list_movie_ratings(
    movie_id: int,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """List ratings for a specific movie (paginated)"""
    
    # Check if movie exists
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found"
        )
    
    # Build query
    query = db.query(Rating).filter(Rating.movie_id == movie_id)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    ratings = query.offset(offset).limit(limit).all()
    
    # Calculate total pages
    total_pages = (total + limit - 1) // limit
    
    return PaginatedRatingResponse(
        items=[RatingResponse(**rating.to_dict()) for rating in ratings],
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages
    )

@router.get("/users/{user_id}/ratings", response_model=PaginatedRatingResponse)
async def list_user_ratings(
    user_id: int,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """List ratings by a specific user (paginated)"""
    
    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Build query
    query = db.query(Rating).filter(Rating.user_id == user_id)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    ratings = query.offset(offset).limit(limit).all()
    
    # Calculate total pages
    total_pages = (total + limit - 1) // limit
    
    return PaginatedRatingResponse(
        items=[RatingResponse(**rating.to_dict()) for rating in ratings],
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages
    )

@router.delete("/movies/{movie_id}/ratings", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_rating(
    movie_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete user's rating for a movie (protected)"""
    
    # Find user's rating for this movie
    rating = db.query(Rating).filter(
        Rating.movie_id == movie_id,
        Rating.user_id == current_user.id
    ).first()
    
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rating not found"
        )
    
    db.delete(rating)
    db.commit()
    
    # Update movie stats
    update_movie_ratings_stats(db, movie_id)
    
    return None
