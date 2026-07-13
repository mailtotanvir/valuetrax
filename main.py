import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks, status
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List
import os

import database
from services.orchestrator import PMOFinOpsOrchestrator
from config import config

app = FastAPI(
    title=config.APP_NAME,
    version=config.VERSION,
    description="ePMO & Vendor FinOps Swarm Intelligence System"
)

# Create static folder
static_dir = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)

orchestrator = PMOFinOpsOrchestrator()

# Request schemas
class TriggerPMORequest(BaseModel):
    target_id: int
    event_type: str  # PROJECT_RISK or VENDOR_SLA

class GatePMODecisionRequest(BaseModel):
    case_id: int
    decision: str  # APPROVED or REJECTED
    comments: Optional[str] = ""

# API Endpoints
@app.get("/api/portfolio")
async def get_portfolio_summary():
    data = database.get_pmo_portfolio_details()
    cases = database.get_all_pmo_cases()
    
    # Calculate FinOps / Token Economics aggregated metrics
    total_tokens = sum(c["tokens_consumed"] for c in cases)
    total_cost = sum(c["actual_cost"] for c in cases)
    completed_cases = sum(1 for c in cases if c["status"] == "COMPLETED")
    
    # Task per Token (TPT) ratio: Remediations / (Tokens / 100k)
    tpt_ratio = 0.0
    if total_tokens > 0:
        tpt_ratio = completed_cases / (total_tokens / 100000.0)
        
    return {
        "projects": data["projects"],
        "vendors": data["vendors"],
        "finops": {
            "total_tokens": total_tokens,
            "total_cost": total_cost,
            "completed_remediations": completed_cases,
            "tpt_ratio": round(tpt_ratio, 3),
            "model_pricing": config.MODEL_PRICING
        }
    }

@app.get("/api/project/{project_id}")
async def get_project(project_id: int):
    proj = database.get_project_details(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")
    return proj

@app.get("/api/vendor/{vendor_id}")
async def get_vendor(vendor_id: int):
    vend = database.get_vendor_details(vendor_id)
    if not vend:
        raise HTTPException(status_code=404, detail="Vendor not found.")
    return vend

@app.get("/api/cases")
async def get_cases():
    return database.get_all_pmo_cases()

@app.get("/api/case/{case_id}")
async def get_case(case_id: int):
    details = database.get_pmo_case_details(case_id)
    if not details:
        raise HTTPException(status_code=404, detail="PMO case not found.")
    return details

@app.post("/api/trigger", status_code=status.HTTP_201_CREATED)
async def trigger_pmo_swarm(payload: TriggerPMORequest, background_tasks: BackgroundTasks):
    if payload.event_type == "PROJECT_RISK":
        proj = database.get_project_details(payload.target_id)
        if not proj:
            raise HTTPException(status_code=404, detail="Target project not found.")
    elif payload.event_type == "VENDOR_SLA":
        vend = database.get_vendor_details(payload.target_id)
        if not vend:
            raise HTTPException(status_code=404, detail="Target vendor not found.")
    else:
        raise HTTPException(status_code=400, detail="Invalid event type. Must be PROJECT_RISK or VENDOR_SLA")
        
    # Trigger orchestrator in a thread so API is responsive
    background_tasks.add_task(
        orchestrator.initiate_pmo_pipeline,
        payload.target_id,
        payload.event_type
    )
    return {"message": "ePMO Swarm pipeline triggered successfully."}

@app.post("/api/gate/decision")
async def submit_pmo_decision(payload: GatePMODecisionRequest, background_tasks: BackgroundTasks):
    details = database.get_pmo_case_details(payload.case_id)
    if not details:
        raise HTTPException(status_code=404, detail="Case not found.")
        
    case_status = details["case"]["status"]
    
    if case_status == "PENDING_REALLOCATION_APPROVAL":
        background_tasks.add_task(
            orchestrator.process_reallocation_gate,
            payload.case_id,
            payload.decision,
            payload.comments
        )
        return {"message": f"Gate 1 Reallocation decision '{payload.decision}' processed."}
        
    elif case_status == "PENDING_SLA_REMEDY_APPROVAL":
        background_tasks.add_task(
            orchestrator.process_penalty_gate,
            payload.case_id,
            payload.decision,
            payload.comments
        )
        return {"message": f"Gate 2 Vendor Penalty decision '{payload.decision}' processed."}
        
    raise HTTPException(status_code=400, detail=f"No active gate pending approval. Case is in status: {case_status}")

from services.ppm_bridge import PPMEnterpriseBridge

ppm_bridge = PPMEnterpriseBridge()

class MCPToolExecutionRequest(BaseModel):
    name: str
    arguments: dict

# Enterprise PPM Sync Endpoints
@app.get("/api/ppm/systems")
async def get_ppm_systems():
    return ppm_bridge.get_connected_systems()

@app.post("/api/ppm/sync/{system_id}")
async def sync_ppm_system(system_id: str):
    res = ppm_bridge.trigger_system_sync(system_id)
    if not res["success"]:
        raise HTTPException(status_code=400, detail=res["error"])
    return res

# Model Context Protocol (MCP) Endpoints
@app.get("/api/mcp/tools")
async def get_mcp_tools():
    return ppm_bridge.get_mcp_tools_schema()

@app.post("/api/mcp/execute")
async def execute_mcp_tool(payload: MCPToolExecutionRequest):
    res = ppm_bridge.execute_mcp_tool(payload.name, payload.arguments)
    if res.get("status") == "error":
        raise HTTPException(status_code=400, detail=res.get("message"))
    return res

# Serve UI static index
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

if __name__ == "__main__":
    database.init_db()
    uvicorn.run("main:app", host=config.HOST, port=config.PORT, reload=True)
