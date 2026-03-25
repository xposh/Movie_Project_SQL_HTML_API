# Copy your code from the previous Movies project
import random
import requests
# Import New Storage File
from storage import movie_storage_sql as storage

API_KEY = "8e0d4a87" 

# Hilfsfunktion für den API-Anruf + Error Handling
def fetch_movie_from_api(title):
    """Fetch movie data from OMDb API and handle errors."""
    url = f"http://www.omdbapi.com/?apikey={API_KEY}&t={title}"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        # Check if movie was actually found
        if data.get("Response") == "False":
            print(f"Error: {data.get('Error')}")
            return None
        return data
    except requests.exceptions.RequestException:
        # Error: API is not accessible
        print("Error: Could not connect to the OMDb API.")
        return None

# Generate Website
def generate_website():
    """Generates the website using the template and DB data."""
    movies = storage.list_movies()
    
    # Erstelle den HTML-Block für das Grid
    movie_grid_html = ""
    for title, info in movies.items():
        # Wir bauen das <li> Element genau wie im Template/Beispiel gefordert
        movie_grid_html += '<li>\n'
        movie_grid_html += '    <div class="movie">\n'
        movie_grid_html += f'        <img class="movie-poster" src="{info["poster"]}">\n'
        movie_grid_html += f'        <div class="movie-title">{title}</div>\n'
        movie_grid_html += f'        <div class="movie-year">{info["year"]}</div>\n'
        movie_grid_html += '    </div>\n'
        movie_grid_html += '</li>\n'

    # Template einlesen
    try:
        with open("_static/index_template.html", "r") as file:
            template_content = file.read()

        # Platzhalter ersetzen
        new_content = template_content.replace("__TEMPLATE_TITLE__", "My Movie App")
        new_content = new_content.replace("__TEMPLATE_MOVIE_GRID__", movie_grid_html)

        # index.html im Hauptordner speichern
        with open("index.html", "w") as file:
            file.write(new_content)

        print("Website was generated successfully.")
    except FileNotFoundError:
        print("Error: Template file not found in _static directory.")

# List Movies
def list_movies():
    print()
    """Retrieve and display all movies from the database."""
    movies = storage.list_movies()
    print(f"{len(movies)} movies in Total \n")
    # movies now: {"Title": {"year": 1994, "rating": 9.5}, ...}
    for movie, info in movies.items():
        # Key Namen in Kleinbuchstaben laut movie_storage_sql.py
        print(f"{movie}: {info['rating']} ({info['year']})")
    print()

# Add movies
def add_movies():
    # Only takes movie title from the user
    user_input_movie = input("Enter a movie name: ")
    
    # API Call
    movie_data = fetch_movie_from_api(user_input_movie)
    
    if movie_data:
        title = movie_data.get("Title")
        year = int(movie_data.get("Year")[:4])
        rating = float(movie_data.get("imdbRating", 0.0))
        poster_url = movie_data.get("Poster")
        
        # In SQL Datenbank speichern
        storage.add_movie(title, year, rating, poster_url)

# Delete Movie
def delete_movies():
    user_input_movie = input("Enter a movie name: ")
    # Prüft erst, ob Film existiert (über list_movies)
    movies = storage.list_movies()
    if user_input_movie in movies:
        storage.delete_movie(user_input_movie)
    else:
        print("Error: Movie not found.")
    print()

# Update Movie
def update_movie():
    user_input_movie = input("Enter movie name: ")
    movies = storage.list_movies()

    if user_input_movie in movies:
        user_input_rating = float(input("Enter new movie rating (0-10): "))
        storage.update_movie(user_input_movie, user_input_rating)
    else:
        print(f"Movie {user_input_movie} doesn't exist!")
    print()

def stats():
    movies = storage.list_movies()
    if not movies:
        print("No movies in database.")
        return
    average_rating = sum(info["rating"] for info in movies.values()) / len(movies)
    movies_rating_list = list(info["rating"] for info in movies.values())
    movies_amount = len(movies_rating_list)
    sorted_rating_list = sorted(movies_rating_list)
    best_movie_rating = max(sorted_rating_list)
    best_movies = [m for m, i in movies.items() if i["rating"] == best_movie_rating]
    worst_movie_rating = min(sorted_rating_list)
    worst_movies = [m for m, i in movies.items() if i["rating"] == worst_movie_rating]
    middle_num = movies_amount // 2
    if movies_amount % 2 == 0:
        median_rating = (sorted_rating_list[middle_num - 1] + sorted_rating_list[middle_num]) / 2
    else:
        median_rating = sorted_rating_list[middle_num]
    print(f"*** Stats *** \nAverage rating: {average_rating:.1f} \nMedian rating: {median_rating:.1f} \n")
    print("Best movie(s):")
    for movie in best_movies: print(f"{movie} {best_movie_rating}")
    print("\nWorst movie(s):")
    for movie in worst_movies: print(f"{movie} {worst_movie_rating}")
    print()

# Random Movie
def random_movie():
    movies = storage.list_movies()
    if not movies:
        print("Database is empty.")
        return
    movie, info = random.choice(list(movies.items()))
    print(f"Your movie for tonight: {movie}  it's rated {info['rating']}\n")

# Search Movie
def search_movie():
    user_input = input("Enter a part of the movie title you are looking for: ")
    movies = storage.list_movies()
    for movie, info in movies.items():
        if user_input.lower() in movie.lower():
            print(movie, info["rating"])
    print()

# Movies sorted by rating
def movies_sorted_by_rating():
    print("Movies sorted by rating:")
    movies = storage.list_movies()
    movie_list = sorted(movies.items(), key=lambda x: x[1]["rating"], reverse=True)
    for movie, info in movie_list:
        print(movie, info["rating"])
    print()

def main():
    while True:
        print("********** My Movies Database **********")
        print("Menu:\n0. Exit\n1. List movies\n2. Add movie\n3. Delete movie\n4. Update movie\n5. Stats\n6. Random movie\n7. Search movie\n8. Movies sorted by rating\n9. Generate website")
        choice = input("Enter choice (0-9): ")
        if choice == "0":
            print("Bye!"); break
        elif choice == "1": list_movies()
        elif choice == "2": add_movies()
        elif choice == "3": delete_movies()
        elif choice == "4": update_movie()
        elif choice == "5": stats()
        elif choice == "6": random_movie()
        elif choice == "7": search_movie()
        elif choice == "8": movies_sorted_by_rating()
        elif choice == "9": generate_website() # Hier wird die Funktion jetzt aufgerufen
        else: print("Invalid choice, please try again.\n")

if __name__ == "__main__":
    main()