import requests
import time

PROMETHEUS_URL = "http://localhost:9090"

def get_metric(query):
    response = requests.get(f"{PROMETHEUS_URL}/api/v1/query", params={'query': query})
    results = response.json()['data']['result']
    return results

# Test: Check if apps are UP
status = get_metric("up")
for s in status:
    instance = s['metric']['instance']
    is_up = "ALIVE" if s['value'][1] == "1" else "DEAD"
    print(f"Service {instance} is {is_up}")