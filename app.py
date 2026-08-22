import os
import sqlite3
import urllib.request
import urllib.error
from datetime import datetime
from flask import Flask, request, render_template_string, redirect, url_for, session, Response

# Initialize Flask App
app = Flask(__name__)
app.secret_key = "enterprise_high_tech_secure_key"

# Database Configuration
DB_NAME = "site_operations.db"

def init_db():
    """Initializes the SQLite database with necessary tables for Sites, Photos, and Materials."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Step 2: Site Entry Details Table
    c.execute('''CREATE TABLE IF NOT EXISTS sites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    site_id_str TEXT NOT NULL,
                    location TEXT NOT NULL,
                    status TEXT NOT NULL,
                    budget REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
                
    # Step 3: Photo Documentation Table
    c.execute('''CREATE TABLE IF NOT EXISTS photos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    site_id INTEGER NOT NULL,
                    filename TEXT NOT NULL,
                    data BLOB NOT NULL,
                    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(site_id) REFERENCES sites(id)
                )''')
                
    # Step 4: Material & Fund Tracking Table
    c.execute('''CREATE TABLE IF NOT EXISTS materials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    site_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    unit_cost REAL NOT NULL,
                    total_cost REAL NOT NULL,
                    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(site_id) REFERENCES sites(id)
                )''')
                
    conn.commit()
    conn.close()

def send_email_notification(email):
    """
    Step 1 Requirement: Simulates sending an email notification via a service like Resend.
    Note: Constructed manually to strictly avoid importing or using the 'json' module.
    """
    print("--- EMAIL NOTIFICATION TRIGGERED ---")
    print("To: " + email)
    print("Subject: Secure Login Detected - Site Ops")
    print("------------------------------------")
    try:
        # Mocking the HTTP request structure to Resend without utilizing JS/JSON libraries
        req = urllib.request.Request("https://api.resend.com/emails", method="POST")
        req.add_header("Authorization", "Bearer YOUR_RESEND_API_KEY")
        req.add_header("Content-Type", "application/json")
        
        # Manual string formatting for payload
        payload = '{"from": "onboarding@resend.dev", "to": "' + email + '", "subject": "Site Ops Login", "html": "<p>New login detected.</p>"}'
        # In a production environment with a valid key, you would uncomment the line below:
        # urllib.request.urlopen(req, data=payload.encode('utf-8'))
        
    except Exception as e:
        # Fails gracefully without API key, continuing the application flow
        print("Email API skipped (No valid key provided). Proceeding.")

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

BASE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Enterprise Site Management</title>
    <!-- Using pure CSS version of Tailwind to strictly avoid JS -->
    <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
    <style>
        /* High-Tech Enterprise Theme Enforcement */
        body { background-color: #0f172a; color: #f8fafc; } /* Slate 900 */
        .bg-panel { background-color: #1e293b; border-color: #334155; } /* Slate 800 */
        .text-emerald { color: #10b981; }
        .bg-emerald { background-color: #10b981; }
        .text-deep-blue { color: #3b82f6; }
        .btn-primary { background-color: #2563eb; transition: background-color 0.2s; }
        .btn-primary:hover { background-color: #1d4ed8; }
        .btn-emerald { background-color: #059669; transition: background-color 0.2s; }
        .btn-emerald:hover { background-color: #047857; }
        .input-field { background-color: #0f172a; border: 1px solid #334155; color: #f8fafc; padding: 0.5rem 1rem; border-radius: 0.375rem; width: 100%; outline: none; }
        .input-field:focus { border-color: #3b82f6; }
    </style>
</head>
<body class="flex h-screen overflow-hidden antialiased font-sans">
    
    {% if session.get('user') %}
    <!-- Sidebar Navigation -->
    <aside class="w-64 bg-panel border-r flex flex-col h-full flex-shrink-0">
        <div class="p-6 border-b border-gray-700 flex items-center space-x-3">
            <!-- Hexagon/Globe Tech Icon -->
            <svg class="w-8 h-8 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"></path></svg>
            <h1 class="text-xl font-bold tracking-wider uppercase text-white">Ops<span class="text-emerald">Core</span></h1>
        </div>
        
        <nav class="flex-1 overflow-y-auto py-4">
            <ul class="space-y-2 px-3">
                <li>
                    <a href="{{ url_for('dashboard') }}" class="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 text-gray-300 hover:text-white transition-colors">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"></path></svg>
                        <span>All Sites</span>
                    </a>
                </li>
                
                {% if active_site_id %}
                <li class="pt-4 pb-2">
                    <span class="px-4 text-xs font-semibold text-gray-500 uppercase tracking-wider">Site Operations</span>
                </li>
                <li>
                    <a href="{{ url_for('site_photos', site_id=active_site_id) }}" class="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 text-gray-300 hover:text-white transition-colors">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>
                        <span>Photo Gallery</span>
                    </a>
                </li>
                <li>
                    <a href="{{ url_for('site_materials', site_id=active_site_id) }}" class="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 text-gray-300 hover:text-white transition-colors">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                        <span>Funds & Materials</span>
                    </a>
                </li>
                {% endif %}
            </ul>
        </nav>
        
        <div class="p-4 border-t border-gray-700">
            <div class="flex items-center justify-between">
                <span class="text-sm text-gray-400 truncate pr-2">{{ session.get('user') }}</span>
                <a href="{{ url_for('logout') }}" class="text-gray-400 hover:text-white" title="Logout">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path></svg>
                </a>
            </div>
        </div>
    </aside>
    {% endif %}

    <!-- Main Content Area -->
    <main class="flex-1 overflow-y-auto relative">
        <div class="max-w-7xl mx-auto p-8">
            {% block content %}{% endblock %}
        </div>
    </main>

</body>
</html>
"""

