from decimal import Decimal
from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector
import os
from fpdf import FPDF
import qrcode
from flask import send_file
import json

# Global Config
MERCHANT_UPI_ID = "yourname@upi" 
MERCHANT_NAME = "Grocery Store"

# Initialize Flask (Standard Web Mode)
app = Flask(__name__)
app.secret_key = "my_secret_key_123"

# Ensure static folder exists for saving PDFs/QRs
if not os.path.exists('static'):
    os.makedirs('static')

# Database Config
db_config = {
    'host': 'localhost',
    'user': 'grocery_manager',
    'password': 'password123',
    'database': 'grocery_store'
}

def get_db_connection():
    connection = mysql.connector.connect(**db_config)
    return connection

# ===================================================
# ROUTES
# ===================================================

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect('/billing')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('index.html', products=products)

@app.route('/add', methods=['POST'])
def add_product():
    if 'user_id' not in session:
        return redirect('/login')

    name = request.form['name']
    price = request.form['price']
    quantity = request.form['quantity']
    unit = request.form['unit']

    conn = get_db_connection()
    cursor = conn.cursor()

    sql_query = "INSERT INTO products (name, price, quantity, unit) VALUES (%s, %s, %s, %s)"
    
    cursor.execute(sql_query, (name, price, quantity, unit))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/')

@app.route('/billing')
def billing():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM products WHERE quantity > 0")
    products = cursor.fetchall()
    
    cursor.execute("SELECT * FROM customers")
    customers = cursor.fetchall()
    
    cursor.execute("SELECT * FROM staff")
    staff_members = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('billing.html', products=products, customers=customers, staff=staff_members)

