from flask import Flask, render_template, request, redirect, flash, session,send_file
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, datetime, timedelta
from init_db import get_db_connection, init_db
import os,sqlite3
from export import generate_assets_pdf


app = Flask(__name__)
app.secret_key = os.urandom(24)
app.permanent_session_lifetime = timedelta(minutes=30)  

with app.app_context():
    init_db()  

@app.route('/', methods=['GET'])  
def home():
    if 'user_id' not in session:
        return redirect('/login')
        
    if session.get('role') == 'admin':
        return redirect('/admin/dashboard')
    
    user_id = session['user_id']
    conn = get_db_connection()

    personal_assets = conn.execute("""
        SELECT a.*, c.category_name, s.label AS status_label, l.location_name
        FROM assets a
        LEFT JOIN categories c ON a.category_id = c.category_id
        LEFT JOIN asset_status s ON a.status_id = s.status_id
        LEFT JOIN locations l ON a.location_id = l.location_id
        WHERE a.assigned_to_user_id = ?
        ORDER BY a.created_at DESC
    """, (user_id,)).fetchall()

    search_name = request.args.get('search_name', '').strip()
    search_serial = request.args.get('search_serial', '').strip()
    filter_category = request.args.get('filter_category', '').strip()
    filter_location = request.args.get('filter_location', '').strip()
    filter_status = request.args.get('filter_status', '').strip()
    
    query = """
        SELECT a.*, c.category_name, s.label AS status_label, l.location_name
        FROM assets a
        LEFT JOIN categories c ON a.category_id = c.category_id
        LEFT JOIN asset_status s ON a.status_id = s.status_id
        LEFT JOIN locations l ON a.location_id = l.location_id
    """
    conditions = []
    params = []
    
    if search_name:
        conditions.append("a.asset_name LIKE ?")
        params.append(f"%{search_name}%")
    if search_serial:
        conditions.append("a.serial_number LIKE ?")
        params.append(f"%{search_serial}%")
    if filter_category:
        conditions.append("a.category_id = ?")
        params.append(filter_category)
    if filter_location:
        conditions.append("a.location_id = ?")
        params.append(filter_location)
    if filter_status:
        conditions.append("a.status_id = ?")
        params.append(filter_status)
        
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
        
    query += " ORDER BY a.created_at DESC"
    assets = conn.execute(query, params).fetchall()
    
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name ASC').fetchall()
    locations = conn.execute('SELECT * FROM locations ORDER BY location_name ASC').fetchall()
    statuses = conn.execute('SELECT * FROM asset_status').fetchall()
    
    conn.close()
    
    return render_template(
        'index.html', 
        personal_assets=personal_assets,
        assets=assets,
        categories=categories,
        locations=locations,
        statuses=statuses
    )

