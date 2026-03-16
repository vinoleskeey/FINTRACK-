import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'instance', 'finance.db')

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Add missing columns to user table
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN phone VARCHAR(20)")
        print("Added column: phone")
    except:
        print("Column phone already exists or error")
    
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN address TEXT")
        print("Added column: address")
    except:
        print("Column address already exists or error")
    
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN bio TEXT")
        print("Added column: bio")
    except:
        print("Column bio already exists or error")
    
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN profile_picture VARCHAR(200)")
        print("Added column: profile_picture")
    except:
        print("Column profile_picture already exists or error")
    
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN date_of_birth DATE")
        print("Added column: date_of_birth")
    except:
        print("Column date_of_birth already exists or error")
    
    try:
        cursor.execute("ALTER TABLE user ADD COLUMN occupation VARCHAR(100)")
        print("Added column: occupation")
    except:
        print("Column occupation already exists or error")
    
    conn.commit()
    conn.close()
    print("Database migration completed!")
else:
    print("Database file not found. It will be created automatically.")
