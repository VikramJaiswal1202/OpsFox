import requests
from langchain_community.llms import Ollama

# 1. Connect to your Local Brain
llm = Ollama(model="llama3.2:3b")

def get_system_health():
    # Query Prometheus for the 'up' status
    try:
        response = requests.get("http://localhost:9090/api/v1/query", params={'query': 'up'})
        results = response.json()['data']['result']
        health_report = ""
        for r in results:
            name = r['metric'].get('job', 'unknown')
            status = "ONLINE" if r['value'][1] == "1" else "OFFLINE"
            health_report += f"- Service {name} is {status}\n"
        return health_report
    except:
        return "CRITICAL: Prometheus is unreachable."

# 2. The Reasoning Loop
def analyze_and_remediate():
    current_status = get_system_health()
    
    prompt = f"""
    You are a Senior SRE Agent. Current System Status:
    {current_status}
    
    Task: 
    1. Analyze the status. 
    2. If everything is ONLINE, stay vigilant. 
    3. If something is OFFLINE, explain the risk of restarting it (e.g., potential data loss in Redis).
    
    Response format: Keep it professional and concise.
    """
    
    print("--- SRE AGENT THINKING ---")
    print(llm.invoke(prompt))

if __name__ == "__main__":
    analyze_and_remediate()