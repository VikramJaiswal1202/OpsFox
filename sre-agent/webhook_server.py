from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from risk_assessor import evaluate_commit_risk

app = FastAPI(title="SRE Agent Webhook")

class CommitPayload(BaseModel):
    commit_id: str
    service_name: str
    diff: str

@app.post("/webhook/pr")
async def process_pr(payload: CommitPayload):
    print(f"[*] Received PR {payload.commit_id} for {payload.service_name}")
    
    # Run the Agentic Evaluation
    assessment = evaluate_commit_risk(payload.service_name, payload.diff)
    
    print(f"[*] Assessment Result: {assessment['category']}")
    
    # Action Logic based on Category
    if assessment["category"] == "CRITICAL":
        # In a real setup, this would ping Slack/PagerDuty
        status = "BLOCKED: Requires SRE Approval"
    elif assessment["category"] == "WARNING":
        status = "FLAGGED: Canary Rollout Required"
    else:
        status = "APPROVED: Auto-Merge"

    return {
        "commit_id": payload.commit_id,
        "action": status,
        "assessment": assessment
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)