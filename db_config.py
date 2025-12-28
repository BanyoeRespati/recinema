import pymysql

# Database configuration
DB_HOST = 'localhost'
DB_USER = 'root'  # Change this to your MySQL username
DB_PASSWORD = ''  # Change this to your MySQL password
DB_NAME = 'cinema_db'  # Change this to your database name

def get_db_connection():
    """Create and return a database connection"""
    connection = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )
    return connection