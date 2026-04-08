from flask import Flask, render_template_string, request, jsonify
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
            payment_method VARCHAR(100),
            doc_verified VARCHAR(50),
            cancel_reason VARCHAR(255),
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
    try:
        cursor.execute("ALTER TABLE bookings ADD COLUMN payment_method VARCHAR(100) DEFAULT 'Not Specified'")
        cursor.execute("ALTER TABLE bookings ADD COLUMN doc_verified VARCHAR(50) DEFAULT 'No'")
        cursor.execute("ALTER TABLE bookings ADD COLUMN cancel_reason VARCHAR(255) DEFAULT ''")
    except:
        pass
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
            INSERT INTO bookings (id, name, email, phone, flightId, flightNumber, origin, dest, cls, price, passport, status, date, time, payment_method, doc_verified, cancel_reason, created)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (b['id'], b['name'], b['email'], b['phone'], b['flightId'], b['flightNumber'], b['origin'], b['dest'], b['cls'], b['price'], b['passport'], b['status'], b['date'], b['time'], b.get('paymentMethod', 'Not Specified'), b.get('docVerified', 'No'), b.get('cancelReason', ''), b.get('created', '')))

    cursor.execute("DELETE FROM routes")
    for r in data.get('routes', []):
        cursor.execute('''
            INSERT INTO routes (id, origin, originCode, dest, destCode, distance, avgDuration)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        ''', (r['id'], r['origin'], r.get('originCode',''), r['dest'], r.get('destCode',''), r.get('distance', 0), r.get('avgDuration','')))
        
    conn.commit()
    conn.close()
    
    return jsonify({"status": "success", "message": "Database synchronized successfully"})

# (Moved app.run to bottom)
    
# ==========================================
# FRONTEND HTML TEMPLATE
# ==========================================
HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>SkyWave Airline Management System</title>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
<style>
  :root {
    --navy: #1f2e44;
    --navy2: #112240;
    --navy3: #1a3461;
    --gold: #f0a500;
    --gold2: #ffd166;
    --accent: #00c6ff;
    --success: #22c55e;
    --danger: #ef4444;
    --warning: #f59e0b;
    --text: #e8eaf0;
    --text2: #a8b4c8;
    --text3: #6b7a96;
    --border: rgba(255,255,255,0.08);
    --card: rgba(17,34,64,0.85);
    --card2: rgba(26,52,97,0.5);
    --radius: 12px;
    --radius2: 8px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Sora', sans-serif;
    background: var(--navy);
    color: var(--text);
    min-height: 100vh;
    display: flex;
    overflow-x: hidden;
  }
  /* Animated background */
  body::before {
    content: '';
    position: fixed;
    top: -50%;
    left: -20%;
    width: 600px;
    height: 600px;
    background: radial-gradient(circle, rgba(0,198,255,0.06) 0%, transparent 70%);
    pointer-events: none;
    z-index: 0;
  }
  body::after {
    content: '';
    position: fixed;
    bottom: -30%;
    right: -10%;
    width: 500px;
    height: 500px;
    background: radial-gradient(circle, rgba(240,165,0,0.05) 0%, transparent 70%);
    pointer-events: none;
    z-index: 0;
  }

  /* SIDEBAR */
  .sidebar {
    width: 240px;
    min-height: 100vh;
    background: var(--navy2);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    position: fixed;
    top: 0; left: 0;
    z-index: 100;
  }
  .logo {
    padding: 24px 20px 20px;
    border-bottom: 1px solid var(--border);
  }
  .logo-icon {
    font-size: 28px;
    margin-bottom: 6px;
  }
  .logo-name {
    font-size: 18px;
    font-weight: 700;
    color: var(--gold);
    letter-spacing: 0.5px;
  }
  .logo-sub {
    font-size: 10px;
    color: var(--text3);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 2px;
  }
  .nav {
    padding: 16px 12px;
    flex: 1;
  }
  .nav-section {
    font-size: 10px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--text3);
    padding: 8px 8px 4px;
    margin-top: 8px;
  }
  .nav-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border-radius: var(--radius2);
    cursor: pointer;
    font-size: 13.5px;
    color: var(--text2);
    margin-bottom: 2px;
    transition: all 0.2s;
    border: 1px solid transparent;
  }
  .nav-item:hover { background: var(--card2); color: var(--text); }
  .nav-item.active {
    background: linear-gradient(135deg, rgba(0,198,255,0.15), rgba(240,165,0,0.1));
    color: var(--gold2);
    border-color: rgba(240,165,0,0.2);
    font-weight: 500;
  }
  .nav-item .nav-icon { font-size: 16px; width: 20px; text-align: center; }
  .sidebar-footer {
    padding: 16px 20px;
    border-top: 1px solid var(--border);
    font-size: 11px;
    color: var(--text3);
    text-align: center;
  }

  /* MAIN CONTENT */
  .main {
    margin-left: 240px;
    flex: 1;
    position: relative;
    z-index: 1;
  }
  .topbar {
    background: rgba(10,22,40,0.9);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
    padding: 16px 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 50;
  }
  .topbar-title { font-size: 20px; font-weight: 600; }
  .topbar-title span { color: var(--gold); }
  .topbar-right { display: flex; align-items: center; gap: 16px; }
  .badge-live {
    background: rgba(34,197,94,0.15);
    color: var(--success);
    border: 1px solid rgba(34,197,94,0.3);
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 5px;
  }
  .dot-live {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--success);
    animation: pulse 2s infinite;
  }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
  .admin-avatar {
    width: 36px; height: 36px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--gold), var(--accent));
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 13px;
    color: var(--navy);
  }

  .content { padding: 28px 32px; }

  /* PAGE SECTIONS */
  .page { display: none; }
  .page.active { display: block; animation: fadeIn 0.3s ease; }
  @keyframes fadeIn { from{opacity:0;transform:translateY(8px)} to{opacity:1;transform:translateY(0)} }

  /* STAT CARDS */
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 28px;
  }
  .stat-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s, border-color 0.2s;
  }
  .stat-card:hover { transform: translateY(-2px); border-color: rgba(240,165,0,0.3); }
  .stat-card::before {
    content: '';
    position: absolute;
    top: 0; right: 0;
    width: 80px; height: 80px;
    border-radius: 50%;
    opacity: 0.08;
    transform: translate(20px, -20px);
  }
  .stat-card.blue::before { background: var(--accent); }
  .stat-card.gold::before { background: var(--gold); }
  .stat-card.green::before { background: var(--success); }
  .stat-card.red::before { background: var(--danger); }
  .stat-icon { font-size: 22px; margin-bottom: 10px; }
  .stat-value { font-size: 28px; font-weight: 700; color: var(--text); margin-bottom: 4px; font-family: 'JetBrains Mono', monospace; }
  .stat-label { font-size: 12px; color: var(--text3); text-transform: uppercase; letter-spacing: 0.5px; }
  .stat-change { font-size: 11px; margin-top: 8px; }
  .stat-change.up { color: var(--success); }
  .stat-change.down { color: var(--danger); }

  /* CARDS */
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
    margin-bottom: 20px;
  }
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
  }
  .card-title { font-size: 15px; font-weight: 600; color: var(--text); }
  .card-subtitle { font-size: 12px; color: var(--text3); margin-top: 2px; }

  /* BUTTONS */
  .btn {
    padding: 9px 18px;
    border-radius: var(--radius2);
    border: none;
    cursor: pointer;
    font-family: 'Sora', sans-serif;
    font-size: 13px;
    font-weight: 500;
    transition: all 0.2s;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .btn-primary {
    background: linear-gradient(135deg, var(--gold), #e09000);
    color: var(--navy);
  }
  .btn-primary:hover { opacity: 0.9; transform: translateY(-1px); }
  .btn-outline {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text2);
  }
  .btn-outline:hover { border-color: var(--gold); color: var(--gold); }
  .btn-danger {
    background: rgba(239,68,68,0.15);
    border: 1px solid rgba(239,68,68,0.3);
    color: var(--danger);
  }
  .btn-danger:hover { background: rgba(239,68,68,0.25); }
  .btn-success {
    background: rgba(34,197,94,0.15);
    border: 1px solid rgba(34,197,94,0.3);
    color: var(--success);
  }
  .btn-sm { padding: 5px 10px; font-size: 11px; }

  /* FORMS */
  .form-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-bottom: 20px;
  }
  .form-grid-3 { grid-template-columns: 1fr 1fr 1fr; }
  .form-group { display: flex; flex-direction: column; gap: 6px; }
  .form-label { font-size: 11px; color: var(--text3); text-transform: uppercase; letter-spacing: 0.5px; }
  .form-input {
    background: rgba(255,255,255,0.05);
    border: 1px solid var(--border);
    border-radius: var(--radius2);
    padding: 10px 14px;
    font-family: 'Sora', sans-serif;
    font-size: 13px;
    color: var(--text);
    outline: none;
    transition: border-color 0.2s;
  }
  .form-input:focus { border-color: var(--gold); }
  .form-input option { background: var(--navy2); }
  select.form-input { cursor: pointer; }

  /* TABLE */
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  thead tr { border-bottom: 1px solid var(--border); }
  th {
    padding: 10px 14px;
    text-align: left;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--text3);
    font-weight: 500;
  }
  td { padding: 13px 14px; border-bottom: 1px solid rgba(255,255,255,0.04); color: var(--text2); }
  tr:last-child td { border-bottom: none; }
  tr:hover td { background: rgba(255,255,255,0.02); color: var(--text); }
  .mono { font-family: 'JetBrains Mono', monospace; font-size: 12px; color: var(--accent); }

  /* BADGES */
  .badge {
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.3px;
    text-transform: uppercase;
  }
  .badge-active { background: rgba(34,197,94,0.15); color: var(--success); border: 1px solid rgba(34,197,94,0.25); }
  .badge-delayed { background: rgba(245,158,11,0.15); color: var(--warning); border: 1px solid rgba(245,158,11,0.25); }
  .badge-cancelled { background: rgba(239,68,68,0.15); color: var(--danger); border: 1px solid rgba(239,68,68,0.25); }
  .badge-boarding { background: rgba(0,198,255,0.15); color: var(--accent); border: 1px solid rgba(0,198,255,0.25); }
  .badge-economy { background: rgba(168,180,200,0.1); color: var(--text3); border: 1px solid var(--border); }
  .badge-business { background: rgba(240,165,0,0.15); color: var(--gold); border: 1px solid rgba(240,165,0,0.3); }
  .badge-first { background: rgba(200,150,255,0.15); color: #c896ff; border: 1px solid rgba(200,150,255,0.3); }
  .badge-confirmed { background: rgba(34,197,94,0.15); color: var(--success); border: 1px solid rgba(34,197,94,0.25); }
  .badge-pending { background: rgba(245,158,11,0.15); color: var(--warning); border: 1px solid rgba(245,158,11,0.25); }
  .badge-cancelled-b { background: rgba(239,68,68,0.15); color: var(--danger); border: 1px solid rgba(239,68,68,0.25); }

  /* SEARCH BAR */
  .search-row {
    display: flex;
    gap: 12px;
    margin-bottom: 20px;
    align-items: center;
    flex-wrap: wrap;
  }
  .search-input {
    flex: 1;
    min-width: 200px;
    background: rgba(255,255,255,0.05);
    border: 1px solid var(--border);
    border-radius: var(--radius2);
    padding: 9px 14px 9px 36px;
    font-family: 'Sora', sans-serif;
    font-size: 13px;
    color: var(--text);
    outline: none;
    transition: border-color 0.2s;
    position: relative;
  }
  .search-input:focus { border-color: var(--gold); }
  .search-wrap { position: relative; flex: 1; min-width: 200px; }
  .search-icon {
    position: absolute;
    left: 12px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text3);
    font-size: 14px;
    pointer-events: none;
  }

  /* MODAL */
  .modal-overlay {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(5,12,25,0.85);
    backdrop-filter: blur(4px);
    z-index: 200;
    align-items: center;
    justify-content: center;
  }
  .modal-overlay.open { display: flex; }
  .modal {
    background: var(--navy2);
    border: 1px solid rgba(240,165,0,0.2);
    border-radius: var(--radius);
    padding: 28px;
    width: 560px;
    max-width: 95vw;
    max-height: 90vh;
    overflow-y: auto;
    animation: slideUp 0.3s ease;
  }
  @keyframes slideUp { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
  .modal-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 22px;
  }
  .modal-title { font-size: 16px; font-weight: 600; }
  .modal-close {
    background: none;
    border: none;
    color: var(--text3);
    cursor: pointer;
    font-size: 20px;
    line-height: 1;
    padding: 2px 6px;
    border-radius: 4px;
  }
  .modal-close:hover { background: rgba(255,255,255,0.05); color: var(--text); }

  /* TOAST */
  .toast-container {
    position: fixed;
    bottom: 24px;
    right: 24px;
    z-index: 999;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .toast {
    background: var(--navy2);
    border: 1px solid var(--border);
    border-radius: var(--radius2);
    padding: 12px 18px;
    font-size: 13px;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 8px;
    animation: toastIn 0.3s ease;
    min-width: 260px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
  }
  .toast.success { border-left: 3px solid var(--success); }
  .toast.error { border-left: 3px solid var(--danger); }
  .toast.info { border-left: 3px solid var(--accent); }
  @keyframes toastIn { from{opacity:0;transform:translateX(20px)} to{opacity:1;transform:translateX(0)} }

  /* EMPTY STATE */
  .empty-state {
    text-align: center;
    padding: 48px 24px;
    color: var(--text3);
  }
  .empty-icon { font-size: 40px; margin-bottom: 12px; }
  .empty-state h3 { font-size: 15px; color: var(--text2); margin-bottom: 6px; }
  .empty-state p { font-size: 13px; }

  /* ROUTE DISPLAY */
  .route-display {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
  }
  .route-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 500;
    color: var(--text);
  }
  .route-arrow { color: var(--gold); font-size: 12px; }

  /* DASHBOARD RECENT */
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }

  /* SUMMARY ROW */
  .summary-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid var(--border);
    font-size: 13px;
  }
  .summary-item:last-child { border-bottom: none; }
  .summary-label { color: var(--text2); }
  .summary-value { font-weight: 500; color: var(--text); }

  @media (max-width: 900px) {
    .sidebar { width: 60px; }
    .sidebar .logo-name, .sidebar .logo-sub, .sidebar .nav-section, .sidebar .nav-item span, .sidebar-footer { display: none; }
    .main { margin-left: 60px; }
    .nav-item { justify-content: center; padding: 10px; }
    .stats-grid { grid-template-columns: 1fr 1fr; }
    .two-col { grid-template-columns: 1fr; }
    .form-grid { grid-template-columns: 1fr; }
    .form-grid-3 { grid-template-columns: 1fr; }
    .content { padding: 16px; }
  }
