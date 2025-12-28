from db_config import get_db_connection
from werkzeug.security import generate_password_hash

class User:
    """User model class"""
    
    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            return user
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute("SELECT * FROM users WHERE id_user = %s", (user_id,))
            user = cursor.fetchone()
            return user
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def create(username, email, password, role='user'):
        """Create a new user"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, %s)",
                (username, email, hashed_password, role)
            )
            connection.commit()
            return True
        except Exception:
            return False
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def create_default_admin():
        """Create default admin user if not exists"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            # Check if admin user exists
            cursor.execute("SELECT * FROM users WHERE username = %s", ('admin',))
            admin_exists = cursor.fetchone()
            
            if not admin_exists:
                hashed_password = generate_password_hash('admin123')
                cursor.execute(
                    "INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, %s)",
                    ('admin', 'admin@cinema.com', hashed_password, 'admin')
                )
                connection.commit()
                return True
            return False
        finally:
            cursor.close()
            connection.close()

class Movie:
    """Movie model class"""
    
    @staticmethod
    def get_all():
        """Get all movies"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute("SELECT * FROM movies")
            movies = cursor.fetchall()
            return movies
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def get_by_id(movie_id):
        """Get movie by ID"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute("SELECT * FROM movies WHERE id_movie = %s", (movie_id,))
            movie = cursor.fetchone()
            return movie
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def create(title, genre, duration, rating, synopsis, release_date, poster):
        """Create a new movie"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO movies (title, genre, duration, rating, synopsis, release_date, poster) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (title, genre, duration, rating, synopsis, release_date, poster)
            )
            connection.commit()
            return True
        except Exception:
            return False
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def update(movie_id, title, genre, duration, rating, synopsis, release_date, poster):
        """Update a movie"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute(
                "UPDATE movies SET title=%s, genre=%s, duration=%s, rating=%s, synopsis=%s, release_date=%s, poster=%s WHERE id_movie=%s",
                (title, genre, duration, rating, synopsis, release_date, poster, movie_id)
            )
            connection.commit()
            return True
        except Exception:
            return False
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def delete(movie_id):
        """Delete a movie"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute("DELETE FROM movies WHERE id_movie = %s", (movie_id,))
            connection.commit()
            return True
        except Exception:
            return False
        finally:
            cursor.close()
            connection.close()

class Booking:
    """Booking model class"""
    
    @staticmethod
    def get_by_user_id(user_id):
        """Get bookings by user ID"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute("""
                SELECT b.*, m.title, m.poster, m.genre, m.rating
                FROM bookings b
                JOIN movies m ON b.id_movie = m.id_movie
                WHERE b.id_user = %s
                ORDER BY b.booking_date DESC
            """, (user_id,))
            bookings = cursor.fetchall()
            return bookings
        finally:
            cursor.close()
            connection.close()
    
    @staticmethod
    def create(user_id, movie_id, tickets, status='Confirmed'):
        """Create a new booking"""
        connection = get_db_connection()
        cursor = connection.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO bookings (id_user, id_movie, tickets, status) VALUES (%s, %s, %s, %s)",
                (user_id, movie_id, tickets, status)
            )
            connection.commit()
            return True
        except Exception:
            return False
        finally:
            cursor.close()
            connection.close()