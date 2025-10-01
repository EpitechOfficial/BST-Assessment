from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from database import get_db
from models import Movie, User
from routers.auth import get_current_user

router = APIRouter()

# Pydantic models
class MovieCreate(BaseModel):
    title: str
    genre: str
    release_year: int
    description: Optional[str] = None

class MovieResponse(BaseModel):
    id: int
    title: str
    genre: str
    release_year: int
    description: Optional[str]
    created_by: int
    created_at: str
    ratings_count: int
    ratings_avg: float

class PaginatedResponse(BaseModel):
    items: List[MovieResponse]
    page: int
    limit: int
    total: int
    total_pages: int

@router.post("/", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
async def create_movie(
    movie_data: MovieCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new movie (protected)"""
    
    # Validate release year
    current_year = datetime.now().year
    if movie_data.release_year < 1800 or movie_data.release_year > current_year + 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Release year must be between 1800 and {current_year + 5}"
        )
    
    # Check if movie with same title and year already exists
    existing_movie = db.query(Movie).filter(
        and_(
            Movie.title == movie_data.title,
            Movie.release_year == movie_data.release_year
        )
    ).first()
    
    if existing_movie:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A movie with this title and release year already exists"
        )
    
    # Create new movie
    movie = Movie(
        title=movie_data.title,
        genre=movie_data.genre,
        release_year=movie_data.release_year,
        description=movie_data.description,
        created_by=current_user.id
    )
    
    db.add(movie)
    db.commit()
    db.refresh(movie)
    
    return MovieResponse(**movie.to_dict())

@router.get("/", response_model=PaginatedResponse)
async def list_movies(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    genre: Optional[str] = Query(None, description="Filter by genre"),
    min_year: Optional[int] = Query(None, ge=1800, description="Minimum release year"),
    max_year: Optional[int] = Query(None, le=2030, description="Maximum release year"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    db: Session = Depends(get_db)
):
    """List movies with optional filtering and pagination"""
    
    # Build query
    query = db.query(Movie)
    
    # Apply filters
    if genre:
        query = query.filter(Movie.genre.ilike(f"%{genre}%"))
    
    if min_year:
        query = query.filter(Movie.release_year >= min_year)
    
    if max_year:
        query = query.filter(Movie.release_year <= max_year)
    
    if search:
        query = query.filter(
            or_(
                Movie.title.ilike(f"%{search}%"),
                Movie.description.ilike(f"%{search}%")
            )
        )
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    movies = query.offset(offset).limit(limit).all()
    
    # Calculate total pages
    total_pages = (total + limit - 1) // limit
    
    return PaginatedResponse(
        items=[MovieResponse(**movie.to_dict()) for movie in movies],
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages
    )

@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(movie_id: int, db: Session = Depends(get_db)):
    """Get movie details by ID"""
    
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found"
        )
    
    return MovieResponse(**movie.to_dict())

@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_movie(
    movie_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a movie (protected - only creator can delete)"""
    
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Movie not found"
        )
    
    # Check if current user is the creator
    if movie.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete movies you created"
        )
    
    db.delete(movie)
    db.commit()
    
    return None
