import requests
import subprocess
from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="llama3.2:3b")

def get_system_health():
    try:
        response = requests.get("http://localhost:9090/api/v1/query", params={'query': 'up'})
        results = response.json()['data']['result']
        return "\n".join([f"- {r['metric'].get('job')} is {'ONLINE' if r['value'][1] == '1' else 'OFFLINE'}" for r in results])
    except:
        return "CRITICAL: Prometheus Unreachable"

def restart_service(service_name):
    print(f"--- AGENT ACTION: Restarting {service_name} ---")
    # This runs the actual docker command from Python
    result = subprocess.run(["docker-compose", "start", service_name], capture_output=True, text=True)
    return result.stdout

def run_sre_loop():
    status = get_system_health()
    
    # We add a specific instruction: if a service is OFFLINE, output 'RESTART: service-name'
    prompt = f"""
    Current Status:
    {status}

    You are an autonomous SRE. 
    1. If a service is OFFLINE, analyze the risk.
    2. If the risk is acceptable, end your response with the exact string: "COMMAND: RESTART <service-name>"
    3. If everything is ONLINE, just say "System Healthy".
    """
    
    response = llm.invoke(prompt)
    print(f"--- SRE REASONING ---\n{response}")

    # Check if the AI wants to take action
    if "COMMAND: RESTART" in response:
        service = "backend-api" if "backend" in response.lower() else "frontend"
        action_result = restart_service(service)
        print(f"Action Output: {action_result}")

if __name__ == "__main__":
    run_sre_loop()