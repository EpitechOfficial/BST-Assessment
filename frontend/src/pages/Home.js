import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useMovies } from '../contexts/MovieContext';
import StarRating from '../components/StarRating';

const Home = () => {
  const { movies, loading, error, pagination, fetchMovies, setError } = useMovies();
  const [filters, setFilters] = useState({
    search: '',
    genre: '',
    min_year: '',
    max_year: ''
  });

  useEffect(() => {
    fetchMovies();
  }, []);

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSearch = () => {
    const params = {};
    if (filters.search) params.search = filters.search;
    if (filters.genre) params.genre = filters.genre;
    if (filters.min_year) params.min_year = parseInt(filters.min_year);
    if (filters.max_year) params.max_year = parseInt(filters.max_year);
    
    fetchMovies(params);
  };

  const handlePageChange = (page) => {
    const params = { page };
    if (filters.search) params.search = filters.search;
    if (filters.genre) params.genre = filters.genre;
    if (filters.min_year) params.min_year = parseInt(filters.min_year);
    if (filters.max_year) params.max_year = parseInt(filters.max_year);
    
    fetchMovies(params);
  };

  const clearFilters = () => {
    setFilters({
      search: '',
      genre: '',
      min_year: '',
      max_year: ''
    });
    fetchMovies();
  };

  if (loading) {
    return <div className="loading">Loading movies...</div>;
  }

  return (
    <div>
      <h1>Movie Rating Platform</h1>
      
      {/* Filters */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Search & Filter Movies</h3>
        </div>
        
        <div className="filters">
          <div className="filter-group">
            <label className="form-label">Search</label>
            <input
              type="text"
              name="search"
              value={filters.search}
              onChange={handleFilterChange}
              placeholder="Search by title or description"
              className="form-input"
            />
          </div>
          
          <div className="filter-group">
            <label className="form-label">Genre</label>
            <select
              name="genre"
              value={filters.genre}
              onChange={handleFilterChange}
              className="form-select"
            >
              <option value="">All Genres</option>
              <option value="Action">Action</option>
              <option value="Comedy">Comedy</option>
              <option value="Drama">Drama</option>
              <option value="Horror">Horror</option>
              <option value="Sci-Fi">Sci-Fi</option>
              <option value="Romance">Romance</option>
              <option value="Thriller">Thriller</option>
              <option value="Animation">Animation</option>
            </select>
          </div>
          
          <div className="filter-group">
            <label className="form-label">Min Year</label>
            <input
              type="number"
              name="min_year"
              value={filters.min_year}
              onChange={handleFilterChange}
              placeholder="Min year"
              className="form-input"
            />
          </div>
          
          <div className="filter-group">
            <label className="form-label">Max Year</label>
            <input
              type="number"
              name="max_year"
              value={filters.max_year}
              onChange={handleFilterChange}
              placeholder="Max year"
              className="form-input"
            />
          </div>
          
          <div className="filter-group">
            <button className="btn btn-primary" onClick={handleSearch}>
              Search
            </button>
            <button className="btn btn-secondary" onClick={clearFilters}>
              Clear
            </button>
          </div>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      {/* Movies List */}
      <div className="movies-grid">
        {movies.map(movie => (
          <div key={movie.id} className="card">
            <div className="card-header">
              <h3 className="card-title">
                <Link to={`/movies/${movie.id}`}>{movie.title}</Link>
              </h3>
            </div>
            
            <div className="movie-info">
              <p><strong>Genre:</strong> {movie.genre}</p>
              <p><strong>Year:</strong> {movie.release_year}</p>
              <p><strong>Description:</strong> {movie.description || 'No description available'}</p>
              
              <div className="rating-info">
                <StarRating rating={Math.round(movie.ratings_avg)} readOnly />
                <span className="rating-text">
                  {movie.ratings_avg.toFixed(1)} ({movie.ratings_count} ratings)
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Pagination */}
      {pagination.totalPages > 1 && (
        <div className="pagination">
          <button
            onClick={() => handlePageChange(pagination.page - 1)}
            disabled={pagination.page === 1}
          >
            Previous
          </button>
          
          {Array.from({ length: pagination.totalPages }, (_, i) => i + 1).map(page => (
            <button
              key={page}
              onClick={() => handlePageChange(page)}
              className={page === pagination.page ? 'active' : ''}
            >
              {page}
            </button>
          ))}
          
          <button
            onClick={() => handlePageChange(pagination.page + 1)}
            disabled={pagination.page === pagination.totalPages}
          >
            Next
          </button>
        </div>
      )}

      <div className="pagination-info">
        Showing {movies.length} of {pagination.total} movies
      </div>
    </div>
  );
};

export default Home;
