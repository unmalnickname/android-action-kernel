from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import os
import base64
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'android-agent-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store latest state
current_state = {
    "status": "Idle",
    "screenshot": None,
    "logs": []
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify(current_state)

@app.route('/api/update', methods=['POST'])
def update_state():
    """Endpoint for the kernel to push updates"""
    data = request.json
    
    # Update state based on what's sent
    if 'status' in data:
        current_state['status'] = data['status']
        socketio.emit('status_update', {'status': data['status']})
        
    if 'screenshot' in data:
        # Expecting base64 string
        current_state['screenshot'] = data['screenshot']
        socketio.emit('screenshot_update', {'image': data['screenshot']})
        
    if 'log' in data:
        log_entry = data['log']
        current_state['logs'].append(log_entry)
        # Keep logs manageable
        if len(current_state['logs']) > 100:
            current_state['logs'].pop(0)
        socketio.emit('log_update', {'log': log_entry})
        
    if 'action' in data:
        socketio.emit('action_update', {'action': data['action']})

    return jsonify({"success": True})

@socketio.on('connect')
def handle_connect():
    logger.info('Client connected')
    # Send current state to new client
    emit('status_update', {'status': current_state['status']})
    if current_state['screenshot']:
        emit('screenshot_update', {'image': current_state['screenshot']})
    emit('log_history', {'logs': current_state['logs']})

if __name__ == '__main__':
    print("🚀 Dashboard running at http://0.0.0.0:5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