@app.route('/save_bill', methods=['POST'])
def save_bill():
    try:
        customer_id = request.form['customer_id']
        staff_id = request.form['staff_id']
        cart_list = json.loads(request.form['cart_data'])
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Fetch Customer Name for PDF
        cursor.execute("SELECT name FROM customers WHERE customer_id = %s", (customer_id,))
        customer_name = cursor.fetchone()['name']
        
        grand_total = Decimal(0)
        items_to_save = [] # List for PDF generator

        # --- 1. VALIDATE STOCK ---
        for item in cart_list:
            cursor.execute("SELECT name, price, quantity FROM products WHERE product_id = %s", (item['product_id'],))
            product_db = cursor.fetchone()
            
            qty = Decimal(item['quantity'])
            if product_db['quantity'] < qty:
                return f"<h1>Error: Not enough stock for {product_db['name']}</h1>"
            
            line_total = product_db['price'] * qty
            grand_total += line_total
            
            items_to_save.append({
                'product_id': item['product_id'],
                'name': product_db['name'],
                'qty': qty,
                'price': product_db['price'],
                'total': line_total
            })

        # --- 2. SAVE TO DB ---
        cursor.execute("INSERT INTO bills (customer_id, staff_id, total_amount, purchase_date) VALUES (%s, %s, %s, NOW())", 
                       (customer_id, staff_id, grand_total))
        bill_id = cursor.lastrowid
        
        for item in items_to_save:
            cursor.execute("INSERT INTO bill_details (bill_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                           (bill_id, item['product_id'], item['qty'], item['price']))
            cursor.execute("UPDATE products SET quantity = quantity - %s WHERE product_id = %s", 
                           (item['qty'], item['product_id']))
        conn.commit()
        
        # --- 3. GENERATE QR CODE ---
        upi_url = f"upi://pay?pa={MERCHANT_UPI_ID}&pn={MERCHANT_NAME}&am={grand_total}&cu=INR"
        qr = qrcode.make(upi_url)
        qr_filename = f"qr_{bill_id}.png"
        qr.save(os.path.join('static', qr_filename))
        
        # --- 4. GENERATE PDF ---
        pdf_filename = generate_bill_pdf(bill_id, customer_name, items_to_save, grand_total, "Today")
        
        # --- 5. RELOAD PAGE ---
        cursor.execute("SELECT * FROM products WHERE quantity > 0")
        products = cursor.fetchall()
        cursor.execute("SELECT * FROM customers")
        customers = cursor.fetchall()
        cursor.execute("SELECT * FROM staff")
        staff = cursor.fetchall()
        
        return render_template('billing.html', 
                               success=True, 
                               bill_id=bill_id, 
                               total=grand_total, 
                               qr_image=qr_filename,
                               pdf_file=pdf_filename, 
                               products=products,
                               customers=customers,
                               staff=staff)

    except Exception as e:
        if 'conn' in locals(): conn.rollback()
        return f"<h1>Error: {e}</h1>"
    finally:
        if 'conn' in locals(): 
            cursor.close()
            conn.close()

@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = """
        SELECT 
            bills.bill_id, 
            bills.purchase_date, 
            bills.total_amount,
            customers.name AS customer_name,
            staff.name AS staff_name
        FROM bills
        JOIN customers ON bills.customer_id = customers.customer_id
        JOIN staff ON bills.staff_id = staff.staff_id
        ORDER BY bills.purchase_date DESC
    """
    
    cursor.execute(query)
    sales = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('history.html', sales=sales)

@app.route('/staff')
def staff_page():
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM staff")
    staff_list = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('staff.html', staff_list=staff_list)

@app.route('/add_staff', methods=['POST'])
def add_staff():
    if 'user_id' not in session:
        return redirect('/login')

    try:
        name = request.form['name']
        phone = request.form['phone']
        password = request.form['password']
        address = request.form['address']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO staff (name, phone_number, password, address) VALUES (%s, %s, %s, %s)",
            (name, phone, password, address)
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return redirect('/staff')
        
    except Exception as e:
        return f"<h1>Error: {e}</h1>"

@app.route('/delete_staff', methods=['POST'])
def delete_staff():
    if 'user_id' not in session:
        return redirect('/login')

    try:
        staff_id = request.form['staff_id']
        admin_password = request.form['admin_password']
        
        if admin_password != 'admin123':
             return "<h1>Access Denied: Incorrect Admin Password!</h1><a href='/staff'>Go Back</a>"

        if int(staff_id) == 1:
            return "<h1>Cannot delete the Main Manager!</h1><a href='/staff'>Go Back</a>"

        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM staff WHERE staff_id = %s", (staff_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return redirect('/staff')
        
    except Exception as e:
        return f"<h1>Error: {e}</h1>"

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form['phone']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM staff WHERE phone_number = %s AND password = %s", (phone, password))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if user:
            session['user_id'] = user['staff_id']
            session['user_name'] = user['name']
            return redirect('/')
        else:
            return render_template('login.html', error="Invalid Phone Number or Password!")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# --- HELPER: GENERATE PDF ---
def generate_bill_pdf(bill_id, customer_name, cart_items, grand_total, date):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Header
    pdf.set_font("Arial", style="B", size=16)
    pdf.cell(200, 10, txt=MERCHANT_NAME, ln=True, align='C')
    pdf.set_font("Arial", size=10)
    pdf.cell(200, 10, txt="Smart Grocery System", ln=True, align='C')
    pdf.line(10, 30, 200, 30)
    pdf.ln(10)
    
    # Details
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Bill ID: #{bill_id}", ln=True)
    pdf.cell(200, 10, txt=f"Date: {date}", ln=True)
    pdf.cell(200, 10, txt=f"Customer: {customer_name}", ln=True)
    pdf.ln(5)
    
    # Table Header
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(80, 10, "Item", 1, 0, 'C', 1)
    pdf.cell(30, 10, "Qty", 1, 0, 'C', 1)
    pdf.cell(40, 10, "Price", 1, 0, 'C', 1)
    pdf.cell(40, 10, "Total", 1, 1, 'C', 1)
    
    # Loop Items
    for item in cart_items:
        pdf.cell(80, 10, item['name'], 1)
        pdf.cell(30, 10, str(item['qty']), 1, 0, 'C')
        pdf.cell(40, 10, str(item['price']), 1, 0, 'R')
        pdf.cell(40, 10, str(item['total']), 1, 1, 'R')
    
    # Total
    pdf.ln(5)
    pdf.set_font("Arial", style="B", size=14)
    pdf.cell(150, 10, "Grand Total:", 0, 0, 'R')
    pdf.cell(40, 10, f"Rs {grand_total}", 0, 1, 'R')
    
    pdf_filename = f"bill_{bill_id}.pdf"
    pdf_path = os.path.join('static', pdf_filename)
    pdf.output(pdf_path)
    return pdf_filename


if __name__ == '__main__':
    app.run(debug=True)