LOGIN_TEMPLATE = """
{% extends "base" %}
{% block content %}
<div class="flex items-center justify-center min-h-full h-[80vh]">
    <div class="bg-panel p-10 rounded-xl shadow-2xl border w-full max-w-md">
        <div class="text-center mb-8">
            <svg class="w-12 h-12 text-blue-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"></path></svg>
            <h2 class="text-3xl font-bold text-white mb-2">Secure Portal</h2>
            <p class="text-gray-400 text-sm">Enterprise Site Management Operations</p>
        </div>
        
        <form action="{{ url_for('login') }}" method="POST" class="space-y-6">
            <div>
                <label class="block text-sm font-medium text-gray-400 mb-1">Corporate Email</label>
                <div class="relative">
                    <input type="email" name="email" required class="input-field pl-10" placeholder="admin@enterprise.com">
                    <svg class="w-5 h-5 text-gray-500 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg>
                </div>
            </div>
            
            <div>
                <label class="block text-sm font-medium text-gray-400 mb-1">Access Token / Password</label>
                <div class="relative">
                    <input type="password" name="password" required class="input-field pl-10" placeholder="••••••••">
                    <svg class="w-5 h-5 text-gray-500 absolute left-3 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"></path></svg>
                </div>
            </div>
            
            <button type="submit" class="w-full btn-primary text-white font-bold py-3 px-4 rounded-lg flex justify-center items-center space-x-2">
                <span>Authenticate</span>
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path></svg>
            </button>
        </form>
    </div>
</div>
{% endblock %}
"""

