#!/usr/bin/env python3
"""
Demo script for Movie Rating Platform API
This script demonstrates the main API endpoints with sample data
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_response(response, title):
    print(f"\n{'='*50}")
    print(f"{title}")
    print(f"{'='*50}")
    print(f"Status: {response.status_code}")
    if response.headers.get('content-type', '').startswith('application/json'):
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"Response: {response.text}")

def demo_api():
    print("🎬 Movie Rating Platform API Demo")
    print("Make sure the backend server is running on http://localhost:8000")
    print("Press Enter to continue...")
    input()
    
    # Test health endpoint
    print("\n1. Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print_response(response, "Health Check")
    
    # Register a user
    print("\n2. Registering a new user...")
    user_data = {
        "username": "demo_user",
        "email": "demo@example.com",
        "password": "demo123"
    }
    response = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)
    print_response(response, "User Registration")
    
    if response.status_code != 201:
        print("❌ Registration failed. User might already exist.")
        print("Trying to login with existing credentials...")
    
    # Login
    print("\n3. Logging in...")
    login_data = {
        "email": "demo@example.com",
        "password": "demo123"
    }
    response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    print_response(response, "User Login")
    
    if response.status_code != 200:
        print("❌ Login failed. Cannot continue demo.")
        return
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get user profile
    print("\n4. Getting user profile...")
    response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
    print_response(response, "User Profile")
    
    # Create a movie
    print("\n5. Creating a movie...")
    movie_data = {
        "title": "The Matrix",
        "genre": "Sci-Fi",
        "release_year": 1999,
        "description": "A computer hacker learns about the true nature of reality."
    }
    response = requests.post(f"{BASE_URL}/api/movies", json=movie_data, headers=headers)
    print_response(response, "Movie Creation")
    
    if response.status_code != 201:
        print("❌ Movie creation failed.")
        return
    
    movie_id = response.json()["id"]
    
    # List movies
    print("\n6. Listing movies...")
    response = requests.get(f"{BASE_URL}/api/movies")
    print_response(response, "Movies List")
    
    # Get movie details
    print("\n7. Getting movie details...")
    response = requests.get(f"{BASE_URL}/api/movies/{movie_id}")
    print_response(response, "Movie Details")
    
    # Rate the movie
    print("\n8. Rating the movie...")
    rating_data = {
        "rating": 5,
        "review": "Amazing movie! Mind-bending plot and great action."
    }
    response = requests.post(f"{BASE_URL}/api/movies/{movie_id}/ratings", json=rating_data, headers=headers)
    print_response(response, "Movie Rating")
    
    # Get movie ratings
    print("\n9. Getting movie ratings...")
    response = requests.get(f"{BASE_URL}/api/movies/{movie_id}/ratings")
    print_response(response, "Movie Ratings")
    
    # Update rating
    print("\n10. Updating rating...")
    updated_rating_data = {
        "rating": 4,
        "review": "Still great, but not perfect."
    }
    response = requests.post(f"{BASE_URL}/api/movies/{movie_id}/ratings", json=updated_rating_data, headers=headers)
    print_response(response, "Updated Rating")
    
    # Get updated movie details
    print("\n11. Getting updated movie details...")
    response = requests.get(f"{BASE_URL}/api/movies/{movie_id}")
    print_response(response, "Updated Movie Details")
    
    # Test filtering
    print("\n12. Testing movie filtering...")
    response = requests.get(f"{BASE_URL}/api/movies?genre=Sci-Fi")
    print_response(response, "Filtered Movies (Sci-Fi)")
    
    # Test search
    print("\n13. Testing movie search...")
    response = requests.get(f"{BASE_URL}/api/movies?search=Matrix")
    print_response(response, "Search Results")
    
    print("\n🎉 Demo completed successfully!")
    print("\nYou can now:")
    print("- Visit http://localhost:3000 to use the web interface")
    print("- Visit http://localhost:8000/docs to explore the API documentation")
    print("- Use the API endpoints programmatically")

if __name__ == "__main__":
    try:
        demo_api()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the API server.")
        print("Make sure the backend is running on http://localhost:8000")
        print("Start it with: uvicorn main:app --reload")
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
