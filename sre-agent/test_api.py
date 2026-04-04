import json
import urllib.request

url = "http://localhost:8080/webhook/pr"
data = {
    "commit_id": "abc1234",
    "service_name": "backend-api",
    "diff": "- timeout = 5.0\n+ timeout = 0.1"
}
req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})
try:
    response = urllib.request.urlopen(req)
    print(response.read().decode('utf-8'))
except Exception as e:
    print("Error:", e)
    import traceback
    traceback.print_exc()