DASHBOARD_TEMPLATE = """
{% extends "base" %}
{% block content %}
<div class="flex justify-between items-end mb-8">
    <div>
        <h1 class="text-3xl font-bold text-white tracking-tight">Active Sites Database</h1>
        <p class="text-gray-400 mt-1">Manage operations, budgets, and documentation.</p>
    </div>
</div>

<div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
    
    <!-- Site Creation Form (Step 2) -->
    <div class="lg:col-span-1">
        <div class="bg-panel p-6 rounded-xl border shadow-lg">
            <h2 class="text-xl font-bold text-white mb-6 flex items-center">
                <svg class="w-5 h-5 mr-2 text-emerald" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path></svg>
                Deploy New Site
            </h2>
            <form action="{{ url_for('create_site') }}" method="POST" class="space-y-4">
                <div>
                    <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Site Name</label>
                    <input type="text" name="name" required class="input-field" placeholder="e.g. Sector 7 Alpha">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Site ID</label>
                    <input type="text" name="site_id_str" required class="input-field" placeholder="e.g. S7-A-001">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Location</label>
                    <input type="text" name="location" required class="input-field" placeholder="Coordinates / City">
                </div>
                <div>
                    <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Work Status</label>
                    <select name="status" class="input-field">
                        <option value="Planned">Planned</option>
                        <option value="In Progress">In Progress</option>
                        <option value="On Hold">On Hold</option>
                        <option value="Completed">Completed</option>
                    </select>
                </div>
                <div>
                    <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Allocated Budget ($)</label>
                    <input type="number" step="0.01" name="budget" required class="input-field" placeholder="0.00">
                </div>
                <button type="submit" class="w-full btn-emerald text-white font-bold py-2 px-4 rounded-lg mt-4">
                    Register Site
                </button>
            </form>
        </div>
    </div>

    <!-- Sites List -->
    <div class="lg:col-span-2 space-y-4">
        {% for site in sites %}
        <div class="bg-panel p-5 rounded-xl border flex flex-col sm:flex-row sm:items-center justify-between hover:border-gray-500 transition-colors">
            <div class="mb-4 sm:mb-0">
                <div class="flex items-center space-x-3 mb-1">
                    <h3 class="text-xl font-bold text-white">{{ site['name'] }}</h3>
                    <span class="bg-gray-800 text-xs text-gray-300 px-2 py-1 rounded border border-gray-700 font-mono">{{ site['site_id_str'] }}</span>
                </div>
                <div class="flex items-center space-x-4 text-sm text-gray-400">
                    <span class="flex items-center"><svg class="w-4 h-4 mr-1 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"></path></svg> {{ site['location'] }}</span>
                    <span class="flex items-center">
                        <div class="w-2 h-2 rounded-full mr-2 {% if site['status'] == 'Completed' %}bg-emerald-500{% elif site['status'] == 'In Progress' %}bg-blue-500{% elif site['status'] == 'On Hold' %}bg-yellow-500{% else %}bg-gray-500{% endif %}"></div>
                        {{ site['status'] }}
                    </span>
                    <span class="font-mono text-emerald border-l border-gray-600 pl-4">Budget: ${{ "{:,.2f}".format(site['budget']) }}</span>
                </div>
            </div>
            
            <div class="flex space-x-2">
                <a href="{{ url_for('site_photos', site_id=site['id']) }}" class="bg-gray-800 hover:bg-gray-700 text-white px-3 py-2 rounded-lg border border-gray-600 text-sm flex items-center transition-colors">
                    <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>
                    Photos
                </a>
                <a href="{{ url_for('site_materials', site_id=site['id']) }}" class="btn-primary text-white px-3 py-2 rounded-lg text-sm flex items-center">
                    <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                    Funds
                </a>
            </div>
        </div>
        {% else %}
        <div class="bg-panel p-8 rounded-xl border text-center border-dashed border-gray-600">
            <svg class="w-12 h-12 text-gray-500 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path></svg>
            <p class="text-gray-400">No sites deployed yet. Use the form to register a new operational site.</p>
        </div>
        {% endfor %}
    </div>
</div>
{% endblock %}
"""

