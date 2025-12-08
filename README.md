# 🛒 Grocery Store Management System

A full-stack desktop/web application to manage grocery inventory, sales, staff, and billing. Built with Python (Flask) and MySQL, featuring real-time stock tracking and UPI QR code payment generation.

## 🚀 Features

* **📦 Inventory Management:** Add products, track stock levels, and get visual alerts for low inventory (< 10 units).
* **🧾 Smart Billing System:** * Add multiple items to a cart.
    * Real-time stock validation (prevents overselling).
    * Automatic calculation of totals.
* **💳 Digital Payments:** Generates a dynamic **UPI QR Code** on the billing screen for instant scanning and payment.
* **📄 PDF Receipts:** Automatically generates and downloads professional PDF invoices.
* **🔐 Secure Authentication:** Manager login syst  em to protect sensitive data (Inventory, Staff, History).
* **👥 Staff Management:** Hire and fire staff members (protected by Admin Password).
* **📜 Sales History:** View past transactions and print sales reports.
* **🎨 Modern UI:** Responsive design using Bootstrap 5 with custom CSS animations and a print-friendly layout.

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Database:** MySQL (using `mysql-connector-python`)
* **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
* **Libraries:** `fpdf` (PDF generation), `qrcode` (Payment QR), `pillow` (Image processing)

## ⚙️ Installation & Setup

### 1. Prerequisites
* Python 3.x installed
* MySQL Server installed

### 2. Clone the Repository
```bash
git clone [https://github.com/VaibhavHonde/Grocery_Store_Project.git](https://github.com/VaibhavHonde/Grocery_Store_Project.git)
cd Grocery_Store_Project



=================================================================================================================================================*************************************************************************************************************************************************
=================================================================================================================================================

-----------------------------------------------------------SQL Queries---------------------------------------------------------------------------




CREATE DATABASE grocery_store;
USE grocery_store;

-- Products Table
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    unit VARCHAR(20) NOT NULL, 
    price DECIMAL(10, 2) NOT NULL,
    gst_rate DECIMAL(5, 2) DEFAULT 0.00,
    quantity DECIMAL(10, 3) 
);

-- Customers Table
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(15) UNIQUE NOT NULL
);

-- Staff Table
CREATE TABLE staff (
    staff_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(10) UNIQUE NOT NULL,
    password VARCHAR(20) NOT NULL,
    address VARCHAR(50) NOT NULL
);

-- Bills Table
CREATE TABLE bills (
    bill_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    staff_id INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    purchase_date DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Bill Details Table
CREATE TABLE bill_details (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bill_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity DECIMAL(10, 3) NOT NULL,
    price DECIMAL(10, 2) NOT NULL
);

-- Add Default Data
INSERT INTO customers (name, phone_number) VALUES ('Walk-in Customer', '9999999999');
INSERT INTO staff (name, phone_number, password, address) VALUES ('Store Manager', '8888888888', 'admin123', 'Office');