from flask import Flask, request, render_template, jsonify, redirect, url_for, g
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
import json
import time
import threading
import logging
import os
from datetime import datetime, timezone

# Create app FIRST
app = Flask(__name__)
# Use environment variable for secret key, fallback to default for development
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'your_super_secret_hackathon_key')

# Configure logging
logging.basicConfig(level=logging.INFO)
app.logger.setLevel(logging.INFO)

# Request timing/logging
@app.before_request
def log_request_start():
    # Ensure database is loaded on first request
    global _DB_LOADED
    if not _DB_LOADED:
        load_databases()
    
    app.logger.info(f"--> Incoming request: {request.method} {request.path}")
    g._req_start = time.time()

@app.after_request
def log_request_end(response):
    took = (time.time() - getattr(g, "_req_start", time.time())) * 1000.0
    app.logger.info(f"<-- Finished {request.method} {request.path} status={response.status_code} took={took:.1f}ms")
    return response

# Login manager setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_page'

# In-memory DBs and lock
DRIVER_DB = {}
LIVE_TRIPS = {}
DATA_LOCK = threading.Lock()
_DB_LOADED = False

def load_databases():
    global DRIVER_DB, LIVE_TRIPS, _DB_LOADED
    try:
        with open('drivers.json', 'r') as f:
            DRIVER_DB = json.load(f)
            app.logger.info(f"Loaded {len(DRIVER_DB)} drivers from drivers.json")
    except FileNotFoundError:
        DRIVER_DB = {}
        app.logger.warning("drivers.json not found - no drivers loaded")
    except json.JSONDecodeError as e:
        app.logger.error(f"Error parsing drivers.json: {e}")
        DRIVER_DB = {}

    try:
        with open('live_data.json', 'r') as f:
            LIVE_TRIPS = json.load(f)
    except FileNotFoundError:
        LIVE_TRIPS = {}
    
    _DB_LOADED = True

def persist_live_trips():
    """Persist live trips to file. Should be called WITHIN DATA_LOCK context."""
    try:
        with open('live_data.json', 'w') as f:
            json.dump(LIVE_TRIPS, f, indent=2)
    except Exception as e:
        app.logger.error(f"Error persisting live trips: {e}")
        # Don't raise - allow request to continue even if persistence fails

class User(UserMixin):
    def __init__(self, user_id, name):
        self.id = user_id
        self.name = name

@login_manager.user_loader
def load_user(user_id):
    if user_id not in DRIVER_DB:
        return None
    return User(user_id, DRIVER_DB[user_id]['name'])

@app.route('/')
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for('ticket_page'))
    return render_template('login.html')

@app.route('/ticket')
@login_required
def ticket_page():
    return render_template('ticket.html')

@app.route('/trip')
@login_required
def trip_page():
    return render_template('trip.html')

@app.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    # Ensure database is loaded
    if not _DB_LOADED:
        load_databases()
    
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'Invalid request data'})
    
    ambulance_no = data.get('ambulance_no')
    password = data.get('password')

    if not ambulance_no or not password:
        return jsonify({'success': False, 'message': 'Missing credentials'})

    if ambulance_no not in DRIVER_DB:
        app.logger.warning(f"Login attempt with unknown ambulance_no: {ambulance_no}")
        return jsonify({'success': False, 'message': 'Invalid credentials'})

    try:
        if not check_password_hash(DRIVER_DB[ambulance_no]['password_hash'], password):
            app.logger.warning(f"Failed password check for ambulance_no: {ambulance_no}")
            return jsonify({'success': False, 'message': 'Invalid credentials'})
    except Exception as e:
        app.logger.error(f"Error checking password: {e}")
        return jsonify({'success': False, 'message': 'Authentication error'})

    user = User(ambulance_no, DRIVER_DB[ambulance_no]['name'])
    login_user(user)
    app.logger.info(f"User {ambulance_no} ({DRIVER_DB[ambulance_no]['name']}) logged in successfully")
    return jsonify({'success': True})

@app.route('/api/logout', methods=['POST'])
@login_required
def api_logout():
    logout_user()
    return jsonify({'success': True})

