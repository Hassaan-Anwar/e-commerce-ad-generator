"""
Flask Web UI for Ad Creative Generator
Lightweight web interface to interact with the inference API
"""

from flask import Flask, render_template, request, jsonify, send_file
import requests
from datetime import datetime
import json
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# API configuration
API_URL = os.environ.get('API_URL', 'http://localhost:8080')

# In-memory session storage (use Redis/database in production)
session_history = []

def call_api(endpoint, method="GET", data=None):
    """Make API request"""
    try:
        url = f"{API_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, timeout=10)
        else:
            response = requests.post(url, json=data, timeout=30)
        
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.ConnectionError:
        return None, "Cannot connect to API. Make sure services are running."
    except requests.exceptions.Timeout:
        return None, "Request timed out"
    except Exception as e:
        return None, f"Error: {str(e)}"

def get_quality_label(quality):
    """Get quality label based on score"""
    if quality >= 0.9:
        return "Excellent ⭐⭐⭐"
    elif quality >= 0.8:
        return "Good ⭐⭐"
    elif quality >= 0.7:
        return "Fair ⭐"
    else:
        return "Needs Work"

def get_quality_color(quality):
    """Get quality color based on score"""
    if quality >= 0.9:
        return "success"
    elif quality >= 0.8:
        return "info"
    elif quality >= 0.7:
        return "warning"
    else:
        return "danger"

@app.route('/')
def index():
    """Main page"""
    health_data, error = call_api("/health")
    api_status = "connected" if not error else "offline"
    
    stats = {
        'total_generated': len(session_history),
        'avg_quality': sum(h['quality'] for h in session_history) / len(session_history) if session_history else 0
    }
    
    return render_template('index.html', 
                          api_status=api_status, 
                          stats=stats,
                          error=error)

@app.route('/api/health')
def health():
    """Health check"""
    health_data, error = call_api("/health")
    if error:
        return jsonify({"status": "error", "message": error}), 500
    return jsonify(health_data)

@app.route('/api/sample')
def get_sample():
    """Get random sample product"""
    sample_data, error = call_api("/products/sample")
    if error:
        return jsonify({"error": error}), 500
    return jsonify(sample_data)

@app.route('/api/categories')
def get_categories():
    """Get all categories"""
    categories_data, error = call_api("/products/categories")
    if error:
        return jsonify({"error": error}), 500
    return jsonify(categories_data)

@app.route('/api/generate', methods=['POST'])
def generate_creative():
    """Generate ad creative"""
    data = request.get_json()
    
    if not data.get('title') or not data.get('description'):
        return jsonify({"error": "Title and description are required"}), 400
    
    payload = {
        "title": data['title'],
        "description": data['description'],
        "brand": data.get('brand') or None,
        "category": data.get('category', 'Electronics'),
        "use_ml_model": data.get('use_ml_model', False)
    }
    
    result, error = call_api("/predict", method="POST", data=payload)
    
    if error:
        return jsonify({"error": error}), 500
    
    # Add to history
    history_entry = {
        'timestamp': datetime.now().isoformat(),
        'title': data['title'],
        'creative': result['creative'],
        'quality': result['quality'],
        'model_type': result['model_type'],
        'category': data.get('category', 'Electronics'),
        'quality_label': get_quality_label(result['quality']),
        'quality_color': get_quality_color(result['quality'])
    }
    session_history.insert(0, history_entry)
    
    # Keep only last 100 entries
    if len(session_history) > 100:
        session_history.pop()
    
    return jsonify(result)

@app.route('/api/history')
def get_history():
    """Get generation history"""
    min_quality = float(request.args.get('min_quality', 0.0))
    filtered = [h for h in session_history if h['quality'] >= min_quality]
    return jsonify(filtered)

@app.route('/api/history/clear', methods=['POST'])
def clear_history():
    """Clear history"""
    session_history.clear()
    return jsonify({"message": "History cleared"})

@app.route('/history')
def history_page():
    """History page"""
    return render_template('history.html', history=session_history)

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'production') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
