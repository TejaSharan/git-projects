import requests
import time
import sys

BACKEND_URL = "http://localhost:5000"

def list_agents():
    try:
        response = requests.get(f"{BACKEND_URL}/agents")
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.RequestException:
        pass
    return {}

def schedule_command(agent_id, command):
    try:
        response = requests.post(f"{BACKEND_URL}/schedule/{agent_id}", json={"command": command})
        if response.status_code == 200:
            return response.json().get('cmd_id')
    except requests.exceptions.RequestException:
        pass
    print("Failed to schedule command")
    return None

def get_command_result(agent_id, cmd_id):
    try:
        response = requests.get(f"{BACKEND_URL}/result/{agent_id}/{cmd_id}")
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.RequestException:
        pass
    return {'status': 'error'}

def interactive_shell(agent_id, agent_name):
    print(f"\n--- Connected to {agent_name} ---")
    print("Type 'exit' to return to agent selection.")
    
    while True:
        try:
            command = input(f"{agent_name}> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
            
        if command.strip().lower() == 'exit':
            break
        
        if not command.strip():
            continue
            
        cmd_id = schedule_command(agent_id, command)
        if not cmd_id:
            continue
            
        # Poll for result
        while True:
            res = get_command_result(agent_id, cmd_id)
            if res.get('status') == 'completed':
                output = res.get('result', '')
                if output:
                    print(output.strip())
                break
            elif res.get('status') == 'error':
                print("Error retrieving result.")
                break
            time.sleep(1) # Poll every 1 second

def main():
    while True:
        print("\n--- Available Agents ---")
        agents = list_agents()
        if not agents:
            print("No agents currently connected.")
            print("1. Refresh")
            print("2. Exit")
            choice = input("Select an option: ")
            if choice == '2':
                break
            continue
            
        agent_list = list(agents.items())
        for i, (aid, details) in enumerate(agent_list, 1):
            print(f"{i}. {details['name']} (IP: {details['ip']})")
            
        print("0. Refresh / Exit")
        
        choice = input("\nSelect an agent to connect to (number): ")
        
        if choice == '0':
            print("1. Refresh")
            print("2. Exit")
            sub_choice = input("Select an option: ")
            if sub_choice == '2':
                break
            continue
            
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(agent_list):
                selected_agent_id = agent_list[idx][0]
                selected_agent_name = agent_list[idx][1]['name']
                interactive_shell(selected_agent_id, selected_agent_name)
            else:
                print("Invalid selection.")
        except ValueError:
            print("Please enter a valid number.")

if __name__ == "__main__":
    main()
