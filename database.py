import sqlite3
import hashlib
from datetime import datetime
from config import Config

class Database:
    def __init__(self, db_path=None):
        self.db_path = db_path or Config.DB_PATH
        self.init_database()
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                name TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'cashier',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                barcode TEXT UNIQUE,
                category_id INTEGER,
                price REAL NOT NULL DEFAULT 0,
                stock INTEGER DEFAULT 0,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER,
                total_amount REAL NOT NULL,
                payment_method TEXT DEFAULT 'cash',
                shift_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (sale_id) REFERENCES sales(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS shifts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL,
                start_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                start_cash REAL DEFAULT 0,
                end_cash REAL,
                total_sales REAL DEFAULT 0,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (employee_id) REFERENCES employees(id)
            )
        ''')
        
        cursor.execute('SELECT COUNT(*) as count FROM employees WHERE role = ?', ('admin',))
        if cursor.fetchone()['count'] == 0:
            hashed_password = self.hash_password(Config.DEFAULT_ADMIN['password'])
            cursor.execute('''
                INSERT INTO employees (username, password, name, role)
                VALUES (?, ?, ?, ?)
            ''', (
                Config.DEFAULT_ADMIN['username'],
                hashed_password,
                Config.DEFAULT_ADMIN['name'],
                Config.DEFAULT_ADMIN['role']
            ))
        
        cursor.execute('SELECT COUNT(*) as count FROM categories')
        if cursor.fetchone()['count'] == 0:
            categories = [
                ('饮料', '各种瓶装、罐装饮料'),
                ('零食', '休闲零食、小吃'),
                ('日用品', '日常生活用品'),
                ('食品', '速食、主食等')
            ]
            for name, desc in categories:
                cursor.execute('INSERT INTO categories (name, description) VALUES (?, ?)', (name, desc))
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password, hashed):
        return self.hash_password(password) == hashed
    
    def authenticate(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM employees WHERE username = ?', (username,))
        employee = cursor.fetchone()
        
        conn.close()
        
        if employee and self.verify_password(password, employee['password']):
            return dict(employee)
        return None
    
    def get_employee_by_id(self, employee_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM employees WHERE id = ?', (employee_id,))
        employee = cursor.fetchone()
        
        conn.close()
        return dict(employee) if employee else None
    
    def get_all_employees(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM employees ORDER BY created_at DESC')
        employees = cursor.fetchall()
        
        conn.close()
        return [dict(emp) for emp in employees]
    
    def add_employee(self, username, password, name, role='cashier'):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            hashed_password = self.hash_password(password)
            cursor.execute('''
                INSERT INTO employees (username, password, name, role)
                VALUES (?, ?, ?, ?)
            ''', (username, hashed_password, name, role))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            conn.close()
            return None
        finally:
            conn.close()
    
    def update_employee(self, employee_id, name=None, password=None, role=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        update_fields = []
        params = []
        
        if name:
            update_fields.append('name = ?')
            params.append(name)
        if password:
            update_fields.append('password = ?')
            params.append(self.hash_password(password))
        if role:
            update_fields.append('role = ?')
            params.append(role)
        
        if update_fields:
            update_fields.append('updated_at = CURRENT_TIMESTAMP')
            params.append(employee_id)
            
            cursor.execute(f'''
                UPDATE employees SET {', '.join(update_fields)} WHERE id = ?
            ''', params)
            conn.commit()
        
        conn.close()
        return True
    
    def delete_employee(self, employee_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM employees WHERE id = ?', (employee_id,))
        conn.commit()
        conn.close()
        
        return cursor.rowcount > 0
    
    def get_all_categories(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM categories ORDER BY name')
        categories = cursor.fetchall()
        
        conn.close()
        return [dict(cat) for cat in categories]
    
    def add_category(self, name, description=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO categories (name, description)
                VALUES (?, ?)
            ''', (name, description))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            conn.close()
            return None
        finally:
            conn.close()
    
    def update_category(self, category_id, name=None, description=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        update_fields = []
        params = []
        
        if name:
            update_fields.append('name = ?')
            params.append(name)
        if description is not None:
            update_fields.append('description = ?')
            params.append(description)
        
        if update_fields:
            params.append(category_id)
            
            cursor.execute(f'''
                UPDATE categories SET {', '.join(update_fields)} WHERE id = ?
            ''', params)
            conn.commit()
        
        conn.close()
        return True
    
    def delete_category(self, category_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM products WHERE category_id = ?', (category_id,))
        if cursor.fetchone()['count'] > 0:
            conn.close()
            return False
        
        cursor.execute('DELETE FROM categories WHERE id = ?', (category_id,))
        conn.commit()
        conn.close()
        
        return cursor.rowcount > 0
    
    def get_all_products(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            ORDER BY p.name
        ''')
        products = cursor.fetchall()
        
        conn.close()
        return [dict(prod) for prod in products]
    
    def get_products_by_category(self, category_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.category_id = ?
            ORDER BY p.name
        ''', (category_id,))
        products = cursor.fetchall()
        
        conn.close()
        return [dict(prod) for prod in products]
    
    def get_product_by_barcode(self, barcode):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.barcode = ?
        ''', (barcode,))
        product = cursor.fetchone()
        
        conn.close()
        return dict(product) if product else None
    
    def add_product(self, name, price, barcode=None, category_id=None, stock=0, description=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO products (name, barcode, category_id, price, stock, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, barcode, category_id, price, stock, description))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            conn.close()
            return None
        finally:
            conn.close()
    
    def update_product(self, product_id, name=None, price=None, barcode=None, 
                       category_id=None, stock=None, description=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        update_fields = []
        params = []
        
        if name:
            update_fields.append('name = ?')
            params.append(name)
        if price is not None:
            update_fields.append('price = ?')
            params.append(price)
        if barcode is not None:
            update_fields.append('barcode = ?')
            params.append(barcode)
        if category_id is not None:
            update_fields.append('category_id = ?')
            params.append(category_id)
        if stock is not None:
            update_fields.append('stock = ?')
            params.append(stock)
        if description is not None:
            update_fields.append('description = ?')
            params.append(description)
        
        if update_fields:
            update_fields.append('updated_at = CURRENT_TIMESTAMP')
            params.append(product_id)
            
            cursor.execute(f'''
                UPDATE products SET {', '.join(update_fields)} WHERE id = ?
            ''', params)
            conn.commit()
        
        conn.close()
        return True
    
    def delete_product(self, product_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) as count FROM sale_items WHERE product_id = ?', (product_id,))
        if cursor.fetchone()['count'] > 0:
            conn.close()
            return False
        
        cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
        conn.commit()
        conn.close()
        
        return cursor.rowcount > 0
    
    def update_stock(self, product_id, quantity):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE products SET stock = stock + ? WHERE id = ?', (quantity, product_id))
        conn.commit()
        conn.close()
        
        return True
    
    def create_sale(self, employee_id, items, payment_method='cash', shift_id=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            total_amount = sum(item['subtotal'] for item in items)
            
            cursor.execute('''
                INSERT INTO sales (employee_id, total_amount, payment_method, shift_id)
                VALUES (?, ?, ?, ?)
            ''', (employee_id, total_amount, payment_method, shift_id))
            
            sale_id = cursor.lastrowid
            
            for item in items:
                cursor.execute('''
                    INSERT INTO sale_items (sale_id, product_id, quantity, price, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                ''', (sale_id, item['product_id'], item['quantity'], item['price'], item['subtotal']))
                
                cursor.execute('''
                    UPDATE products SET stock = stock - ? WHERE id = ?
                ''', (item['quantity'], item['product_id']))
            
            if shift_id:
                cursor.execute('''
                    UPDATE shifts SET total_sales = total_sales + ? WHERE id = ?
                ''', (total_amount, shift_id))
            
            conn.commit()
            return sale_id
        except Exception as e:
            conn.rollback()
            conn.close()
            return None
        finally:
            conn.close()
    
    def get_sales(self, employee_id=None, start_date=None, end_date=None, shift_id=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.*, e.name as employee_name
            FROM sales s
            LEFT JOIN employees e ON s.employee_id = e.id
            WHERE 1=1
        '''
        params = []
        
        if employee_id:
            query += ' AND s.employee_id = ?'
            params.append(employee_id)
        if start_date:
            query += ' AND date(s.created_at) >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND date(s.created_at) <= ?'
            params.append(end_date)
        if shift_id:
            query += ' AND s.shift_id = ?'
            params.append(shift_id)
        
        query += ' ORDER BY s.created_at DESC'
        
        cursor.execute(query, params)
        sales = cursor.fetchall()
        
        conn.close()
        return [dict(sale) for sale in sales]
    
    def get_sale_items(self, sale_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT si.*, p.name as product_name
            FROM sale_items si
            LEFT JOIN products p ON si.product_id = p.id
            WHERE si.sale_id = ?
        ''', (sale_id,))
        items = cursor.fetchall()
        
        conn.close()
        return [dict(item) for item in items]
    
    def start_shift(self, employee_id, start_cash=0):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO shifts (employee_id, start_cash, status)
            VALUES (?, ?, 'active')
        ''', (employee_id, start_cash))
        
        shift_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return shift_id
    
    def end_shift(self, shift_id, end_cash):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE shifts 
            SET end_time = CURRENT_TIMESTAMP, 
                end_cash = ?, 
                status = 'closed'
            WHERE id = ?
        ''', (end_cash, shift_id))
        
        conn.commit()
        conn.close()
        
        return True
    
    def get_active_shift(self, employee_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM shifts 
            WHERE employee_id = ? AND status = 'active'
            ORDER BY start_time DESC
            LIMIT 1
        ''', (employee_id,))
        shift = cursor.fetchone()
        
        conn.close()
        return dict(shift) if shift else None
    
    def get_shifts(self, employee_id=None, start_date=None, end_date=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.*, e.name as employee_name
            FROM shifts s
            LEFT JOIN employees e ON s.employee_id = e.id
            WHERE 1=1
        '''
        params = []
        
        if employee_id:
            query += ' AND s.employee_id = ?'
            params.append(employee_id)
        if start_date:
            query += ' AND date(s.start_time) >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND date(s.start_time) <= ?'
            params.append(end_date)
        
        query += ' ORDER BY s.start_time DESC'
        
        cursor.execute(query, params)
        shifts = cursor.fetchall()
        
        conn.close()
        return [dict(shift) for shift in shifts]
    
    def get_shift_by_id(self, shift_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.*, e.name as employee_name
            FROM shifts s
            LEFT JOIN employees e ON s.employee_id = e.id
            WHERE s.id = ?
        ''', (shift_id,))
        shift = cursor.fetchone()
        
        conn.close()
        return dict(shift) if shift else None
