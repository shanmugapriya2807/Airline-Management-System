import sys
import re

html_file = r"c:\Users\aknvb\practice\airline_management_system.html"
try:
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
except FileNotFoundError:
    html_file = r"c:\Users\aknvb\practice\Airline\app.py"
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

# Replace JS logic
js_orig = """// ---- DATA ----
let flights = JSON.parse(localStorage.getItem('sw_flights') || '[]');
let bookings = JSON.parse(localStorage.getItem('sw_bookings') || '[]');
let routes = JSON.parse(localStorage.getItem('sw_routes') || '[]');

function save() {
  localStorage.setItem('sw_flights', JSON.stringify(flights));
  localStorage.setItem('sw_bookings', JSON.stringify(bookings));
  localStorage.setItem('sw_routes', JSON.stringify(routes));
}"""

js_new = """<!-- DATABASE JSON DATA INJECTED HERE -->
</script>
<script id="flights-data" type="application/json">{{ flights_json | safe }}</script>
<script id="bookings-data" type="application/json">{{ bookings_json | safe }}</script>
<script id="routes-data" type="application/json">{{ routes_json | safe }}</script>
<script>
// ---- DATA SETTINGS ----
let flights = JSON.parse(document.getElementById('flights-data').textContent || '[]');
let bookings = JSON.parse(document.getElementById('bookings-data').textContent || '[]');
let routes = JSON.parse(document.getElementById('routes-data').textContent || '[]');

function save() {
  localStorage.setItem('sw_flights', JSON.stringify(flights));
  localStorage.setItem('sw_bookings', JSON.stringify(bookings));
  localStorage.setItem('sw_routes', JSON.stringify(routes));
  
  // Database Synchronization fetch call
  fetch('/sync', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ flights: flights, bookings: bookings, routes: routes })
  }).then(res => res.json()).then(data => console.log(data.message));
}"""

html_content = html_content.replace(js_orig, js_new)

python_code = """from flask import Flask, render_template_string, request, jsonify
import mysql.connector
import json

app = Flask(__name__)

# ==========================================
# DATABASE CONNECTIVITY (SQL QUERIES)
# ==========================================
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "madhu"  # Using default from previous config
DB_NAME = "airline_db"

def get_db_connection():
    # SQL Query: Connect to MySQL server
    db = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS
    )
    cursor = db.cursor(dictionary=True)
    
    # SQL Query: Create Database
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    cursor.execute(f"USE {DB_NAME}")
    
    # SQL Query: Create Tables for DBMS Project
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flights (
            id VARCHAR(100) PRIMARY KEY,
            number VARCHAR(100),
            airline VARCHAR(100),
            origin VARCHAR(100),
            dest VARCHAR(100),
            date VARCHAR(100),
            time VARCHAR(100),
            seats INT,
            price INT,
            duration VARCHAR(100),
            status VARCHAR(100),
            created VARCHAR(100)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id VARCHAR(100) PRIMARY KEY,
            name VARCHAR(150),
            email VARCHAR(150),
            phone VARCHAR(50),
            flightId VARCHAR(100),
            flightNumber VARCHAR(100),
            origin VARCHAR(100),
            dest VARCHAR(100),
            cls VARCHAR(50),
            price BIGINT,
            passport VARCHAR(100),
            status VARCHAR(50),
            date VARCHAR(100),
            time VARCHAR(100),
            created VARCHAR(100)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS routes (
            id VARCHAR(100) PRIMARY KEY,
            origin VARCHAR(100),
            originCode VARCHAR(20),
            dest VARCHAR(100),
            destCode VARCHAR(20),
            distance INT,
            avgDuration VARCHAR(100)
        )
    ''')
    db.commit()
    return db, cursor

# Initialize DB on load
try:
    conn, cursor = get_db_connection()
    conn.close()
    print("Database configured and connected.")
except Exception as e:
    print("Database Initialization Error:", e)

# ==========================================
# FLASK ROUTES & ENDPOINTS
# ==========================================

@app.route("/")
def index():
    conn, cursor = get_db_connection()
    
    # SQL Query: SELECT
    cursor.execute("SELECT * FROM flights")
    flights_data = cursor.fetchall()
    
    cursor.execute("SELECT * FROM bookings")
    bookings_data = cursor.fetchall()
    
    cursor.execute("SELECT * FROM routes")
    routes_data = cursor.fetchall()
    
    conn.close()
    
    return render_template_string(HTML_TEMPLATE, 
                                  flights_json=json.dumps(flights_data),
                                  bookings_json=json.dumps(bookings_data),
                                  routes_json=json.dumps(routes_data))

@app.route("/sync", methods=["POST"])
def sync():
    data = request.json
    conn, cursor = get_db_connection()
    
    # SQL Query: DELETE (Clear all before insert to act as a proper sync)
    cursor.execute("DELETE FROM flights")
    for f in data.get('flights', []):
        # SQL Query: INSERT
        cursor.execute('''
            INSERT INTO flights (id, number, airline, origin, dest, date, time, seats, price, duration, status, created)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (f['id'], f['number'], f['airline'], f['origin'], f['dest'], f['date'], f['time'], f['seats'], f['price'], f.get('duration',''), f['status'], f.get('created', '')))

    cursor.execute("DELETE FROM bookings")
    for b in data.get('bookings', []):
        cursor.execute('''
            INSERT INTO bookings (id, name, email, phone, flightId, flightNumber, origin, dest, cls, price, passport, status, date, time, created)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (b['id'], b['name'], b['email'], b['phone'], b['flightId'], b['flightNumber'], b['origin'], b['dest'], b['cls'], b['price'], b['passport'], b['status'], b['date'], b['time'], b.get('created', '')))

    cursor.execute("DELETE FROM routes")
    for r in data.get('routes', []):
        cursor.execute('''
            INSERT INTO routes (id, origin, originCode, dest, destCode, distance, avgDuration)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        ''', (r['id'], r['origin'], r.get('originCode',''), r['dest'], r.get('destCode',''), r.get('distance', 0), r.get('avgDuration','')))
        
    conn.commit()
    conn.close()
    
    return jsonify({"status": "success", "message": "Database synchronized successfully"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
    
# ==========================================
# FRONTEND HTML TEMPLATE
# ==========================================
HTML_TEMPLATE = r\"\"\"
""" + html_content + "\"\"\"\n"

with open(r"c:\Users\aknvb\practice\Airline\app.py", 'w', encoding='utf-8') as fw:
    fw.write(python_code)

print("Generated app.py successfully!")
