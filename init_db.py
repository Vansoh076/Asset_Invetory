import sqlite3

DB_NAME = 'inventory.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db_connection()
    try:
        conn.executescript('''
            --  Categories 
            CREATE TABLE IF NOT EXISTS categories (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT UNIQUE NOT NULL
            );

            --  Asset Status 
            CREATE TABLE IF NOT EXISTS asset_status (
                status_id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT UNIQUE NOT NULL
            );
            --  Departments
            CREATE TABLE IF NOT EXISTS departments (
                department_id INTEGER PRIMARY KEY AUTOINCREMENT,
                department_name TEXT UNIQUE NOT NULL
            );
            --  Users 
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'staff' -- e.g., 'admin' or 'staff'
            );
                    
            --  Storage Locations 
            CREATE TABLE IF NOT EXISTS locations (
                location_id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_name TEXT UNIQUE NOT NULL
            );

            -- 5. Core Assets Table
            CREATE TABLE IF NOT EXISTS assets (
                asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_name TEXT NOT NULL,
                serial_number TEXT UNIQUE NOT NULL,
                category_id INTEGER,
                status_id INTEGER DEFAULT 1,
                assigned_to_user_id INTEGER,
                department_id INTEGER,
                purchase_date DATE,
                warranty_expiry DATE,
                location_id INTEGER,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (category_id),
                FOREIGN KEY (status_id) REFERENCES asset_status (status_id),
                FOREIGN KEY (assigned_to_user_id) REFERENCES users (user_id),
                FOREIGN KEY (department_id) REFERENCES departments (department_id),
                FOREIGN KEY (location_id) REFERENCES locations (location_id)
            );
        ''')
        
    #    default data
        cursor = conn.cursor()
        
        statuses = [('Available',), ('Assigned',), ('Under Maintenance',), ('Retired',)]
        cursor.executemany("INSERT OR IGNORE INTO asset_status (label) VALUES (?)", statuses)
        
        default_categories = [('Laptop',), ('Desktop',), ('Server',), ('Tablets',), ('Printers',), ('Routers',), ('Monitors',)]
        cursor.executemany("INSERT OR IGNORE INTO categories (category_name) VALUES (?)", default_categories)

        storage_areas = [ ('Main Office Space',),  ('Warehouse Space',), ('Data Center Space',), ('Offsite Storage',)]
        cursor.executemany("INSERT OR IGNORE INTO locations (location_name) VALUES (?)", storage_areas)

        Departments = [('IT',), ('HR',), ('Finance',), ('Operations',)]
        cursor.executemany("INSERT OR IGNORE INTO departments (department_name) VALUES (?)", Departments)

        conn.commit()
        print(f"✅ {DB_NAME} initialized successfully.")
        
    except Exception as e:
        print(f"❌ Database error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()