PHOTOS_TEMPLATE = """
{% extends "base" %}
{% block content %}
<div class="mb-8">
    <a href="{{ url_for('dashboard') }}" class="text-blue-500 hover:text-blue-400 text-sm flex items-center mb-4">
        <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path></svg>
        Back to Dashboard
    </a>
    <h1 class="text-3xl font-bold text-white tracking-tight">Photo Documentation</h1>
    <p class="text-gray-400 mt-1">Site: <span class="text-white font-semibold">{{ site['name'] }}</span> ({{ site['site_id_str'] }})</p>
</div>

<div class="bg-panel p-6 rounded-xl border shadow-lg mb-8">
    <h2 class="text-lg font-bold text-white mb-4 flex items-center">
        <svg class="w-5 h-5 mr-2 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"></path></svg>
        Upload Progress Photo
    </h2>
    
    <!-- File Upload Form - Strictly uses standard POST to avoid JS -->
    <form action="{{ url_for('site_photos', site_id=site['id']) }}" method="POST" enctype="multipart/form-data" class="flex flex-col sm:flex-row items-center gap-4">
        <input type="file" name="photo" accept="image/*" required class="flex-1 input-field file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-900 file:text-blue-300 hover:file:bg-blue-800 transition-colors">
        <button type="submit" class="btn-primary text-white font-bold py-2.5 px-6 rounded-lg w-full sm:w-auto flex-shrink-0">
            Save to Gallery
        </button>
    </form>
</div>

<div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
    {% for photo in photos %}
    <div class="bg-panel rounded-xl border overflow-hidden group">
        <!-- Direct image fetch routing via Flask -->
        <div class="h-48 overflow-hidden bg-gray-900 flex items-center justify-center">
            <img src="{{ url_for('serve_photo', photo_id=photo['id']) }}" alt="{{ photo['filename'] }}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300">
        </div>
        <div class="p-3 bg-gray-800 border-t border-gray-700">
            <p class="text-xs text-gray-400 truncate" title="{{ photo['filename'] }}">{{ photo['filename'] }}</p>
            <p class="text-[10px] text-gray-500 mt-1">{{ photo['uploaded_at'] }}</p>
        </div>
    </div>
    {% else %}
    <div class="col-span-full py-12 text-center border-2 border-dashed border-gray-700 rounded-xl">
        <svg class="w-12 h-12 text-gray-600 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>
        <p class="text-gray-400">No photos documented for this site.</p>
    </div>
    {% endfor %}
</div>
{% endblock %}
"""