</style>
</head>
<body>

<!-- SIDEBAR -->
<aside class="sidebar">
  <div class="logo">
    <div class="logo-icon">✈️</div>
    <div class="logo-name">SkyWave</div>
    <div class="logo-sub">Airline Management</div>
  </div>
  <nav class="nav">
    <div class="nav-section">Main</div>
    <div class="nav-item active" onclick="navigate('dashboard', this)">
      <span class="nav-icon">📊</span><span>Dashboard</span>
    </div>
    <div class="nav-section">Operations</div>
    <div class="nav-item" onclick="navigate('flights', this)">
      <span class="nav-icon">🛫</span><span>Flights</span>
    </div>
    <div class="nav-item" onclick="navigate('bookings', this)">
      <span class="nav-icon">🎟️</span><span>Bookings</span>
    </div>
    <div class="nav-item" onclick="navigate('passengers', this)">
      <span class="nav-icon">👤</span><span>Passengers</span>
    </div>
    <div class="nav-section">Management</div>
    <div class="nav-item" onclick="navigate('routes', this)">
      <span class="nav-icon">🗺️</span><span>Routes</span>
    </div>
    <div class="nav-item" onclick="navigate('reports', this)">
      <span class="nav-icon">📈</span><span>Reports</span>
    </div>
  </nav>
  <div class="sidebar-footer">v1.0 &bull; SkyWave AMS</div>
</aside>

