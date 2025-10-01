# Movie Rating Platform

A full-stack movie rating platform built with FastAPI (Python backend) and React (frontend). This project demonstrates modern web development practices including JWT authentication, RESTful API design, responsive UI, and comprehensive testing.

## 🎬 Features

- **User Authentication**: Secure JWT-based authentication with registration and login
- **Movie Management**: Add, view, and delete movies with detailed information
- **Rating System**: Rate movies 1-5 stars with optional review text
- **Search & Filter**: Find movies by title, genre, release year, and description
- **Pagination**: Efficient data loading with paginated results
- **Responsive Design**: Modern, mobile-friendly user interface
- **Real-time Updates**: Instant rating updates and movie statistics

## 📁 Project Structure

```
BTS/
├── backend/                    # FastAPI backend
│   ├── alembic/               # Database migrations
│   ├── routers/               # API route handlers
│   ├── main.py                # FastAPI application entry point
│   ├── database.py            # Database configuration
│   ├── models.py              # SQLAlchemy models
│   ├── test_main.py           # Backend tests
│   ├── requirements.txt       # Python dependencies
│   └── alembic.ini           # Alembic configuration
├── frontend/                   # React frontend
│   ├── public/                # Static assets
│   ├── src/
│   │   ├── components/        # Reusable React components
│   │   ├── contexts/          # React context providers
│   │   ├── pages/             # Page components
│   │   ├── App.js             # Main app component
│   │   └── index.js           # React entry point
│   ├── package.json           # Node.js dependencies
│   └── README.md              # Frontend documentation
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+ 
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```

6. **Start the development server:**
   ```bash
   uvicorn main:app --reload
   ```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```

The app will be available at `http://localhost:3000`

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info (protected)

### Movies
- `GET /api/movies` - List movies with filtering/pagination
- `POST /api/movies` - Create new movie (protected)
- `GET /api/movies/{id}` - Get movie details
- `DELETE /api/movies/{id}` - Delete movie (protected, creator only)

### Ratings
- `POST /api/movies/{id}/ratings` - Add/update rating (protected)
- `GET /api/movies/{id}/ratings` - List movie ratings (paginated)
- `GET /api/users/{id}/ratings` - List user ratings (paginated)
- `DELETE /api/movies/{id}/ratings` - Delete user's rating (protected)

### Query Parameters for Movies List
- `page` - Page number (default: 1)
- `limit` - Items per page (default: 10, max: 100)
- `genre` - Filter by genre
- `min_year` - Minimum release year
- `max_year` - Maximum release year
- `search` - Search in title and description

## 🏗️ Architecture & Design Decisions

### Backend Technology Choices

**FastAPI** - Modern, fast web framework with automatic OpenAPI documentation
- Built-in data validation with Pydantic
- Automatic interactive API docs
- Type hints throughout
- High performance with async support

**SQLAlchemy** - Robust ORM with excellent Python integration
- Alembic for database migrations
- Relationship management
- Query optimization
- Database-agnostic design

**SQLite** - Simple embedded database for development
- Zero configuration
- Easy to switch to PostgreSQL for production
- Perfect for development and testing

**JWT Authentication** - Stateless authentication suitable for SPAs
- No server-side session storage needed
- Scalable across multiple servers
- Secure token-based authentication

### Frontend Technology Choices

**React** - Industry standard with excellent ecosystem
- Component-based architecture
- Hooks for state management
- Large community and ecosystem
- Excellent developer tools

**React Router** - Declarative routing for SPAs
- Client-side navigation
- Protected routes
- URL-based state management

**Context API** - Lightweight state management
- No external dependencies
- Perfect for auth and global state
- Simple and effective for this scale

**Fetch API** - Native browser API for HTTP requests
- No external dependencies
- Modern promise-based API
- Built-in browser support

### Database Design

**Denormalized Fields** - `ratings_count` and `ratings_avg` stored on movies table
- **Pros**: Fast queries, no complex joins needed
- **Cons**: Data consistency requires careful management
- **Solution**: Update triggers and transaction management

**Indexes** - Strategic indexing on frequently queried fields
- `genre`, `release_year`, `title` for filtering
- `email`, `username` for authentication
- Foreign keys for relationships

**Relationships** - Proper foreign key constraints
- Cascade deletes for data integrity
- User-Movie-Rating relationships
- Referential integrity maintained

### Security Considerations

**Password Security** - bcrypt hashing with salt
- Industry standard hashing algorithm
- Configurable work factor
- Protection against rainbow table attacks

**JWT Security** - Secure token implementation
- Configurable expiration times
- Secret key management
- Token validation on each request

**Input Validation** - Comprehensive validation
- Pydantic models for request validation
- SQL injection prevention through ORM
- XSS protection through proper escaping

**CORS Configuration** - Controlled cross-origin requests
- Specific origin allowlist
- Credential support for authentication
- Development vs production configuration

## 🚀 Deployment

### Switching to PostgreSQL

1. **Install PostgreSQL** and create database
2. **Update environment variables:**
   ```bash
   DATABASE_URL=postgresql://username:password@localhost/movie_rating
   ```
3. **Run migrations:**
   ```bash
   alembic upgrade head
   ```

### Production Considerations

- **Environment Variables**: Use secure secret management
- **HTTPS**: Enable SSL/TLS in production
- **Logging**: Implement comprehensive logging
- **Monitoring**: Set up application monitoring
- **Rate Limiting**: Implement API rate limiting
- **Error Handling**: Comprehensive error handling and reporting
- **Database**: Use connection pooling for better performance
- **Caching**: Consider Redis for session storage and caching

## 📝 Sample Data

### Test User Credentials
- **Email**: `admin@example.com`
- **Password**: `admin123`

### Sample Movies
The application starts with an empty database. Users can add movies through the web interface or API.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

**Backend won't start:**
- Check Python version (3.8+ required)
- Ensure virtual environment is activated
- Verify all dependencies are installed
- Check database connection

**Frontend won't start:**
- Check Node.js version (16+ required)
- Clear npm cache: `npm cache clean --force`
- Delete node_modules and reinstall: `rm -rf node_modules && npm install`

**Database issues:**
- Check database file permissions
- Verify migration status: `alembic current`
- Reset database: `alembic downgrade base && alembic upgrade head`

**Authentication issues:**
- Check JWT secret key configuration
- Verify token expiration settings
- Clear browser localStorage if needed