MATERIALS_TEMPLATE = """
{% extends "base" %}
{% block content %}
<div class="mb-8">
    <a href="{{ url_for('dashboard') }}" class="text-blue-500 hover:text-blue-400 text-sm flex items-center mb-4">
        <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path></svg>
        Back to Dashboard
    </a>
    <h1 class="text-3xl font-bold text-white tracking-tight">Resource & Budget Tracking</h1>
    <p class="text-gray-400 mt-1">Site: <span class="text-white font-semibold">{{ site['name'] }}</span> ({{ site['site_id_str'] }})</p>
</div>

<!-- Funds Tracker Dashboard Card (Step 4) -->
<div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
    <div class="bg-panel p-6 rounded-xl border flex items-center justify-between shadow-lg">
        <div>
            <p class="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-1">Total Allocated</p>
            <p class="text-3xl font-bold text-white">${{ "{:,.2f}".format(budget) }}</p>
        </div>
        <div class="p-3 bg-blue-900 rounded-lg bg-opacity-50 text-blue-400">
            <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
        </div>
    </div>
    
    <div class="bg-panel p-6 rounded-xl border flex items-center justify-between shadow-lg">
        <div>
            <p class="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-1">Total Spent</p>
            <p class="text-3xl font-bold text-red-400">${{ "{:,.2f}".format(spent) }}</p>
        </div>
        <div class="p-3 bg-red-900 rounded-lg bg-opacity-50 text-red-400">
            <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 17h8m0 0V9m0 8l-8-8-4 4-6-6"></path></svg>
        </div>
    </div>
    
    <div class="bg-panel p-6 rounded-xl border flex items-center justify-between shadow-lg {% if remaining < 0 %}border-red-500{% else %}border-emerald-500{% endif %}">
        <div>
            <p class="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-1">Remaining Balance</p>
            <p class="text-3xl font-bold {% if remaining < 0 %}text-red-500{% else %}text-emerald{% endif %}">
                ${{ "{:,.2f}".format(remaining) }}
            </p>
        </div>
        <div class="p-3 {% if remaining < 0 %}bg-red-900 text-red-500{% else %}bg-emerald-900 text-emerald{% endif %} rounded-lg bg-opacity-50">
            <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l-3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3"></path></svg>
        </div>
    </div>
</div>

<div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
    
    <!-- Material Entry Form -->
    <div class="lg:col-span-1">
        <div class="bg-panel p-6 rounded-xl border shadow-lg sticky top-8">
            <h2 class="text-xl font-bold text-white mb-6 flex items-center">
                <svg class="w-5 h-5 mr-2 text-emerald" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path></svg>
                Log New Material
            </h2>
            <form action="{{ url_for('site_materials', site_id=site['id']) }}" method="POST" class="space-y-4">
                <div>
                    <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Material Name</label>
                    <input type="text" name="name" required class="input-field" placeholder="e.g. Copper Cables (50m)">
                </div>
                <div class="grid grid-cols-2 gap-4">
                    <div>
                        <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Quantity</label>
                        <input type="number" step="0.01" name="quantity" required class="input-field" placeholder="0">
                    </div>
                    <div>
                        <label class="block text-xs font-semibold text-gray-400 mb-1 uppercase tracking-wider">Unit Cost ($)</label>
                        <input type="number" step="0.01" name="unit_cost" required class="input-field" placeholder="0.00">
                    </div>
                </div>
                <div class="pt-4">
                    <button type="submit" class="w-full btn-emerald text-white font-bold py-3 px-4 rounded-lg flex justify-center items-center">
                        <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                        Commit to Ledger
                    </button>
                </div>
            </form>
        </div>
    </div>

    <!-- Materials Ledger Table -->
    <div class="lg:col-span-2">
        <div class="bg-panel rounded-xl border overflow-hidden shadow-lg">
            <div class="overflow-x-auto">
                <table class="w-full text-left border-collapse">
                    <thead>
                        <tr class="bg-gray-800 border-b border-gray-700 text-xs uppercase tracking-wider text-gray-400">
                            <th class="p-4 font-semibold">Material / Component</th>
                            <th class="p-4 font-semibold text-right">Qty</th>
                            <th class="p-4 font-semibold text-right">Unit Cost</th>
                            <th class="p-4 font-semibold text-right text-white">Total Cost</th>
                            <th class="p-4 font-semibold text-right">Date</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-700">
                        {% for mat in materials %}
                        <tr class="hover:bg-gray-800 transition-colors">
                            <td class="p-4 text-white font-medium">{{ mat['name'] }}</td>
                            <td class="p-4 text-gray-400 text-right font-mono">{{ mat['quantity'] }}</td>
                            <td class="p-4 text-gray-400 text-right font-mono">${{ "{:,.2f}".format(mat['unit_cost']) }}</td>
                            <td class="p-4 text-emerald font-bold text-right font-mono">${{ "{:,.2f}".format(mat['total_cost']) }}</td>
                            <td class="p-4 text-gray-500 text-xs text-right">{{ mat['logged_at'][:10] }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="5" class="p-8 text-center text-gray-500 italic">No materials logged for this site yet.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
"""

def render_page(template_string, **context):
    """Wraps Jinja rendering into a consistent layout"""
    # Create dictionary combining locals and template for full rendering
    full_template = "{% extends 'base' %}" + template_string.replace('{% extends "base" %}', '')
    
    # Register the BASE_TEMPLATE inside the environment dynamically for pure string execution
    app.jinja_env.globals.update(BASE_TEMPLATE=BASE_TEMPLATE)
    
    # We do a tiny hack to simulate extends since we don't have a file system for templates.
    # We will inject the blocks manually.
    base_head, base_body = BASE_TEMPLATE.split('{% block content %}{% endblock %}')
    return render_template_string(base_head + template_string.replace('{% extends "base" %}', '').replace('{% block content %}', '').replace('{% endblock %}', '') + base_body, **context)

