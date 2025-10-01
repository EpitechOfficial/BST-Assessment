import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useMovies } from '../contexts/MovieContext';

const AddMovie = () => {
  const [formData, setFormData] = useState({
    title: '',
    genre: '',
    release_year: '',
    description: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { token } = useAuth();
  const { createMovie } = useMovies();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    // Validate form
    if (!formData.title.trim()) {
      setError('Title is required');
      setLoading(false);
      return;
    }

    if (!formData.genre.trim()) {
      setError('Genre is required');
      setLoading(false);
      return;
    }

    if (!formData.release_year || formData.release_year < 1800 || formData.release_year > new Date().getFullYear() + 5) {
      setError('Please enter a valid release year');
      setLoading(false);
      return;
    }

    try {
      const movieData = {
        title: formData.title.trim(),
        genre: formData.genre.trim(),
        release_year: parseInt(formData.release_year),
        description: formData.description.trim() || null
      };

      await createMovie(movieData, token);
      navigate('/');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card" style={{ maxWidth: '600px', margin: '50px auto' }}>
      <div className="card-header">
        <h2 className="card-title">Add New Movie</h2>
      </div>
      
      <form onSubmit={handleSubmit}>
        {error && <div className="error">{error}</div>}
        
        <div className="form-group">
          <label className="form-label">Title *</label>
          <input
            type="text"
            name="title"
            value={formData.title}
            onChange={handleChange}
            required
            className="form-input"
            placeholder="Enter movie title"
          />
        </div>
        
        <div className="form-group">
          <label className="form-label">Genre *</label>
          <select
            name="genre"
            value={formData.genre}
            onChange={handleChange}
            required
            className="form-select"
          >
            <option value="">Select a genre</option>
            <option value="Action">Action</option>
            <option value="Comedy">Comedy</option>
            <option value="Drama">Drama</option>
            <option value="Horror">Horror</option>
            <option value="Sci-Fi">Sci-Fi</option>
            <option value="Romance">Romance</option>
            <option value="Thriller">Thriller</option>
            <option value="Animation">Animation</option>
            <option value="Documentary">Documentary</option>
            <option value="Fantasy">Fantasy</option>
            <option value="Mystery">Mystery</option>
            <option value="Other">Other</option>
          </select>
        </div>
        
        <div className="form-group">
          <label className="form-label">Release Year *</label>
          <input
            type="number"
            name="release_year"
            value={formData.release_year}
            onChange={handleChange}
            required
            min="1800"
            max={new Date().getFullYear() + 5}
            className="form-input"
            placeholder="Enter release year"
          />
        </div>
        
        <div className="form-group">
          <label className="form-label">Description</label>
          <textarea
            name="description"
            value={formData.description}
            onChange={handleChange}
            className="form-textarea"
            placeholder="Enter movie description (optional)"
            rows="4"
          />
        </div>
        
        <div className="form-group">
          <button
            type="submit"
            disabled={loading}
            className="btn btn-primary"
            style={{ width: '100%' }}
          >
            {loading ? 'Adding Movie...' : 'Add Movie'}
          </button>
        </div>
      </form>
      
      <div style={{ textAlign: 'center', marginTop: '20px' }}>
        <button
          onClick={() => navigate('/')}
          className="btn btn-secondary"
        >
          Cancel
        </button>
      </div>
    </div>
  );
};

export default AddMovie;