<!-- MAIN -->
<main class="main">
  <div class="topbar">
    <div>
      <div class="topbar-title" id="page-title">Dashboard <span>Overview</span></div>
    </div>
    <div class="topbar-right">
      <div class="badge-live"><div class="dot-live"></div> System Live</div>
      <div style="font-size:12px;color:var(--text3);" id="clock"></div>
      <div class="admin-avatar" style="cursor:pointer;" onclick="openModal('profile-modal')">AD</div>
    </div>
  </div>

  <div class="content">

    <!-- DASHBOARD PAGE -->
    <div class="page active" id="page-dashboard">
      <div class="stats-grid">
        <div class="stat-card blue">
          <div class="stat-icon">✈️</div>
          <div class="stat-value" id="stat-flights">0</div>
          <div class="stat-label">Total Flights</div>
          <div class="stat-change up" id="stat-active-flights">0 active</div>
        </div>
        <div class="stat-card gold">
          <div class="stat-icon">👥</div>
          <div class="stat-value" id="stat-passengers">0</div>
          <div class="stat-label">Passengers</div>
          <div class="stat-change up" id="stat-bookings-count">0 bookings</div>
        </div>
        <div class="stat-card green">
          <div class="stat-icon">💰</div>
          <div class="stat-value" id="stat-revenue">₹0</div>
          <div class="stat-label">Total Revenue</div>
          <div class="stat-change up">from confirmed bookings</div>
        </div>
        <div class="stat-card red">
          <div class="stat-icon">🗺️</div>
          <div class="stat-value" id="stat-routes">0</div>
          <div class="stat-label">Active Routes</div>
          <div class="stat-change up" id="stat-cities">0 cities</div>
        </div>
      </div>

      <div class="two-col">
        <div class="card">
          <div class="card-header">
            <div><div class="card-title">Recent Flights</div><div class="card-subtitle">Latest scheduled flights</div></div>
            <button class="btn btn-outline" style="font-size:12px;padding:6px 12px;" onclick="navigate('flights',document.querySelector('[onclick*=flights]'))">View All</button>
          </div>
          <div id="dash-recent-flights"><div class="empty-state"><div class="empty-icon">🛫</div><h3>No flights yet</h3><p>Add flights to see them here</p></div></div>
        </div>
        <div class="card">
          <div class="card-header">
            <div><div class="card-title">Recent Bookings</div><div class="card-subtitle">Latest reservations</div></div>
            <button class="btn btn-outline" style="font-size:12px;padding:6px 12px;" onclick="navigate('bookings',document.querySelector('[onclick*=bookings]'))">View All</button>
          </div>
          <div id="dash-recent-bookings"><div class="empty-state"><div class="empty-icon">🎟️</div><h3>No bookings yet</h3><p>Book a flight to see them here</p></div></div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div><div class="card-title">Quick System Summary</div></div>
        </div>
        <div id="dash-summary">
          <div class="summary-item"><span class="summary-label">Total Flights Added</span><span class="summary-value" id="sum-flights">0</span></div>
          <div class="summary-item"><span class="summary-label">Confirmed Bookings</span><span class="summary-value" id="sum-confirmed">0</span></div>
          <div class="summary-item"><span class="summary-label">Pending Bookings</span><span class="summary-value" id="sum-pending">0</span></div>
          <div class="summary-item"><span class="summary-label">Cancelled Bookings</span><span class="summary-value" id="sum-cancelled">0</span></div>
          <div class="summary-item"><span class="summary-label">Economy Seats Booked</span><span class="summary-value" id="sum-economy">0</span></div>
          <div class="summary-item"><span class="summary-label">Business Seats Booked</span><span class="summary-value" id="sum-business">0</span></div>
          <div class="summary-item"><span class="summary-label">First Class Seats Booked</span><span class="summary-value" id="sum-first">0</span></div>
        </div>
      </div>
    </div>

    <!-- FLIGHTS PAGE -->
    <div class="page" id="page-flights">
      <div class="card">
        <div class="card-header">
          <div><div class="card-title">Add New Flight</div><div class="card-subtitle">Schedule a new flight</div></div>
        </div>
        <div class="form-grid">
          <div class="form-group">
            <label class="form-label">Flight Number</label>
            <input class="form-input" id="f-number" placeholder="e.g. SW-1042" />
          </div>
          <div class="form-group">
            <label class="form-label">Airline</label>
            <input class="form-input" id="f-airline" placeholder="e.g. SkyWave Air" />
          </div>
          <div class="form-group">
            <label class="form-label">Origin City</label>
            <input class="form-input" id="f-origin" placeholder="e.g. Chennai" />
          </div>
          <div class="form-group">
            <label class="form-label">Destination City</label>
            <input class="form-input" id="f-dest" placeholder="e.g. Mumbai" />
          </div>
          <div class="form-group">
            <label class="form-label">Departure Date</label>
            <input class="form-input" id="f-date" type="date" />
          </div>
          <div class="form-group">
            <label class="form-label">Departure Time</label>
            <input class="form-input" id="f-time" type="time" />
          </div>
          <div class="form-group">
            <label class="form-label">Total Seats</label>
            <input class="form-input" id="f-seats" type="number" placeholder="e.g. 180" min="1" />
          </div>
          <div class="form-group">
            <label class="form-label">Base Price (₹)</label>
            <input class="form-input" id="f-price" type="number" placeholder="e.g. 5000" min="1" />
          </div>
          <div class="form-group">
            <label class="form-label">Duration (hrs)</label>
            <input class="form-input" id="f-duration" placeholder="e.g. 2h 30m" />
          </div>
          <div class="form-group">
            <label class="form-label">Status</label>
            <select class="form-input" id="f-status">
              <option value="Active">Active</option>
              <option value="Boarding">Boarding</option>
              <option value="Delayed">Delayed</option>
              <option value="Cancelled">Cancelled</option>
            </select>
          </div>
        </div>
        <button class="btn btn-primary" onclick="addFlight()">➕ Add Flight</button>
      </div>

      <div class="card">
        <div class="card-header">
          <div><div class="card-title">All Flights</div></div>
          <div style="display:flex;gap:8px;align-items:center;">
            <span style="font-size:12px;color:var(--text3);" id="flight-count">0 flights</span>
          </div>
        </div>
        <div class="search-row">
          <div class="search-wrap">
            <span class="search-icon">🔍</span>
            <input class="search-input form-input" id="flight-search" placeholder="Search by flight no., origin, destination..." oninput="renderFlights()" style="padding-left:36px;" />
          </div>
          <select class="form-input" id="flight-status-filter" onchange="renderFlights()" style="width:150px;">
            <option value="">All Status</option>
            <option value="Active">Active</option>
            <option value="Boarding">Boarding</option>
            <option value="Delayed">Delayed</option>
            <option value="Cancelled">Cancelled</option>
          </select>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Flight No.</th>
                <th>Airline</th>
                <th>Route</th>
                <th>Date & Time</th>
                <th>Seats</th>
                <th>Price</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody id="flights-table"></tbody>
          </table>
        </div>
        <div id="flights-empty" class="empty-state" style="display:none;">
          <div class="empty-icon">🛫</div>
          <h3>No flights found</h3>
          <p>Add a flight above or change your search filters</p>
        </div>
      </div>
    </div>

    <!-- BOOKINGS PAGE -->
    <div class="page" id="page-bookings">
      <div class="card">
        <div class="card-header">
          <div><div class="card-title">New Booking</div><div class="card-subtitle">Reserve a seat for a passenger</div></div>
        </div>
        <div class="form-grid">
          <div class="form-group">
            <label class="form-label">Passenger Name</label>
            <input class="form-input" id="b-name" placeholder="Full name" />
          </div>
          <div class="form-group">
            <label class="form-label">Email</label>
            <input class="form-input" id="b-email" type="email" placeholder="email@example.com" />
          </div>
          <div class="form-group">
            <label class="form-label">Phone</label>
            <input class="form-input" id="b-phone" placeholder="+91 XXXXX XXXXX" />
          </div>
          <div class="form-group">
            <label class="form-label">Select Flight</label>
            <select class="form-input" id="b-flight" onchange="updateBookingPrice()">
              <option value="">-- Choose a flight --</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Seat Class</label>
            <select class="form-input" id="b-class" onchange="updateBookingPrice()">
              <option value="Economy">Economy (1x)</option>
              <option value="Business">Business (2.5x)</option>
              <option value="First">First Class (4x)</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Calculated Price (₹)</label>
            <input class="form-input" id="b-price" placeholder="Select a flight" readonly style="opacity:0.7;" />
          </div>
          <div class="form-group">
            <label class="form-label">Passport / ID No.</label>
            <input class="form-input" id="b-passport" placeholder="e.g. A1234567" />
          </div>
          <div class="form-group">
            <label class="form-label">Payment Method</label>
            <select class="form-input" id="b-payment">
              <option value="Credit Card">Credit Card</option>
              <option value="UPI">UPI</option>
              <option value="Net Banking">Net Banking</option>
              <option value="Cash at Counter">Cash at Counter</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">Verification Document</label>
            <input class="form-input" id="b-doc" type="file" accept=".pdf,image/*" style="padding: 7px 14px;" />
          </div>
          <div class="form-group">
            <label class="form-label">Booking Status</label>
            <select class="form-input" id="b-status">
              <option value="Confirmed">Confirmed</option>
              <option value="Pending">Pending</option>
            </select>
          </div>
        </div>
        <button class="btn btn-primary" onclick="addBooking()">🎟️ Connect Payment & Confirm</button>
      </div>

      <div class="card">
        <div class="card-header">
          <div><div class="card-title">All Bookings</div></div>
          <span style="font-size:12px;color:var(--text3);" id="booking-count">0 bookings</span>
        </div>
        <div class="search-row">
          <div class="search-wrap">
            <span class="search-icon">🔍</span>
            <input class="search-input form-input" id="booking-search" placeholder="Search by name, flight, booking ID..." oninput="renderBookings()" style="padding-left:36px;" />
          </div>
          <select class="form-input" id="booking-status-filter" onchange="renderBookings()" style="width:150px;">
            <option value="">All Status</option>
            <option value="Confirmed">Confirmed</option>
            <option value="Pending">Pending</option>
            <option value="Cancelled">Cancelled</option>
          </select>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Passenger</th>
                <th>Flight</th>
                <th>Route</th>
                <th>Class</th>
                <th>Price</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody id="bookings-table"></tbody>
          </table>
        </div>
        <div id="bookings-empty" class="empty-state" style="display:none;">
          <div class="empty-icon">🎟️</div>
          <h3>No bookings found</h3>
          <p>Make a booking above or change your filters</p>
        </div>
      </div>
    </div>

    <!-- PASSENGERS PAGE -->
    <div class="page" id="page-passengers">
      <div class="card">
        <div class="card-header">
          <div><div class="card-title">Passenger Directory</div><div class="card-subtitle">All passengers who have booked flights</div></div>
          <span style="font-size:12px;color:var(--text3);" id="passenger-count">0 passengers</span>
        </div>
        <div class="search-row">
          <div class="search-wrap">
            <span class="search-icon">🔍</span>
            <input class="search-input form-input" id="passenger-search" placeholder="Search passengers..." oninput="renderPassengers()" style="padding-left:36px;" />
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>#</th><th>Name</th><th>Email</th><th>Phone</th><th>Passport / ID</th><th>Flights</th><th>Total Spent</th></tr>
            </thead>
            <tbody id="passengers-table"></tbody>
          </table>
        </div>
        <div id="passengers-empty" class="empty-state" style="display:none;">
          <div class="empty-icon">👤</div>
          <h3>No passengers yet</h3>
          <p>Passengers appear here when a booking is made</p>
        </div>
      </div>
    </div>

    <!-- ROUTES PAGE -->
    <div class="page" id="page-routes">
      <div class="card">
        <div class="card-header">
          <div><div class="card-title">Add Route</div></div>
        </div>
        <div class="form-grid">
          <div class="form-group">
            <label class="form-label">Origin City</label>
            <input class="form-input" id="r-origin" placeholder="e.g. Chennai" />
          </div>
          <div class="form-group">
            <label class="form-label">Origin Code</label>
            <input class="form-input" id="r-origin-code" placeholder="e.g. MAA" maxlength="3" style="text-transform:uppercase;" />
          </div>
          <div class="form-group">
            <label class="form-label">Destination City</label>
            <input class="form-input" id="r-dest" placeholder="e.g. Mumbai" />
          </div>
          <div class="form-group">
            <label class="form-label">Destination Code</label>
            <input class="form-input" id="r-dest-code" placeholder="e.g. BOM" maxlength="3" style="text-transform:uppercase;" />
          </div>
          <div class="form-group">
            <label class="form-label">Distance (km)</label>
            <input class="form-input" id="r-distance" type="number" placeholder="e.g. 1100" />
          </div>
          <div class="form-group">
            <label class="form-label">Average Duration</label>
            <input class="form-input" id="r-avg-duration" placeholder="e.g. 2h 10m" />
          </div>
        </div>
        <button class="btn btn-primary" onclick="addRoute()">➕ Add Route</button>
      </div>

      <div class="card">
        <div class="card-header"><div class="card-title">All Routes</div><span style="font-size:12px;color:var(--text3);" id="route-count">0 routes</span></div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>#</th><th>Route</th><th>Distance</th><th>Avg. Duration</th><th>Flights on Route</th><th>Actions</th></tr>
            </thead>
            <tbody id="routes-table"></tbody>
          </table>
        </div>
        <div id="routes-empty" class="empty-state" style="display:none;">
          <div class="empty-icon">🗺️</div>
          <h3>No routes added</h3>
          <p>Add a route above</p>
        </div>
      </div>
    </div>

    <!-- REPORTS PAGE -->
    <div class="page" id="page-reports">
      <div class="stats-grid">
        <div class="stat-card blue">
          <div class="stat-icon">💺</div>
          <div class="stat-value" id="rep-occupancy">0%</div>
          <div class="stat-label">Avg Seat Occupancy</div>
        </div>
        <div class="stat-card gold">
          <div class="stat-icon">💸</div>
          <div class="stat-value" id="rep-avg-ticket">₹0</div>
          <div class="stat-label">Avg Ticket Price</div>
        </div>
        <div class="stat-card green">
          <div class="stat-icon">✅</div>
          <div class="stat-value" id="rep-confirm-rate">0%</div>
          <div class="stat-label">Confirmation Rate</div>
        </div>
        <div class="stat-card red">
          <div class="stat-icon">❌</div>
          <div class="stat-value" id="rep-cancel-rate">0%</div>
          <div class="stat-label">Cancellation Rate</div>
        </div>
      </div>

      <div class="two-col">
        <div class="card">
          <div class="card-header"><div class="card-title">Booking Class Breakdown</div></div>
          <div id="class-breakdown"></div>
        </div>
        <div class="card">
          <div class="card-header"><div class="card-title">Flight Status Overview</div></div>
          <div id="status-breakdown"></div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div class="card-title">Top Routes by Bookings</div>
        </div>
        <div id="top-routes"></div>
      </div>
    </div>

  </div><!-- /content -->
