import React, { createContext, useContext, useState } from 'react';

const MovieContext = createContext();

export const useMovies = () => {
  const context = useContext(MovieContext);
  if (!context) {
    throw new Error('useMovies must be used within a MovieProvider');
  }
  return context;
};

export const MovieProvider = ({ children }) => {
  const [movies, setMovies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [pagination, setPagination] = useState({
    page: 1,
    limit: 10,
    total: 0,
    totalPages: 0
  });

  const fetchMovies = async (params = {}) => {
    setLoading(true);
    setError(null);

    try {
      const queryParams = new URLSearchParams({
        page: params.page || pagination.page,
        limit: params.limit || pagination.limit,
        ...params
      });

      const response = await fetch(`/api/movies?${queryParams}`);
      
      if (response.ok) {
        const data = await response.json();
        setMovies(data.items);
        setPagination({
          page: data.page,
          limit: data.limit,
          total: data.total,
          totalPages: data.total_pages
        });
      } else {
        throw new Error('Failed to fetch movies');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchMovie = async (id) => {
    try {
      const response = await fetch(`/api/movies/${id}`);
      if (response.ok) {
        return await response.json();
      } else {
        throw new Error('Movie not found');
      }
    } catch (err) {
      throw err;
    }
  };

  const createMovie = async (movieData, token) => {
    try {
      const response = await fetch('/api/movies', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(movieData)
      });

      if (response.ok) {
        return await response.json();
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create movie');
      }
    } catch (err) {
      throw err;
    }
  };

  const deleteMovie = async (id, token) => {
    try {
      const response = await fetch(`/api/movies/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        return true;
      } else {
        throw new Error('Failed to delete movie');
      }
    } catch (err) {
      throw err;
    }
  };

  const fetchMovieRatings = async (movieId, page = 1, limit = 10) => {
    try {
      const response = await fetch(`/api/movies/${movieId}/ratings?page=${page}&limit=${limit}`);
      if (response.ok) {
        return await response.json();
      } else {
        throw new Error('Failed to fetch ratings');
      }
    } catch (err) {
      throw err;
    }
  };

  const createRating = async (movieId, ratingData, token) => {
    try {
      const response = await fetch(`/api/movies/${movieId}/ratings`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(ratingData)
      });

      if (response.ok) {
        return await response.json();
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create rating');
      }
    } catch (err) {
      throw err;
    }
  };

  const deleteRating = async (movieId, token) => {
    try {
      const response = await fetch(`/api/movies/${movieId}/ratings`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        return true;
      } else {
        throw new Error('Failed to delete rating');
      }
    } catch (err) {
      throw err;
    }
  };

  const value = {
    movies,
    loading,
    error,
    pagination,
    fetchMovies,
    fetchMovie,
    createMovie,
    deleteMovie,
    fetchMovieRatings,
    createRating,
    deleteRating,
    setError
  };

  return (
    <MovieContext.Provider value={value}>
      {children}
    </MovieContext.Provider>
  );
};