@app.route('/api/trip/start', methods=['POST'])
@login_required
def api_trip_start():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        trip_id = f"TRIP-{int(time.time())}"
        
        with DATA_LOCK:
            LIVE_TRIPS[trip_id] = {
                'driver_id': current_user.id,
                'status': 'active',
                'start_time': datetime.now(timezone.utc).isoformat(),
                'last_update': datetime.now(timezone.utc).isoformat(),
                'route': data.get('route', []),
                'patient_condition': data.get('patient_condition', 'unknown')
            }
            # Persist after releasing lock to avoid blocking
            try:
                persist_live_trips()
            except Exception as persist_error:
                app.logger.error(f"Failed to persist trip data: {persist_error}")
                # Continue even if persistence fails
        
        app.logger.info(f"Trip {trip_id} started by {current_user.id}")
        return jsonify({'success': True, 'trip_id': trip_id})
    
    except Exception as e:
        app.logger.error(f"Error in api_trip_start: {e}", exc_info=True)
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/trip/update', methods=['POST'])
@login_required
def api_trip_update():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        trip_id = data.get('trip_id')
        
        if not trip_id or trip_id not in LIVE_TRIPS:
            return jsonify({'success': False, 'message': 'Invalid trip ID'}), 400
        
        with DATA_LOCK:
            LIVE_TRIPS[trip_id]['last_update'] = datetime.now(timezone.utc).isoformat()
            if data.get('location'):
                LIVE_TRIPS[trip_id]['current_location'] = data.get('location')
            if data.get('latitude') and data.get('longitude'):
                LIVE_TRIPS[trip_id]['current_location'] = {
                    'lat': data.get('latitude'),
                    'lon': data.get('longitude')
                }
            try:
                persist_live_trips()
            except Exception as persist_error:
                app.logger.error(f"Failed to persist trip update: {persist_error}")
        
        return jsonify({'success': True})
    
    except Exception as e:
        app.logger.error(f"Error in api_trip_update: {e}", exc_info=True)
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/trip/end', methods=['POST'])
@login_required
def api_trip_end():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        trip_id = data.get('trip_id')
        
        if not trip_id or trip_id not in LIVE_TRIPS:
            return jsonify({'success': False, 'message': 'Invalid trip ID'}), 400
        
        with DATA_LOCK:
            LIVE_TRIPS[trip_id]['status'] = 'completed'
            LIVE_TRIPS[trip_id]['end_time'] = datetime.now(timezone.utc).isoformat()
            try:
                persist_live_trips()
            except Exception as persist_error:
                app.logger.error(f"Failed to persist trip end: {persist_error}")
        
        app.logger.info(f"Trip {trip_id} ended by {current_user.id}")
        return jsonify({'success': True})
    
    except Exception as e:
        app.logger.error(f"Error in api_trip_end: {e}", exc_info=True)
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/live-feed', methods=['GET'])
def api_live_feed():
    return jsonify({'trips': LIVE_TRIPS})

_stale_thread_started = False
_stale_thread_lock = threading.Lock()

def start_stale_trip_checker(poll_interval_seconds: int = 60, stale_threshold_seconds: int = 600):
    global _stale_thread_started
    with _stale_thread_lock:
        if _stale_thread_started:
            return
        _stale_thread_started = True
        app.logger.info("Stale trip checker thread started.")

    def _run():
        while True:
            time.sleep(poll_interval_seconds)
            now = datetime.now(timezone.utc)
            
            with DATA_LOCK:
                for trip_id, trip in LIVE_TRIPS.items():
                    if trip['status'] != 'active':
                        continue
                    
                    last_update = datetime.fromisoformat(trip['last_update'])
                    if (now - last_update).total_seconds() > stale_threshold_seconds:
                        trip['status'] = 'stale'
                        persist_live_trips()

    t = threading.Thread(target=_run, daemon=True)
    t.start()

def initialize_app(start_background_tasks: bool = True):
    load_databases()
    if start_background_tasks:
        start_stale_trip_checker()

if __name__ == '__main__':
    initialize_app(start_background_tasks=True)
    app.run(host='0.0.0.0', port=8080, debug=True)