</main>

<!-- MODAL for edit flight -->
<div class="modal-overlay" id="edit-flight-modal">
  <div class="modal">
    <div class="modal-header">
      <div class="modal-title">✏️ Edit Flight</div>
      <button class="modal-close" onclick="closeModal('edit-flight-modal')">✕</button>
    </div>
    <div class="form-grid">
      <div class="form-group"><label class="form-label">Flight Number</label><input class="form-input" id="ef-number" /></div>
      <div class="form-group"><label class="form-label">Airline</label><input class="form-input" id="ef-airline" /></div>
      <div class="form-group"><label class="form-label">Origin</label><input class="form-input" id="ef-origin" /></div>
      <div class="form-group"><label class="form-label">Destination</label><input class="form-input" id="ef-dest" /></div>
      <div class="form-group"><label class="form-label">Date</label><input class="form-input" id="ef-date" type="date" /></div>
      <div class="form-group"><label class="form-label">Time</label><input class="form-input" id="ef-time" type="time" /></div>
      <div class="form-group"><label class="form-label">Seats</label><input class="form-input" id="ef-seats" type="number" /></div>
      <div class="form-group"><label class="form-label">Price (₹)</label><input class="form-input" id="ef-price" type="number" /></div>
      <div class="form-group"><label class="form-label">Duration</label><input class="form-input" id="ef-duration" /></div>
      <div class="form-group"><label class="form-label">Status</label>
        <select class="form-input" id="ef-status">
          <option>Active</option><option>Boarding</option><option>Delayed</option><option>Cancelled</option>
        </select>
      </div>
    </div>
    <input type="hidden" id="ef-id" />
    <div style="display:flex;gap:10px;margin-top:8px;">
      <button class="btn btn-primary" onclick="saveEditFlight()">💾 Save Changes</button>
      <button class="btn btn-outline" onclick="closeModal('edit-flight-modal')">Cancel</button>
    </div>
  </div>
</div>


