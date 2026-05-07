#!/usr/bin/env python3
# A simple Linux agent that can execute commands and report status.
import json
import os
import shlex
import subprocess
import sys
import time


def run_command(command):
    try:
        result = subprocess.run(
            shlex.split(command),
            capture_output=True,
            text=True,
            timeout=60,
        )
        return {
            "returncode": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        }
    except subprocess.TimeoutExpired:
        return {"returncode": -1, "stdout": "", "stderr": "timeout"}
    except Exception as exc:
        return {"returncode": -1, "stdout": "", "stderr": str(exc)}


TASKS = {
    "list_dir": "ls -la",
    "disk_usage": "df -h",
    "uptime": "uptime",
    "hostname": "hostname",
}


def get_status():
    return {
        "cwd": os.getcwd(),
        "platform": sys.platform,
        "python_version": sys.version.split()[0],
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def run_task(task_name, args=None):
    command = TASKS.get(task_name)
    if not command:
        return {"error": f"unknown task: {task_name}"}
    if args:
        command = f"{command} {shlex.join(args)}"
    return run_command(command)


def list_tasks():
    return list(TASKS.keys())


def main():
    print("linux-agent ready")
    while True:
        try:
            line = input()
        except EOFError:
            break
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps({"error": "invalid json"}))
            continue

        action = request.get("action")
        if action == "run":
            command = request.get("command", "")
            print(json.dumps({"result": run_command(command)}))
        elif action == "task":
            task_name = request.get("task", "")
            args = request.get("args")
            print(json.dumps({"result": run_task(task_name, args)}))
        elif action == "tasks":
            print(json.dumps({"result": list_tasks()}))
        elif action == "status":
            print(json.dumps({"result": get_status()}))
        elif action == "exit":
            print(json.dumps({"result": "exiting"}))
            break
        else:
            print(json.dumps({"error": "unknown action"}))

    return 0


if __name__ == "__main__":
    sys.exit(main())