@app.route('/admin/dashboard', methods=['GET'])
def admin_home():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect('/')
        
    conn = get_db_connection()
    
    available_count = conn.execute('SELECT COUNT(*) FROM assets WHERE status_id = (SELECT status_id FROM asset_status WHERE label = "Available")').fetchone()[0]
    assigned_count = conn.execute('SELECT COUNT(*) FROM assets WHERE status_id = (SELECT status_id FROM asset_status WHERE label = "Assigned")').fetchone()[0]
    maintenance_count = conn.execute('SELECT COUNT(*) FROM assets WHERE status_id = (SELECT status_id FROM asset_status WHERE label = "Under Maintenance")').fetchone()[0]
    retired_count = conn.execute('SELECT COUNT(*) FROM assets WHERE status_id = (SELECT status_id FROM asset_status WHERE label = "Retired")').fetchone()[0]
    unavailable_count = maintenance_count + retired_count

    search_name = request.args.get('search_name', '').strip()
    search_serial = request.args.get('search_serial', '').strip()
    filter_category = request.args.get('filter_category', '').strip()
    filter_location = request.args.get('filter_location', '').strip()
    filter_status = request.args.get('filter_status', '').strip()

    query = """
        SELECT a.*, c.category_name, s.label AS status_label, u.username, l.location_name
        FROM assets a
        LEFT JOIN categories c ON a.category_id = c.category_id
        LEFT JOIN asset_status s ON a.status_id = s.status_id
        LEFT JOIN users u ON a.assigned_to_user_id = u.user_id
        LEFT JOIN locations l ON a.location_id = l.location_id
    """
    conditions = []
    params = []

    if search_name:
        conditions.append("a.asset_name LIKE ?")
        params.append(f"%{search_name}%")
    if search_serial:
        conditions.append("a.serial_number LIKE ?")
        params.append(f"%{search_serial}%")
    if filter_category:
        conditions.append("a.category_id = ?")
        params.append(filter_category)
    if filter_location:
        conditions.append("a.location_id = ?")
        params.append(filter_location)
    if filter_status:
        conditions.append("a.status_id = ?")
        params.append(filter_status)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
        
    query += " ORDER BY a.created_at DESC"
    assets = conn.execute(query, params).fetchall()

    categories = conn.execute('SELECT * FROM categories ORDER BY category_name ASC').fetchall()
    locations = conn.execute('SELECT * FROM locations ORDER BY location_name ASC').fetchall()
    statuses = conn.execute('SELECT * FROM asset_status').fetchall()
    users = conn.execute('SELECT user_id, username, role FROM users ORDER BY username ASC').fetchall()
    conn.close()
    
    return render_template(
        'dashboard.html', 
        assets=assets, categories=categories, locations=locations, 
        statuses=statuses, users=users, available_count=available_count, 
        assigned_count=assigned_count, unavailable_count=unavailable_count
    )


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
       
        if not username or not password:
            flash('Please fill in all fields', 'danger')
            return render_template('login.html')

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? COLLATE NOCASE ', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['user_id']
            session['username'] = username
            session['role'] = user['role']  
            flash('Login successful!', 'success')
            return redirect('/')
        else:
            flash('Invalid username or password', 'danger')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not username or not password or not confirm_password:
            flash('Please fill in all fields', 'danger')
            return render_template('register.html')
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('register.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'danger')
            return render_template('register.html')
        
        username=username.title()
        conn = get_db_connection()
        try: #first user registered becomes admin
            user_count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
            assigned_role = 'admin' if user_count == 0 else 'staff'
            
            conn.execute(
                'INSERT INTO users (username, password, role) VALUES (?, ?, ?)', 
                (username, generate_password_hash(password), assigned_role)
            )
            conn.commit()
            flash(f'Registration successful! Created as {assigned_role}.', 'success')
            return redirect('/login')
        except sqlite3.IntegrityError:
            flash('Username already exists', 'danger')
        finally:
            conn.close()
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect('/login')


@app.route('/add_asset', methods=['GET', 'POST'])
def add_asset():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect('/')
        
    if request.method == 'POST':
        asset_name = request.form.get('asset_name')
        serial_number = request.form.get('serial_number')
        category_id = request.form.get('category_id')
        purchase_date = request.form.get('purchase_date')
        warranty_expiry = request.form.get('warranty_expiry')
        location_id = request.form.get('location_id')
        notes = request.form.get('notes')

        required=[asset_name, serial_number, category_id, location_id, purchase_date, warranty_expiry]

        if any(request.form.get(field) == '' for field in required):
            flash(f"Field cannot be empty {any(request.form.get(field) == '' for field in required)}", 'danger')
            return redirect('/add_asset')
        if purchase_date > warranty_expiry:
            flash('Purchase date cannot be after warranty expiry date.', 'danger')
            return redirect('/add_asset')
        if purchase_date > datetime.now().strftime('%Y-%m-%d'):
            flash('Purchase date cannot be in the future.', 'danger')
            return redirect('/add_asset')
        
        conn = get_db_connection()
        try:
            asset_name=asset_name.title()
            conn.execute('''
                INSERT INTO assets (asset_name, serial_number, category_id, purchase_date, warranty_expiry, location_id, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (asset_name, serial_number, category_id, purchase_date, warranty_expiry, location_id, notes))
            conn.commit()
            flash('Asset added successfully!', 'success')
            return redirect('/')
        except sqlite3.IntegrityError:
            flash('Serial number must be unique', 'danger')
        finally:
            conn.close()

    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name ASC').fetchall()
    locations = conn.execute('SELECT * FROM locations ORDER BY location_name ASC').fetchall()
    conn.close()
    return render_template('add_asset.html', categories=categories, locations=locations)


@app.route('/edit_asset/<int:asset_id>', methods=['GET', 'POST'])
def edit_asset(asset_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect('/')
        
    conn = get_db_connection()
    
    if request.method == 'POST':
        asset_name = request.form.get('asset_name')
        serial_number = request.form.get('serial_number')
        category_id = request.form.get('category_id')
        location_id = request.form.get('location_id')
        purchase_date = request.form.get('purchase_date') 
        warranty_expiry = request.form.get('warranty_expiry')
        status_id = request.form.get('status_id')
        notes = request.form.get('notes') or None

        required=[asset_name, serial_number, category_id, location_id, purchase_date, warranty_expiry, status_id]
        if any(request.form.get(field) == '' for field in required):
            flash(f"Field cannot be empty {any(request.form.get(field) == '' for field in required)}", 'danger')
            return redirect(f'/edit_asset/{asset_id}')
        if purchase_date > warranty_expiry:
            flash('Purchase date cannot be after warranty expiry date.', 'danger')
            return redirect(f'/edit_asset/{asset_id}')
        if purchase_date > datetime.now().strftime('%Y-%m-%d'):
            flash('Purchase date cannot be in the future.', 'danger')
            return redirect(f'/edit_asset/{asset_id}')
        
        try:
            asset_name=asset_name.title()
            current_asset = conn.execute("""
                SELECT s.label AS status_label, a.assigned_to_user_id 
                FROM assets a
                LEFT JOIN asset_status s ON a.status_id = s.status_id
                WHERE a.asset_id = ?
            """, (asset_id,)).fetchone()
            
            
            conn.execute('''
                UPDATE assets 
                SET asset_name = ?, serial_number = ?, category_id = ?, location_id = ?, 
                    purchase_date = ?, warranty_expiry = ?, status_id = ?, notes = ?
                WHERE asset_id = ?
            ''', (asset_name, serial_number, category_id, location_id, purchase_date, warranty_expiry, status_id, notes, asset_id))
            
            
            new_status_label = conn.execute('SELECT label FROM asset_status WHERE status_id = ?', (status_id,)).fetchone()[0]
            
           
            if current_asset['assigned_to_user_id'] is not None and new_status_label in ['Under Maintenance', 'Retired']:
                conn.execute('''
                    UPDATE assets 
                    SET assigned_to_user_id = NULL 
                    WHERE asset_id = ?
                ''', (asset_id,))
                flash('Asset modified and automatically unassigned from user.', 'warning')
            if new_status_label == 'Assigned' and current_asset['assigned_to_user_id'] is None:
                flash('Error: An asset cannot have an "Assigned" status unless a user is explicitly assigned to it.', 'danger')
                conn.close()
                return redirect(f'/edit_asset/{asset_id}')
            else:
                flash('Asset updated successfully!', 'success')
                
            conn.commit()
            return redirect('/')

    
        except sqlite3.IntegrityError:
            flash('Error: Serial number must be unique.', 'danger')
        finally:
            conn.close()

    asset = conn.execute('SELECT * FROM assets WHERE asset_id = ?', (asset_id,)).fetchone()
    if not asset:
        conn.close()
        flash('Asset not found.', 'danger')
        return redirect('/')
        
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name ASC').fetchall()
    locations = conn.execute('SELECT * FROM locations ORDER BY location_name ASC').fetchall()
    statuses = conn.execute('SELECT * FROM asset_status').fetchall()
    conn.close()
    
    return render_template('edit_asset.html', asset=asset, categories=categories, locations=locations, statuses=statuses)


@app.route('/remove_asset/<int:asset_id>', methods=['POST'])
def remove_asset(asset_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect('/')
        
    conn = get_db_connection()
    conn.execute('DELETE FROM assets WHERE asset_id = ?', (asset_id,))
    conn.commit()
    conn.close()
    flash('Asset removed successfully!', 'success')
    return redirect('/')

@app.route('/assign_asset/<int:asset_id>', methods=['POST'])
def assign_asset(asset_id):
    if 'user_id' not in session:
        return redirect('/login')
        
    target_user_id = request.form.get('assigned_to_user_id')
    if not target_user_id:
        flash('Please select a valid user.', 'warning')
        return redirect('/')

    conn = get_db_connection()
    asset = conn.execute("""
        SELECT a.*, s.label AS status_label 
        FROM assets a
        JOIN asset_status s ON a.status_id = s.status_id
        WHERE a.asset_id = ?
    """, (asset_id,)).fetchone()

    if not asset:
        conn.close()
        flash('Asset not found.', 'danger')
        return redirect('/')

    if asset['status_label'] == 'Available':
        try:
            cmd = """
                UPDATE assets 
                SET assigned_to_user_id = ?, 
                    status_id = (SELECT status_id FROM asset_status WHERE label = 'Assigned')
                WHERE asset_id = ?
            """
            conn.execute(cmd, (target_user_id, asset_id)) 
            conn.commit()
            flash('Asset assigned successfully!', 'success')
        except Exception as e:
            print(f"❌ Assignment error: {e}")
            flash('Failed to process asset assignment.', 'danger')
    else:
        flash(f"Cannot assign asset. Current status is '{asset['status_label']}'.", 'warning')

    conn.close()
    
    
    if session.get('role') == 'admin':
        return redirect('/admin/dashboard')
    return redirect('/')


@app.route('/unassign_asset/<int:asset_id>', methods=['POST'])
def unassign_asset(asset_id):
    if 'user_id' not in session:
        return redirect('/login')
        
    conn = get_db_connection()
    asset = conn.execute("""
        SELECT a.*, s.label AS status_label 
        FROM assets a
        JOIN asset_status s ON a.status_id = s.status_id
        WHERE a.asset_id = ?
    """, (asset_id,)).fetchone()

    if not asset:
        conn.close()
        flash('Asset not found.', 'danger')
        return redirect('/')

    
    if session.get('role') != 'admin' and asset['assigned_to_user_id'] != session['user_id']:
        conn.close()
        flash('Unauthorized. You can only return assets assigned to you.', 'danger')
        return redirect('/')

    if asset['status_label'] == 'Assigned':
        try:
            cmd = """
                UPDATE assets 
                SET assigned_to_user_id = NULL, 
                    status_id = (SELECT status_id FROM asset_status WHERE label = 'Available')
                WHERE asset_id = ?
            """
            conn.execute(cmd, (asset_id,))
            conn.commit()
            flash('Asset unassigned successfully!', 'success')
        except Exception as e:
            print(f"❌ Unassignment error: {e}")
            flash('Failed to process asset unassignment.', 'danger')
    else:
        flash(f"Cannot unassign asset. Current status is '{asset['status_label']}'.", 'warning')

    conn.close()
    
    if session.get('role') == 'admin':
        return redirect('/admin/dashboard')
    return redirect('/')

@app.route('/admin/settings', methods=['GET'])
def manage_settings():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect('/')
        
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM categories ORDER BY category_name ASC').fetchall()
    locations = conn.execute('SELECT * FROM locations ORDER BY location_name ASC').fetchall()
    departments = conn.execute('SELECT * FROM departments ORDER BY department_name ASC').fetchall()
    statuses = conn.execute('SELECT * FROM asset_status ORDER BY status_id ASC').fetchall()
    conn.close()
    
    return render_template(
        'categories.html',
        categories=categories,
        locations=locations,
        departments=departments,
        statuses=statuses
    )

@app.route('/admin/settings/add/<string:type>', methods=['POST'])
def add_setting(type):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect('/')
        
    name = request.form.get('name', '').strip()
    if not name:
        flash('Value content string element field parameter cannot be null.', 'warning')
        return redirect('/admin/settings')
        
    config = {
        'category': ('categories', 'category_name'),
        'location': ('locations', 'location_name'),
        'department': ('departments', 'department_name'),
        'status': ('asset_status', 'label')
    }
    
    if type in config:
        table, column = config[type]
        conn = get_db_connection()
        try:
            conn.execute(f"INSERT INTO {table} ({column}) VALUES (?)", (name,))
            conn.commit()
            flash(f"Successfully configured and appended target {type} option!", "success")
        except sqlite3.IntegrityError:
            flash(f"Error: That exact configured {type} configuration string record label element value already exists.", "danger")
        finally:
            conn.close()
            
    return redirect('/admin/settings')

@app.route('/categories/delete/<string:type>/<int:id>', methods=['POST'])
def delete_setting(type, id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect('/')
        
    config = {
        'category': ('categories', 'category_id'),
        'location': ('locations', 'location_id'),
        'department': ('departments', 'department_id'),
        'status': ('asset_status', 'status_id')
    }
    
    if type in config:
        table, key = config[type]
        conn = get_db_connection()

        try:
            active_references = {
            'assets': conn.execute(f"SELECT COUNT(*) FROM assets WHERE {key} = ?", (id,)).fetchone()[0]
            }
            if any(count > 0 for count in active_references.values()):
                flash(f"Cannot delete this {type}. It is actively assigned to existing asset records.", "danger")
            else:
                conn.execute(f"DELETE FROM {table} WHERE {key} = ?", (id,))
                conn.commit()
                flash(f"{type.capitalize()} dropped successfuly.", "success")
        except Exception as e:
            flash(f"Database relational structural lock failure constraint block active: {e}", "danger")
        finally:
            conn.close()
            
    return redirect('/admin/settings')

@app.route('/export')
def export():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized.', 'danger')
        return redirect('/')
        
    with get_db_connection() as conn:
        assets = conn.execute("""
            SELECT a.*, c.category_name, s.label AS status_label, u.username, l.location_name 
            FROM assets a
            LEFT JOIN categories c ON a.category_id = c.category_id
            LEFT JOIN asset_status s ON a.status_id = s.status_id
            LEFT JOIN users u ON a.assigned_to_user_id = u.user_id
            LEFT JOIN locations l ON a.location_id = l.location_id 
            ORDER BY a.created_at DESC
        """).fetchall()

    buffer = generate_assets_pdf(assets)
    
    time_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    return send_file(
        buffer, 
        as_attachment=True, 
        download_name=f"Assets_export_{time_str}.pdf", 
        mimetype='application/pdf'
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)