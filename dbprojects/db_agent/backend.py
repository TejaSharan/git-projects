from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)

# In-memory storage for simplicity
# Structure: {'agent_id': {'name': '...', 'ip': '...', 'commands': [], 'results': []}}
agents = {}

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    ip = data.get('ip')
    
    agent_id = str(uuid.uuid4())
    agents[agent_id] = {
        'name': name,
        'ip': ip,
        'commands': [],
        'results': []
    }
    print(f"Registered Agent: {name} ({ip}) with ID: {agent_id}")
    return jsonify({'agent_id': agent_id}), 200

@app.route('/commands/<agent_id>', methods=['GET'])
def get_commands(agent_id):
    if agent_id not in agents:
        return jsonify({'error': 'Agent not found'}), 404
        
    commands = agents[agent_id]['commands']
    agents[agent_id]['commands'] = [] # Clear once fetched
    return jsonify({'commands': commands}), 200

@app.route('/results/<agent_id>', methods=['POST'])
def post_results(agent_id):
    if agent_id not in agents:
        return jsonify({'error': 'Agent not found'}), 404
        
    data = request.json
    cmd_id = data.get('cmd_id')
    result = data.get('result')
    
    agents[agent_id]['results'].append({'cmd_id': cmd_id, 'result': result})
    print(f"Result from {agent_id} for cmd {cmd_id}:\n{result}")
    return jsonify({'status': 'success'}), 200

# Endpoint for user to schedule a command
@app.route('/schedule/<agent_id>', methods=['POST'])
def schedule_command(agent_id):
    if agent_id not in agents:
        return jsonify({'error': 'Agent not found'}), 404
        
    data = request.json
    command = data.get('command')
    cmd_id = str(uuid.uuid4())
    
    agents[agent_id]['commands'].append({'cmd_id': cmd_id, 'command': command})
    return jsonify({'status': 'scheduled', 'cmd_id': cmd_id}), 200

@app.route('/agents', methods=['GET'])
def list_agents():
    return jsonify(agents), 200

@app.route('/result/<agent_id>/<cmd_id>', methods=['GET'])
def get_result(agent_id, cmd_id):
    if agent_id not in agents:
        return jsonify({'error': 'Agent not found'}), 404
        
    for res in agents[agent_id]['results']:
        if res['cmd_id'] == cmd_id:
            return jsonify({'status': 'completed', 'result': res['result']}), 200
            
    return jsonify({'status': 'pending'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
