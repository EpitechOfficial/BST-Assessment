import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useMovies } from '../contexts/MovieContext';
import StarRating from '../components/StarRating';

const MovieDetail = () => {
  const { id } = useParams();
  const { user, token, isAuthenticated } = useAuth();
  const { fetchMovie, fetchMovieRatings, createRating, deleteRating } = useMovies();
  
  const [movie, setMovie] = useState(null);
  const [ratings, setRatings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [userRating, setUserRating] = useState(null);
  const [ratingForm, setRatingForm] = useState({
    rating: 0,
    review: ''
  });
  const [submittingRating, setSubmittingRating] = useState(false);

  useEffect(() => {
    loadMovieData();
  }, [id]);

  const loadMovieData = async () => {
    try {
      setLoading(true);
      const movieData = await fetchMovie(id);
      setMovie(movieData);
      
      // Load ratings
      const ratingsData = await fetchMovieRatings(id);
      setRatings(ratingsData.items);
      
      // Check if current user has rated this movie
      if (isAuthenticated) {
        const userRatingData = ratingsData.items.find(r => r.user_id === user.id);
        if (userRatingData) {
          setUserRating(userRatingData);
          setRatingForm({
            rating: userRatingData.rating,
            review: userRatingData.review || ''
          });
        }
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRatingSubmit = async (e) => {
    e.preventDefault();
    if (!isAuthenticated) return;
    
    setSubmittingRating(true);
    try {
      await createRating(id, ratingForm, token);
      await loadMovieData(); // Reload to get updated data
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmittingRating(false);
    }
  };

  const handleRatingDelete = async () => {
    if (!isAuthenticated) return;
    
    try {
      await deleteRating(id, token);
      setUserRating(null);
      setRatingForm({ rating: 0, review: '' });
      await loadMovieData(); // Reload to get updated data
    } catch (err) {
      setError(err.message);
    }
  };

  const handleRatingChange = (rating) => {
    setRatingForm(prev => ({ ...prev, rating }));
  };

  const handleReviewChange = (e) => {
    setRatingForm(prev => ({ ...prev, review: e.target.value }));
  };

  if (loading) {
    return <div className="loading">Loading movie details...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  if (!movie) {
    return <div className="error">Movie not found</div>;
  }

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <h1 className="card-title">{movie.title}</h1>
        </div>
        
        <div className="movie-details">
          <p><strong>Genre:</strong> {movie.genre}</p>
          <p><strong>Release Year:</strong> {movie.release_year}</p>
          <p><strong>Description:</strong> {movie.description || 'No description available'}</p>
          
          <div className="rating-summary">
            <StarRating rating={Math.round(movie.ratings_avg)} readOnly />
            <span className="rating-text">
              {movie.ratings_avg.toFixed(1)} average rating ({movie.ratings_count} ratings)
            </span>
          </div>
        </div>
      </div>

      {/* Rating Form */}
      {isAuthenticated && (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              {userRating ? 'Update Your Rating' : 'Rate This Movie'}
            </h3>
          </div>
          
          <form onSubmit={handleRatingSubmit}>
            <div className="form-group">
              <label className="form-label">Your Rating</label>
              <StarRating
                rating={ratingForm.rating}
                onRatingChange={handleRatingChange}
              />
            </div>
            
            <div className="form-group">
              <label className="form-label">Review (Optional)</label>
              <textarea
                value={ratingForm.review}
                onChange={handleReviewChange}
                placeholder="Write your review..."
                className="form-textarea"
              />
            </div>
            
            <div className="form-group">
              <button
                type="submit"
                disabled={submittingRating || ratingForm.rating === 0}
                className="btn btn-primary"
              >
                {submittingRating ? 'Submitting...' : (userRating ? 'Update Rating' : 'Submit Rating')}
              </button>
              
              {userRating && (
                <button
                  type="button"
                  onClick={handleRatingDelete}
                  className="btn btn-danger"
                  style={{ marginLeft: '10px' }}
                >
                  Delete Rating
                </button>
              )}
            </div>
          </form>
        </div>
      )}

      {/* Ratings List */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Reviews ({ratings.length})</h3>
        </div>
        
        {ratings.length === 0 ? (
          <p>No reviews yet. Be the first to rate this movie!</p>
        ) : (
          <div className="ratings-list">
            {ratings.map(rating => (
              <div key={rating.id} className="rating-item" style={{ 
                borderBottom: '1px solid #eee', 
                paddingBottom: '15px', 
                marginBottom: '15px' 
              }}>
                <div className="rating-header" style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center',
                  marginBottom: '10px'
                }}>
                  <div>
                    <strong>{rating.user.username}</strong>
                    <StarRating rating={rating.rating} readOnly />
                  </div>
                  <small style={{ color: '#666' }}>
                    {new Date(rating.created_at).toLocaleDateString()}
                  </small>
                </div>
                
                {rating.review && (
                  <p style={{ margin: 0 }}>{rating.review}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
      
      <div style={{ textAlign: 'center', marginTop: '20px' }}>
        <Link to="/" className="btn btn-secondary">Back to Movies</Link>
      </div>
    </div>
  );
};

export default MovieDetail;