<!-- E-TICKET NOTIFICATION MODAL -->
<div class="modal-overlay" id="ticket-modal">
  <div class="modal" style="width:400px; background:linear-gradient(145deg, var(--navy2), #0a1122); border-color:var(--accent);">
    <div class="modal-header" style="border-bottom:1px dashed var(--text3); padding-bottom:10px;">
      <div class="modal-title" style="color:var(--accent);">🎫 E-Ticket Confirmed!</div>
      <button class="modal-close" onclick="closeModal('ticket-modal')">✕</button>
    </div>
    <div style="padding:10px 0; text-align:center;">
        <h2 style="font-size:24px; font-family:'JetBrains Mono',monospace; color:var(--gold); margin-bottom:5px;" id="tk-id">SW-XXX</h2>
        <div style="font-size:12px; color:var(--text3);">Passenger: <strong style="color:var(--text);" id="tk-name">Name</strong></div>
    </div>
    <div style="background:rgba(255,255,255,0.02); border-radius:8px; padding:15px; margin-bottom:15px; border:1px solid var(--border);">
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; font-size:13px;">
            <span style="color:var(--text2);">Flight</span> <strong id="tk-flight">FL-123</strong>
        </div>
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; font-size:13px;">
            <span style="color:var(--text2);">Route</span> <strong id="tk-route">MAA → BOM</strong>
        </div>
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; font-size:13px;">
            <span style="color:var(--text2);">Schedule</span> <strong id="tk-time">Date time</strong>
        </div>
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; font-size:13px;">
            <span style="color:var(--text2);">Class</span> <strong id="tk-cls">Economy</strong>
        </div>
        <div style="border-top:1px dashed rgba(255,255,255,0.1); margin:10px 0;"></div>
        <div style="display:flex; justify-content:space-between; font-size:14px;">
            <span style="color:var(--text2);">Total Paid</span> <strong style="color:var(--success);" id="tk-price">₹0</strong>
        </div>
    </div>
    <button class="btn btn-primary" style="width:100%; justify-content:center;" onclick="closeModal('ticket-modal')">✓ Print / Distribute</button>
  </div>
</div>

<!-- CANCEL MODAL -->
<div class="modal-overlay" id="cancel-modal">
  <div class="modal" style="width:400px; border-color:var(--danger);">
    <div class="modal-header">
      <div class="modal-title" style="color:var(--danger);">⚠️ Cancel Booking</div>
      <button class="modal-close" onclick="closeModal('cancel-modal')">✕</button>
    </div>
    <div style="margin-bottom:15px; font-size:13px;">
        <p>Are you sure you want to cancel booking <strong id="c-id" class="mono text-accent"></strong> for <strong id="c-name"></strong>?</p>
        <div style="background:rgba(239,68,68,0.1); padding:10px; border-radius:6px; margin-top:10px;">
            <div style="font-size:11px; color:var(--danger); text-transform:uppercase;">Estimated Refund</div>
            <div style="font-size:18px; font-weight:700; color:var(--text);" id="c-refund">₹0</div>
        </div>
    </div>
    <div class="form-group">
        <label class="form-label">Reason for cancellation</label>
        <textarea class="form-input" id="c-reason" placeholder="e.g. Passenger requested..."></textarea>
    </div>
    <div style="display:flex;gap:10px;margin-top:15px;">
      <button class="btn btn-danger" onclick="confirmCancellation()">Confirm Cancellation</button>
      <button class="btn btn-outline" onclick="closeModal('cancel-modal')">Keep Booking</button>
    </div>
  </div>
</div>

<!-- PROFILE MODAL -->
<div class="modal-overlay" id="profile-modal">
  <div class="modal" style="width:400px; border-color:var(--gold);">
    <div class="modal-header">
      <div class="modal-title">👤 Admin Profile</div>
      <button class="modal-close" onclick="closeModal('profile-modal')">✕</button>
    </div>
    <div style="text-align:center; padding:20px 0;">
        <div class="admin-avatar" style="width:80px; height:80px; font-size:28px; margin:0 auto 10px;">AD</div>
        <h3 style="margin-bottom:2px;" id="prof-name-display">SkyWave Administrator</h3>
        <p style="font-size:12px; color:var(--text3);">System Access Level: Maximum</p>
    </div>
    <div class="form-group" style="margin-bottom:10px;"><label class="form-label">Full Name</label><input class="form-input" id="prof-name" value="Administrator Panel" /></div>
    <div class="form-group" style="margin-bottom:10px;"><label class="form-label">Contact Email</label><input class="form-input" id="prof-email" value="admin@skywave.com" /></div>
    <button class="btn btn-primary" style="width:100%; justify-content:center; margin-top:10px;" onclick="saveProfile()">Save Profile Preferences</button>
  </div>
</div>

<!-- TOAST CONTAINER -->
<div class="toast-container" id="toasts"></div>

<script>
<!-- DATABASE JSON DATA INJECTED HERE -->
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
}

function showETicket(b, f) {
    document.getElementById('tk-id').textContent = b.id;
    document.getElementById('tk-name').textContent = b.name;
    document.getElementById('tk-flight').textContent = b.flightNumber;
    document.getElementById('tk-route').textContent = `${b.origin} → ${b.dest}`;
    document.getElementById('tk-time').textContent = `${b.date} ${b.time}`;
    document.getElementById('tk-cls').textContent = b.cls;
    document.getElementById('tk-price').textContent = `${b.price.toLocaleString()} (${b.paymentMethod})`;
    openModal('ticket-modal');
}
function uid() { return 'SW' + Date.now().toString(36).toUpperCase() + Math.random().toString(36).slice(2,5).toUpperCase(); }

function bookFromDashboard(fid) {
  navigate('bookings', document.querySelector('[onclick*="bookings"]'));
  setTimeout(() => {
    document.getElementById('b-flight').value = fid;
    updateBookingPrice();
  }, 100);
}

// ---- NAVIGATION ----
function navigate(page, el) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById('page-' + page).classList.add('active');
  if (el) el.classList.add('active');
  const titles = { dashboard:'Dashboard <span>Overview</span>', flights:'Flight <span>Management</span>', bookings:'Booking <span>System</span>', passengers:'Passenger <span>Directory</span>', routes:'Route <span>Management</span>', reports:'Analytics <span>& Reports</span>' };
  document.getElementById('page-title').innerHTML = titles[page] || page;
  if (page === 'dashboard') updateDashboard();
  if (page === 'flights') renderFlights();
  if (page === 'bookings') { populateFlightDropdown(); renderBookings(); }
  if (page === 'passengers') renderPassengers();
  if (page === 'routes') renderRoutes();
  if (page === 'reports') renderReports();
}

// ---- CLOCK ----
function updateClock() {
  const now = new Date();
  document.getElementById('clock').textContent = now.toLocaleTimeString('en-IN', { hour:'2-digit', minute:'2-digit', second:'2-digit' });
}
setInterval(updateClock, 1000); updateClock();

