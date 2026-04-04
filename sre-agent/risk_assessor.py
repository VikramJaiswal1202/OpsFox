import json
import re
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

# 1. Load Topology
with open("topology.json", "r") as f:
    TOPOLOGY = json.load(f)

# 2. Heuristic Filter (The "Cheap" Check)
HIGH_RISK_KEYWORDS = [r"timeout", r"sleep", r"DROP", r"ALTER", r"max_connections", r"replica"]

def quick_heuristic_check(diff_text):
    for keyword in HIGH_RISK_KEYWORDS:
        if re.search(keyword, diff_text, re.IGNORECASE):
            return True
    return False

# 3. LLM Evaluator (The "Deep" Check)
def evaluate_commit_risk(service_name, diff_text):
    # If the cheap check passes and it's not a critical file, mark safe early.
    if not quick_heuristic_check(diff_text) and service_name not in ["docker-compose.yml"]:
        return {"category": "SAFE", "risk_score": 10, "message": "No risk keywords detected."}

    # Otherwise, ask the LLM
    gemini_api_key = os.environ.get("GEMINI_API_KEY")
    if not gemini_api_key:
        return {"category": "CRITICAL", "risk_score": 100, "message": "GEMINI_API_KEY not found. Blocking by default."}
    
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=gemini_api_key)
    
    dependencies = TOPOLOGY["services"].get(service_name, {}).get("depends_on", "Unknown")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Senior Site Reliability Engineer. Evaluate the Operational Blast Radius of this commit.
        Respond ONLY in valid JSON format with keys: "category" (SAFE, WARNING, CRITICAL), "risk_score" (1-100), and "sre_warning_message"."""),
        ("human", f"""
        Service Modified: {service_name}
        Dependencies: {dependencies}
        Git Diff: 
        {diff_text}
        """)
    ])
    
    chain = prompt | llm
    try:
        response = chain.invoke({})
        clean_content = response.content.strip()
        if clean_content.startswith("```json"):
            clean_content = clean_content[7:]
        elif clean_content.startswith("```"):
            clean_content = clean_content[3:]
        if clean_content.endswith("```"):
            clean_content = clean_content[:-3]
        return json.loads(clean_content.strip())
    except json.JSONDecodeError:
        return {"category": "WARNING", "risk_score": 50, "message": "Failed to parse LLM response. Manual review required."}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"category": "CRITICAL", "risk_score": 100, "message": "LLM inaccessible. Blocking PR for safety by default."}