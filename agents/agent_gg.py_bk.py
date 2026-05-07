import subprocess
import time
import os

# Define allowed tasks for security
ALLOWED_TASKS = {
    "get_stats": "top -bn1 | head -n 5",
    "check_disk": "df -h",
    "restart_nginx": "systemctl restart nginx"
}

def execute_task(task_name):
    if task_name in ALLOWED_TASKS:
        cmd = ALLOWED_TASKS[task_name]
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout
    return "Task not authorized."

if __name__ == "__main__":
    print("Agent is running...")
    while True:
        # Example: Check for a task file (replace with an API call if needed)
        if os.path.exists("/tmp/task.txt"):
            with open("/tmp/task.txt", "r") as f:
                task = f.read().strip()
            
            print(f"Executing: {task}")
            output = execute_task(task)
            
            with open("/tmp/response.txt", "w") as f:
                f.write(output)
            
            os.remove("/tmp/task.txt")
        
        time.sleep(5)

'''
############
# 
# [Unit]
# Description=Custom Linux Task Agent
# After=network.target
# 
# [Service]
# ExecStart=/usr/bin/python3 /path/to/your/agent.py
# Restart=always
# User=root

# [Install]
# WantedBy=multi-user.target

####################
'''