import time
import socket
import requests
import subprocess
import json
import sys

BACKEND_URL = "http://localhost:5000"

def get_hostname_and_ip():
    hostname = socket.gethostname()
    try:
        # Get IP address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # doesn't even have to be reachable
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return hostname, ip

def register_agent():
    hostname, ip = get_hostname_and_ip()
    name = f"{hostname}_{ip}"
    print(f"Registering as {name}...")
    
    try:
        response = requests.post(f"{BACKEND_URL}/register", json={'name': name, 'ip': ip})
        if response.status_code == 200:
            agent_id = response.json().get('agent_id')
            print(f"Registered successfully! Agent ID: {agent_id}")
            return agent_id
        else:
            print("Registration failed.")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Connection to backend failed: {e}")
        return None

def poll_for_commands(agent_id):
    try:
        response = requests.get(f"{BACKEND_URL}/commands/{agent_id}")
        if response.status_code == 200:
            return response.json().get('commands', [])
    except requests.exceptions.RequestException as e:
        print(f"Error polling commands: {e}")
    return []

def send_result(agent_id, cmd_id, result):
    try:
        requests.post(f"{BACKEND_URL}/results/{agent_id}", json={'cmd_id': cmd_id, 'result': result})
    except requests.exceptions.RequestException as e:
        print(f"Error sending result: {e}")

def execute_command(command):
    print(f"Executing command: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
        output = result.stdout + result.stderr
        return output
    except Exception as e:
        return str(e)

def main():
    if len(sys.argv) > 1:
        global BACKEND_URL
        BACKEND_URL = sys.argv[1]
        
    print(f"Using backend: {BACKEND_URL}")
    agent_id = None
    while not agent_id:
        agent_id = register_agent()
        if not agent_id:
            time.sleep(5)
            
    while True:
        commands = poll_for_commands(agent_id)
        for cmd_obj in commands:
            cmd_id = cmd_obj['cmd_id']
            command = cmd_obj['command']
            
            result = execute_command(command)
            send_result(agent_id, cmd_id, result)
            
        time.sleep(5) # Poll interval

if __name__ == '__main__':
    main()