// ---- TOAST ----
function toast(msg, type='info') {
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  const icons = { success:'✅', error:'❌', info:'ℹ️' };
  el.innerHTML = `<span>${icons[type]||'ℹ️'}</span><span>${msg}</span>`;
  document.getElementById('toasts').appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

// ---- MODAL ----
function openModal(id) { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }

// ---- BADGE HELPERS ----
function statusBadge(s) {
  const m = { 'Active':'badge-active','Delayed':'badge-delayed','Cancelled':'badge-cancelled','Boarding':'badge-boarding' };
  return `<span class="badge ${m[s]||''}">${s}</span>`;
}
function classBadge(c) {
  const m = { 'Economy':'badge-economy','Business':'badge-business','First':'badge-first' };
  return `<span class="badge ${m[c]||''}">${c}</span>`;
}
function bookingStatusBadge(s) {
  const m = { 'Confirmed':'badge-confirmed','Pending':'badge-pending','Cancelled':'badge-cancelled-b' };
  return `<span class="badge ${m[s]||''}">${s}</span>`;
}

// ---- FLIGHTS ----
function addFlight() {
  const num = document.getElementById('f-number').value.trim();
  const airline = document.getElementById('f-airline').value.trim();
  const origin = document.getElementById('f-origin').value.trim();
  const dest = document.getElementById('f-dest').value.trim();
  const date = document.getElementById('f-date').value;
  const time = document.getElementById('f-time').value;
  const seats = parseInt(document.getElementById('f-seats').value);
  const price = parseInt(document.getElementById('f-price').value);
  const duration = document.getElementById('f-duration').value.trim();
  const status = document.getElementById('f-status').value;

  if (!num || !airline || !origin || !dest || !date || !time || !seats || !price) { toast('Please fill in all required fields', 'error'); return; }

  const flight = { id: uid(), number: num, airline, origin, dest, date, time, seats, price, duration, status, created: new Date().toISOString() };
  flights.unshift(flight);
  save();
  toast(`Flight ${num} added successfully!`, 'success');
  ['f-number','f-airline','f-origin','f-dest','f-date','f-time','f-seats','f-price','f-duration'].forEach(id => document.getElementById(id).value = '');
  document.getElementById('f-status').value = 'Active';
  renderFlights();
}

function renderFlights() {
  const q = (document.getElementById('flight-search')?.value || '').toLowerCase();
  const sf = (document.getElementById('flight-status-filter')?.value || '');
  let list = flights.filter(f =>
    (!q || f.number.toLowerCase().includes(q) || f.origin.toLowerCase().includes(q) || f.dest.toLowerCase().includes(q) || f.airline.toLowerCase().includes(q)) &&
    (!sf || f.status === sf)
  );
  const tbody = document.getElementById('flights-table');
  const empty = document.getElementById('flights-empty');
  document.getElementById('flight-count').textContent = list.length + ' flight' + (list.length !== 1 ? 's' : '');
  if (list.length === 0) { tbody.innerHTML = ''; empty.style.display = 'block'; return; }
  empty.style.display = 'none';
  tbody.innerHTML = list.map(f => `
    <tr>
      <td><span class="mono">${f.number}</span></td>
      <td>${f.airline}</td>
      <td><div class="route-display"><span class="route-code">${f.origin}</span><span class="route-arrow">→</span><span class="route-code">${f.dest}</span></div></td>
      <td><div style="font-size:13px;">${f.date}</div><div style="font-size:11px;color:var(--text3);">${f.time}${f.duration?' · '+f.duration:''}</div></td>
      <td>${f.seats}</td>
      <td style="color:var(--gold);font-family:'JetBrains Mono',monospace;font-size:12px;">₹${f.price.toLocaleString()}</td>
      <td>${statusBadge(f.status)}</td>
      <td><div style="display:flex;gap:6px;">
        <button class="btn btn-outline btn-sm" onclick="editFlight('${f.id}')">✏️</button>
        <button class="btn btn-danger btn-sm" onclick="deleteFlight('${f.id}')">🗑️</button>
      </div></td>
    </tr>
  `).join('');
}

function deleteFlight(id) {
  if (!confirm('Delete this flight? Associated bookings will remain.')) return;
  flights = flights.filter(f => f.id !== id);
  save(); renderFlights(); toast('Flight deleted', 'info');
}

function editFlight(id) {
  const f = flights.find(x => x.id === id); if (!f) return;
  document.getElementById('ef-number').value = f.number;
  document.getElementById('ef-airline').value = f.airline;
  document.getElementById('ef-origin').value = f.origin;
  document.getElementById('ef-dest').value = f.dest;
  document.getElementById('ef-date').value = f.date;
  document.getElementById('ef-time').value = f.time;
  document.getElementById('ef-seats').value = f.seats;
  document.getElementById('ef-price').value = f.price;
  document.getElementById('ef-duration').value = f.duration || '';
  document.getElementById('ef-status').value = f.status;
  document.getElementById('ef-id').value = id;
  openModal('edit-flight-modal');
}

function saveEditFlight() {
  const id = document.getElementById('ef-id').value;
  const f = flights.find(x => x.id === id); if (!f) return;
  f.number = document.getElementById('ef-number').value.trim();
  f.airline = document.getElementById('ef-airline').value.trim();
  f.origin = document.getElementById('ef-origin').value.trim();
  f.dest = document.getElementById('ef-dest').value.trim();
  f.date = document.getElementById('ef-date').value;
  f.time = document.getElementById('ef-time').value;
  f.seats = parseInt(document.getElementById('ef-seats').value);
  f.price = parseInt(document.getElementById('ef-price').value);
  f.duration = document.getElementById('ef-duration').value.trim();
  f.status = document.getElementById('ef-status').value;
  save(); closeModal('edit-flight-modal'); renderFlights(); toast('Flight updated!', 'success');
}

// ---- BOOKINGS ----
function populateFlightDropdown() {
  const sel = document.getElementById('b-flight');
  const activeFlights = flights.filter(f => f.status !== 'Cancelled');
  sel.innerHTML = '<option value="">-- Choose a flight --</option>' +
    activeFlights.map(f => `<option value="${f.id}">${f.number} | ${f.origin} → ${f.dest} | ${f.date} ${f.time}</option>`).join('');
}

function updateBookingPrice() {
  const fid = document.getElementById('b-flight').value;
  const cls = document.getElementById('b-class').value;
  const f = flights.find(x => x.id === fid);
  if (!f) { document.getElementById('b-price').value = ''; return; }
  const mult = { Economy: 1, Business: 2.5, First: 4 }[cls] || 1;
  document.getElementById('b-price').value = '₹' + Math.round(f.price * mult).toLocaleString();
}

function addBooking() {
  const name = document.getElementById('b-name').value.trim();
  const email = document.getElementById('b-email').value.trim();
  const phone = document.getElementById('b-phone').value.trim();
  const fid = document.getElementById('b-flight').value;
  const cls = document.getElementById('b-class').value;
  const passport = document.getElementById('b-passport').value.trim();
  const status = document.getElementById('b-status').value;
  const paymentMethod = document.getElementById('b-payment') ? document.getElementById('b-payment').value : 'Not Specified';
  const docInput = document.getElementById('b-doc');
  const docVerified = (docInput && docInput.files.length > 0) ? "Yes" : "No";

  if (!name || !email || !fid) { toast('Name, email, and flight are required', 'error'); return; }
  const f = flights.find(x => x.id === fid); if (!f) { toast('Flight not found', 'error'); return; }
  const mult = { Economy: 1, Business: 2.5, First: 4 }[cls] || 1;
  const price = Math.round(f.price * mult);

  const booking = { id: uid(), name, email, phone, flightId: fid, flightNumber: f.number, origin: f.origin, dest: f.dest, cls, price, passport, status, date: f.date, time: f.time, paymentMethod, docVerified, created: new Date().toISOString() };
  bookings.unshift(booking);
  save();
  toast(`Booking ${booking.id} confirmed for ${name}!`, 'success');
  
  if (status === 'Confirmed') {
      showETicket(booking, f);
  }

  ['b-name','b-email','b-phone','b-passport'].forEach(id => document.getElementById(id).value = '');
  document.getElementById('b-flight').value = '';
  document.getElementById('b-class').value = 'Economy';
  document.getElementById('b-price').value = '';
  document.getElementById('b-status').value = 'Confirmed';
  if(document.getElementById('b-payment')) document.getElementById('b-payment').value = 'Credit Card';
  if(document.getElementById('b-doc')) document.getElementById('b-doc').value = '';
  renderBookings();
}

function renderBookings() {
  const q = (document.getElementById('booking-search')?.value || '').toLowerCase();
  const sf = (document.getElementById('booking-status-filter')?.value || '');
  let list = bookings.filter(b =>
    (!q || b.name.toLowerCase().includes(q) || b.id.toLowerCase().includes(q) || b.flightNumber.toLowerCase().includes(q) || b.origin.toLowerCase().includes(q) || b.dest.toLowerCase().includes(q)) &&
    (!sf || b.status === sf)
  );
  const tbody = document.getElementById('bookings-table');
  const empty = document.getElementById('bookings-empty');
  document.getElementById('booking-count').textContent = list.length + ' booking' + (list.length !== 1 ? 's' : '');
  if (list.length === 0) { tbody.innerHTML = ''; empty.style.display = 'block'; return; }
  empty.style.display = 'none';
  tbody.innerHTML = list.map(b => `
    <tr>
      <td><span class="mono">${b.id}</span></td>
      <td><div style="font-size:13px;font-weight:500;">${b.name}</div><div style="font-size:11px;color:var(--text3);">${b.email}</div></td>
      <td><span class="mono">${b.flightNumber}</span></td>
      <td><div class="route-display"><span class="route-code">${b.origin}</span><span class="route-arrow">→</span><span class="route-code">${b.dest}</span></div></td>
      <td>${classBadge(b.cls)}</td>
      <td style="color:var(--gold);font-family:'JetBrains Mono',monospace;font-size:12px;">₹${b.price.toLocaleString()}</td>
      <td>${bookingStatusBadge(b.status)}</td>
      <td><div style="display:flex;gap:6px;">
        ${b.status !== 'Cancelled' ? `<button class="btn btn-danger btn-sm" onclick="cancelBooking('${b.id}')">Cancel</button>` : ''}
        <button class="btn btn-danger btn-sm" onclick="deleteBooking('${b.id}')">🗑️</button>
      </div></td>
    </tr>
  `).join('');
}

let activeCancelId = null;
function cancelBooking(id) {
  const b = bookings.find(x => x.id === id); if (!b) return;
  document.getElementById('c-id').textContent = b.id;
  document.getElementById('c-name').textContent = b.name;
  document.getElementById('c-refund').textContent = '₹' + Math.round(b.price * 0.8).toLocaleString() + ' (80% after fee)';
  activeCancelId = id;
  openModal('cancel-modal');
}
function confirmCancellation() {
  if(!activeCancelId) return;
  const b = bookings.find(x => x.id === activeCancelId); if (!b) return;
  const reason = document.getElementById('c-reason').value;
  b.status = 'Cancelled';
  b.cancelReason = reason;
  save(); renderBookings(); 
  closeModal('cancel-modal');
  toast('Booking cancelled & refund initiated!', 'success');
  document.getElementById('c-reason').value = '';
  activeCancelId = null;
}

function deleteBooking(id) {
  if (!confirm('Delete this booking record?')) return;
  bookings = bookings.filter(b => b.id !== id); save(); renderBookings(); toast('Booking deleted', 'info');
}

// ---- PASSENGERS ----
function renderPassengers() {
  const q = (document.getElementById('passenger-search')?.value || '').toLowerCase();
  const passengerMap = {};
  bookings.forEach(b => {
    const key = b.email;
    if (!passengerMap[key]) passengerMap[key] = { name: b.name, email: b.email, phone: b.phone, passport: b.passport, bookings: [], spent: 0 };
    passengerMap[key].bookings.push(b);
    if (b.status === 'Confirmed') passengerMap[key].spent += b.price;
  });
  let list = Object.values(passengerMap).filter(p =>
    !q || p.name.toLowerCase().includes(q) || p.email.toLowerCase().includes(q) || (p.phone||'').includes(q)
  );
  const tbody = document.getElementById('passengers-table');
  const empty = document.getElementById('passengers-empty');
  document.getElementById('passenger-count').textContent = list.length + ' passenger' + (list.length !== 1 ? 's' : '');
  if (list.length === 0) { tbody.innerHTML = ''; empty.style.display = 'block'; return; }
  empty.style.display = 'none';
  tbody.innerHTML = list.map((p,i) => {
    let detailsHTML = p.bookings.map(bk => `
        <div style="display:flex; justify-content:space-between; border-bottom:1px solid var(--border); padding:6px 0; font-size:12px; color:var(--text2);">
            <span><strong style="color:var(--text);">${bk.flightNumber}</strong> (${bk.origin} → ${bk.dest}) [${bk.cls}]</span>
            <span>Date: ${bk.date} | ${bookingStatusBadge(bk.status)} | Paid: ₹${bk.price.toLocaleString()} (${bk.paymentMethod||'—'})</span>
        </div>`).join('');
    return `
    <tr>
      <td style="color:var(--text3)">${i+1}</td>
      <td><div style="font-weight:500">${p.name}</div><div style="font-size:10px; color:var(--text3); cursor:pointer;" onclick="const d = document.getElementById('det-${i}'); d.style.display = d.style.display==='none'?'block':'none'">View All Flights ▼</div></td>
      <td style="color:var(--accent);font-size:12px;">${p.email}</td>
      <td>${p.phone||'—'}</td>
      <td><span class="mono">${p.passport||'—'}</span></td>
      <td>${p.bookings.length}</td>
      <td style="color:var(--gold);font-family:'JetBrains Mono',monospace;font-size:12px;">₹${p.spent.toLocaleString()}</td>
    </tr>
    <tr>
        <td colspan="7" style="padding:0; border:none;">
            <div id="det-${i}" style="display:none; background:rgba(0,0,0,0.15); padding:10px 20px; border-radius:4px; margin-bottom:10px; border-left:2px solid var(--accent);">
                <div style="font-size:11px; font-weight:600; margin-bottom:6px; color:var(--text3);">VERIFICATION & HISTORY</div>
                <div style="font-size:12px; margin-bottom:10px;">ID Verification: <span style="color:${p.bookings[0]?.docVerified === 'Yes' ? 'var(--success)' : 'var(--danger)'}">${p.bookings[0]?.docVerified === 'Yes' ? 'Verified ✅' : 'Pending Document ❌'}</span></div>
                ${detailsHTML}
            </div>
        </td>
    </tr>`
  }).join('');
}

// ---- ROUTES ----
function addRoute() {
  const origin = document.getElementById('r-origin').value.trim();
  const originCode = document.getElementById('r-origin-code').value.trim().toUpperCase();
  const dest = document.getElementById('r-dest').value.trim();
  const destCode = document.getElementById('r-dest-code').value.trim().toUpperCase();
  const distance = document.getElementById('r-distance').value;
  const avgDuration = document.getElementById('r-avg-duration').value.trim();
  if (!origin || !dest) { toast('Origin and destination required', 'error'); return; }
  routes.unshift({ id: uid(), origin, originCode, dest, destCode, distance: parseInt(distance)||0, avgDuration });
  save(); renderRoutes();
  toast(`Route ${origin} → ${dest} added!`, 'success');
  ['r-origin','r-origin-code','r-dest','r-dest-code','r-distance','r-avg-duration'].forEach(id => document.getElementById(id).value = '');
}

function renderRoutes() {
  const tbody = document.getElementById('routes-table');
  const empty = document.getElementById('routes-empty');
  document.getElementById('route-count').textContent = routes.length + ' route' + (routes.length !== 1 ? 's' : '');
  if (routes.length === 0) { tbody.innerHTML = ''; empty.style.display = 'block'; return; }
  empty.style.display = 'none';
  tbody.innerHTML = routes.map((r,i) => {
    const flightCount = flights.filter(f => (f.origin === r.origin && f.dest === r.dest) || (f.origin === r.dest && f.dest === r.origin)).length;
    return `<tr>
      <td style="color:var(--text3)">${i+1}</td>
      <td><div class="route-display">
        <div><span class="mono">${r.originCode||r.origin}</span><div style="font-size:10px;color:var(--text3);">${r.origin}</div></div>
        <span class="route-arrow" style="font-size:16px;">→</span>
        <div><span class="mono">${r.destCode||r.dest}</span><div style="font-size:10px;color:var(--text3);">${r.dest}</div></div>
      </div></td>
      <td>${r.distance ? r.distance.toLocaleString() + ' km' : '—'}</td>
      <td>${r.avgDuration||'—'}</td>
      <td>${flightCount}</td>
      <td><button class="btn btn-danger btn-sm" onclick="deleteRoute('${r.id}')">🗑️</button></td>
    </tr>`;
  }).join('');
}

function deleteRoute(id) {
  if (!confirm('Delete this route?')) return;
  routes = routes.filter(r => r.id !== id); save(); renderRoutes(); toast('Route deleted', 'info');
}

// ---- DASHBOARD ----
function updateDashboard() {
  const activeFlights = flights.filter(f => f.status === 'Active' || f.status === 'Boarding').length;
  const uniquePassengers = new Set(bookings.map(b => b.email)).size;
  const revenue = bookings.filter(b => b.status === 'Confirmed').reduce((s,b) => s+b.price, 0);
  const uniqueRoutes = new Set(flights.map(f => f.origin + '-' + f.dest)).size;
  const uniqueCities = new Set([...flights.map(f => f.origin), ...flights.map(f => f.dest)]).size;

  document.getElementById('stat-flights').textContent = flights.length;
  document.getElementById('stat-active-flights').textContent = activeFlights + ' active';
  document.getElementById('stat-passengers').textContent = uniquePassengers;
  document.getElementById('stat-bookings-count').textContent = bookings.length + ' bookings';
  document.getElementById('stat-revenue').textContent = '₹' + (revenue >= 100000 ? (revenue/100000).toFixed(1)+'L' : revenue.toLocaleString());
  document.getElementById('stat-routes').textContent = uniqueRoutes;
  document.getElementById('stat-cities').textContent = uniqueCities + ' cities';

  // Summary
  document.getElementById('sum-flights').textContent = flights.length;
  document.getElementById('sum-confirmed').textContent = bookings.filter(b=>b.status==='Confirmed').length;
  document.getElementById('sum-pending').textContent = bookings.filter(b=>b.status==='Pending').length;
  document.getElementById('sum-cancelled').textContent = bookings.filter(b=>b.status==='Cancelled').length;
  document.getElementById('sum-economy').textContent = bookings.filter(b=>b.cls==='Economy').length;
  document.getElementById('sum-business').textContent = bookings.filter(b=>b.cls==='Business').length;
  document.getElementById('sum-first').textContent = bookings.filter(b=>b.cls==='First').length;

  // Recent Flights
  const rf = document.getElementById('dash-recent-flights');
  if (flights.length === 0) { rf.innerHTML = '<div class="empty-state"><div class="empty-icon">🛫</div><h3>No flights yet</h3><p>Add flights to see them here</p></div>'; }
  else { rf.innerHTML = flights.slice(0,5).map(f => `<div class="summary-item" style="cursor:pointer;transition:background 0.2s;padding:8px;border-radius:6px;" onmouseover="this.style.background='rgba(255,255,255,0.05)'" onmouseout="this.style.background='transparent'" onclick="bookFromDashboard('${f.id}')"><div><div style="font-size:13px;font-weight:500">${f.number} — ${f.origin} → ${f.dest}</div><div style="font-size:11px;color:var(--text3);margin-top:2px;">📅 ${f.date} ⏰ ${f.time} <span style="margin-left:8px;color:var(--accent);">👆 Click to Book</span></div></div>${statusBadge(f.status)}</div>`).join(''); }

  // Recent Bookings
  const rb = document.getElementById('dash-recent-bookings');
  if (bookings.length === 0) { rb.innerHTML = '<div class="empty-state"><div class="empty-icon">🎟️</div><h3>No bookings yet</h3></div>'; }
  else { rb.innerHTML = bookings.slice(0,5).map(b => `<div class="summary-item"><div><div style="font-size:13px;font-weight:500">${b.name}</div><div style="font-size:11px;color:var(--text3)">${b.flightNumber} · ${classBadge(b.cls)}</div></div><div style="text-align:right"><div style="font-size:12px;color:var(--gold);font-family:monospace">₹${b.price.toLocaleString()}</div>${bookingStatusBadge(b.status)}</div></div>`).join(''); }
}

// ---- REPORTS ----
function renderReports() {
  const total = bookings.length;
  const confirmed = bookings.filter(b=>b.status==='Confirmed').length;
  const cancelled = bookings.filter(b=>b.status==='Cancelled').length;
  const revenue = bookings.filter(b=>b.status==='Confirmed').reduce((s,b)=>s+b.price,0);
  const avgTicket = confirmed > 0 ? Math.round(revenue / confirmed) : 0;
  const totalSeats = flights.reduce((s,f)=>s+f.seats,0);
  const occupancy = totalSeats > 0 ? Math.round((bookings.length / totalSeats) * 100) : 0;

  document.getElementById('rep-occupancy').textContent = Math.min(occupancy,100) + '%';
  document.getElementById('rep-avg-ticket').textContent = '₹' + avgTicket.toLocaleString();
  document.getElementById('rep-confirm-rate').textContent = total > 0 ? Math.round(confirmed/total*100) + '%' : '0%';
  document.getElementById('rep-cancel-rate').textContent = total > 0 ? Math.round(cancelled/total*100) + '%' : '0%';

  // Class breakdown
  const eco = bookings.filter(b=>b.cls==='Economy').length;
  const biz = bookings.filter(b=>b.cls==='Business').length;
  const fst = bookings.filter(b=>b.cls==='First').length;
  const classes = [['Economy', eco, '#6b7a96'], ['Business', biz, '#f0a500'], ['First Class', fst, '#c896ff']];
  document.getElementById('class-breakdown').innerHTML = classes.map(([l,v,c]) => `
    <div style="margin-bottom:14px;">
      <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:5px;color:var(--text2);"><span>${l}</span><span>${v} bookings</span></div>
      <div style="background:rgba(255,255,255,0.05);border-radius:4px;height:8px;overflow:hidden;">
        <div style="height:100%;width:${total>0?Math.round(v/total*100):0}%;background:${c};border-radius:4px;transition:width 0.5s;"></div>
      </div>
    </div>
  `).join('');

  // Status breakdown
  const statusData = [['Active', flights.filter(f=>f.status==='Active').length, '#22c55e'], ['Boarding', flights.filter(f=>f.status==='Boarding').length, '#00c6ff'], ['Delayed', flights.filter(f=>f.status==='Delayed').length, '#f59e0b'], ['Cancelled', flights.filter(f=>f.status==='Cancelled').length, '#ef4444']];
  const totalF = flights.length;
  document.getElementById('status-breakdown').innerHTML = statusData.map(([l,v,c]) => `
    <div style="margin-bottom:14px;">
      <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:5px;color:var(--text2);"><span>${l}</span><span>${v} flights</span></div>
      <div style="background:rgba(255,255,255,0.05);border-radius:4px;height:8px;overflow:hidden;">
        <div style="height:100%;width:${totalF>0?Math.round(v/totalF*100):0}%;background:${c};border-radius:4px;transition:width 0.5s;"></div>
      </div>
    </div>
  `).join('');

  // Top routes
  const routeMap = {};
  bookings.forEach(b => { const key = b.origin+'→'+b.dest; routeMap[key] = (routeMap[key]||0)+1; });
  const sortedRoutes = Object.entries(routeMap).sort((a,b)=>b[1]-a[1]).slice(0,5);
  const maxR = sortedRoutes[0]?.[1] || 1;
  document.getElementById('top-routes').innerHTML = sortedRoutes.length === 0
    ? '<div class="empty-state"><div class="empty-icon">📊</div><h3>No data yet</h3><p>Make bookings to see route analytics</p></div>'
    : sortedRoutes.map(([route, count]) => `
    <div style="margin-bottom:14px;">
      <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:5px;color:var(--text2);"><span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:var(--accent)">${route}</span><span>${count} booking${count!==1?'s':''}</span></div>
      <div style="background:rgba(255,255,255,0.05);border-radius:4px;height:8px;overflow:hidden;">
        <div style="height:100%;width:${Math.round(count/maxR*100)}%;background:linear-gradient(90deg,#00c6ff,#f0a500);border-radius:4px;transition:width 0.5s;"></div>
      </div>
    </div>
  `).join('');
}

function populateCityDropdowns() {
  const cities = ["", "Chennai", "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Kolkata", "Ahmedabad", "Pune", "Goa", "Kochi", "Trivandrum", "Guwahati", "Dubai", "Singapore", "London", "New York", "Paris", "Tokyo", "Sydney"];
  const opts = cities.map(c => `<option value="${c}">${c || '-- Select City --'}</option>`).join('');
  ['f-origin', 'f-dest', 'r-origin', 'r-dest', 'ef-origin', 'ef-dest'].forEach(id => {
    let el = document.getElementById(id);
    if(el) {
      let sel = document.createElement('select');
      sel.className = el.className;
      sel.id = el.id;
      sel.innerHTML = opts;
      el.parentNode.replaceChild(sel, el);
    }
  });
}
populateCityDropdowns();

function saveProfile() {
    const name = document.getElementById('prof-name').value;
    const email = document.getElementById('prof-email').value;
    document.getElementById('prof-name-display').textContent = name || 'SkyWave Administrator';
    localStorage.setItem('sw_admin_name', name);
    localStorage.setItem('sw_admin_email', email);
    closeModal('profile-modal');
    toast('Profile updated successfully!', 'success');
}

// ---- INIT ----
const savedAdminName = localStorage.getItem('sw_admin_name');
const savedAdminEmail = localStorage.getItem('sw_admin_email');
if (savedAdminName) {
    document.getElementById('prof-name').value = savedAdminName;
    document.getElementById('prof-name-display').textContent = savedAdminName;
}
if (savedAdminEmail) {
    document.getElementById('prof-email').value = savedAdminEmail;
}

updateDashboard();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(debug=True, port=5000)
