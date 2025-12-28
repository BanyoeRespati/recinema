from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db_config import get_db_connection
from models import User, Movie, Booking

app = Flask(__name__)
app.secret_key = 'kunci_rahasia_anda'  # Change this to a random secret key

# Routes
@app.route('/')
def index():
    """Home page - shows all movies"""
    if 'loggedin' in session:
        # User is logged in
        movies = Movie.get_all()
        return render_template('dashboard.html', movies=movies)
    else:
        # Not logged in - show login page
        return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login route"""
    if request.method == 'POST':
        username = request.form['username']
        password_input = request.form['password']

        user = User.get_by_username(username)

        if user:
            # Check password hash
            if check_password_hash(user['password'], password_input):
                session['loggedin'] = True
                session['id_user'] = user['id_user']
                session['role'] = user['role']
                session['username'] = user['username']
                
                flash('Login Berhasil!', 'success')

                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                else:
                    return redirect(url_for('user_dashboard'))
            else:
                flash('Password Salah!', 'danger')
        else:
            flash('Username tidak ditemukan!', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register route"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash('Password dan konfirmasi password tidak cocok!', 'danger')
            return render_template('register.html')

        try:
            # Create new user
            success = User.create(username, email, password, 'user')
            if success:
                flash('Registrasi berhasil! Silakan login.', 'success')
                return redirect(url_for('login'))
            else:
                flash('Username atau email sudah terdaftar!', 'danger')
        except Exception:
            flash('Username atau email sudah terdaftar!', 'danger')

    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logout route"""
    session.pop('loggedin', None)
    session.pop('id_user', None)
    session.pop('role', None)
    session.pop('username', None)
    flash('Anda telah logout.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def user_dashboard():
    """User dashboard - shows all movies"""
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    movies = Movie.get_all()
    return render_template('dashboard.html', movies=movies)

@app.route('/admin')
def admin_dashboard():
    """Admin dashboard - shows all movies and admin controls"""
    if 'loggedin' not in session or session.get('role') != 'admin':
        flash('Akses ditolak! Anda bukan admin.', 'danger')
        return redirect(url_for('login'))

    movies = Movie.get_all()
    return render_template('admin_panel.html', movies=movies)

@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    """Show movie details"""
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    movie = Movie.get_by_id(movie_id)

    if not movie:
        flash('Film tidak ditemukan!', 'danger')
        return redirect(url_for('user_dashboard'))

    return render_template('movie_detail.html', movie=movie)

@app.route('/book/<int:movie_id>', methods=['GET', 'POST'])
def book_ticket(movie_id):
    """Book tickets for a movie"""
    if 'loggedin' not in session or session.get('role') == 'admin':
        flash('Akses ditolak!', 'danger')
        return redirect(url_for('login'))

    movie = Movie.get_by_id(movie_id)

    if not movie:
        flash('Film tidak ditemukan!', 'danger')
        return redirect(url_for('user_dashboard'))

    if request.method == 'POST':
        tickets = int(request.form['tickets'])

        # Create booking
        success = Booking.create(session['id_user'], movie_id, tickets, 'Confirmed')
        if success:
            flash(f'Pemesanan tiket berhasil! Jumlah tiket: {tickets}', 'success')
            return redirect(url_for('my_bookings'))
        else:
            flash('Gagal membuat pemesanan!', 'danger')

    return render_template('book_ticket.html', movie=movie)

@app.route('/my-bookings')
def my_bookings():
    """Show user's bookings"""
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    bookings = Booking.get_by_user_id(session['id_user'])
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/admin/movies/add', methods=['GET', 'POST'])
def add_movie():
    """Admin: Add a new movie"""
    if 'loggedin' not in session or session.get('role') != 'admin':
        flash('Akses ditolak! Anda bukan admin.', 'danger')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form['title']
        genre = request.form['genre']
        duration = int(request.form['duration'])
        rating = float(request.form['rating']) if request.form['rating'] else 0.0
        synopsis = request.form['synopsis']
        release_date = request.form['release_date']
        poster = request.form['poster']
        
        success = Movie.create(title, genre, duration, rating, synopsis, release_date, poster)
        if success:
            flash('Film berhasil ditambahkan!', 'success')
        else:
            flash('Gagal menambahkan film!', 'danger')
        
        return redirect(url_for('admin_dashboard'))
    
    return render_template('add_movie.html')

@app.route('/admin/movies/edit/<int:movie_id>', methods=['GET', 'POST'])
def edit_movie(movie_id):
    """Admin: Edit a movie"""
    if 'loggedin' not in session or session.get('role') != 'admin':
        flash('Akses ditolak! Anda bukan admin.', 'danger')
        return redirect(url_for('login'))
    
    movie = Movie.get_by_id(movie_id)
    
    if not movie:
        flash('Film tidak ditemukan!', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        title = request.form['title']
        genre = request.form['genre']
        duration = int(request.form['duration'])
        rating = float(request.form['rating']) if request.form['rating'] else 0.0
        synopsis = request.form['synopsis']
        release_date = request.form['release_date']
        poster = request.form['poster']
        
        success = Movie.update(movie_id, title, genre, duration, rating, synopsis, release_date, poster)
        if success:
            flash('Film berhasil diperbarui!', 'success')
        else:
            flash('Gagal memperbarui film!', 'danger')
        
        return redirect(url_for('admin_dashboard'))
    
    return render_template('edit_movie.html', movie=movie)

@app.route('/admin/movies/delete/<int:movie_id>')
def delete_movie(movie_id):
    """Admin: Delete a movie"""
    if 'loggedin' not in session or session.get('role') != 'admin':
        flash('Akses ditolak! Anda bukan admin.', 'danger')
        return redirect(url_for('login'))
    
    success = Movie.delete(movie_id)
    if success:
        flash('Film berhasil dihapus!', 'success')
    else:
        flash('Gagal menghapus film!', 'danger')
    
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)