@app.before_request
def require_login():
    """Middleware to enforce security/authentication for protected routes."""
    allowed_routes = ['login', 'serve_photo']
    if request.endpoint not in allowed_routes and 'user' not in session:
        return render_page(LOGIN_TEMPLATE)

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Step 1 Requirement: Mock secure login acceptance (no external DB mapping needed for MVP)
        if email and password:
            session['user'] = email
            send_email_notification(email)
            return redirect(url_for('dashboard'))
            
    if 'user' in session:
        return redirect(url_for('dashboard'))
        
    return render_page(LOGIN_TEMPLATE)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Step 2 Requirement: Renders the central Site dashboard"""
    conn = get_db_connection()
    sites = conn.execute('SELECT * FROM sites ORDER BY id DESC').fetchall()
    conn.close()
    return render_page(DASHBOARD_TEMPLATE, sites=sites, active_site_id=None)

@app.route('/site/new', methods=['POST'])
def create_site():
    """Step 2 Requirement: Accepts Form Input for Site details and saves to SQLite"""
    name = request.form.get('name')
    site_id_str = request.form.get('site_id_str')
    location = request.form.get('location')
    status = request.form.get('status')
    budget = float(request.form.get('budget', 0.0))
    
    conn = get_db_connection()
    conn.execute('INSERT INTO sites (name, site_id_str, location, status, budget) VALUES (?, ?, ?, ?, ?)',
                 (name, site_id_str, location, status, budget))
    conn.commit()
    conn.close()
    
    return redirect(url_for('dashboard'))

@app.route('/site/<int:site_id>/photos', methods=['GET', 'POST'])
def site_photos(site_id):
    """Step 3 Requirement: Handles Image uploads and renders the Photo Gallery grid"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        if 'photo' in request.files:
            file = request.files['photo']
            if file.filename != '':
                blob_data = file.read()
                filename = file.filename
                conn.execute('INSERT INTO photos (site_id, filename, data) VALUES (?, ?, ?)',
                             (site_id, filename, blob_data))
                conn.commit()
        return redirect(url_for('site_photos', site_id=site_id))
        
    site = conn.execute('SELECT * FROM sites WHERE id = ?', (site_id,)).fetchone()
    photos = conn.execute('SELECT id, filename, uploaded_at FROM photos WHERE site_id = ? ORDER BY id DESC', (site_id,)).fetchall()
    conn.close()
    
    return render_page(PHOTOS_TEMPLATE, site=site, photos=photos, active_site_id=site_id)

@app.route('/photo/<int:photo_id>')
def serve_photo(photo_id):
    """Fetches BLOB from DB and serves it directly as an HTTP image response"""
    conn = get_db_connection()
    photo = conn.execute('SELECT data, filename FROM photos WHERE id = ?', (photo_id,)).fetchone()
    conn.close()
    if photo:
        return Response(photo['data'], mimetype='image/jpeg')
    return "Not Found", 404

@app.route('/site/<int:site_id>/materials', methods=['GET', 'POST'])
def site_materials(site_id):
    """Step 4 Requirement: Form to enter materials and dynamically track allocations"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form.get('name')
        quantity = float(request.form.get('quantity', 0.0))
        unit_cost = float(request.form.get('unit_cost', 0.0))
        total_cost = quantity * unit_cost
        
        conn.execute('INSERT INTO materials (site_id, name, quantity, unit_cost, total_cost) VALUES (?, ?, ?, ?, ?)',
                     (site_id, name, quantity, unit_cost, total_cost))
        conn.commit()
        return redirect(url_for('site_materials', site_id=site_id))
        
    site = conn.execute('SELECT * FROM sites WHERE id = ?', (site_id,)).fetchone()
    materials = conn.execute('SELECT * FROM materials WHERE site_id = ? ORDER BY id DESC', (site_id,)).fetchall()
    
    # Calculate Step 4 Funds Tracker logic
    spent_row = conn.execute('SELECT SUM(total_cost) as total FROM materials WHERE site_id = ?', (site_id,)).fetchone()
    total_spent = spent_row['total'] if spent_row['total'] else 0.0
    budget = site['budget']
    remaining = budget - total_spent
    
    conn.close()
    
    return render_page(MATERIALS_TEMPLATE, 
                       site=site, 
                       materials=materials, 
                       budget=budget, 
                       spent=total_spent, 
                       remaining=remaining,
                       active_site_id=site_id)

if __name__ == "__main__":
    # Ensure database logic is ready before running server
    init_db()
    # Host on all interfaces to make it accessible in containerized environments
    app.run(host='0.0.0.0', port=5000, debug=True)