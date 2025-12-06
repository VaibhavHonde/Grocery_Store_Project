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