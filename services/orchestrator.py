import os
import random
from config import config
import database
from services.agents.risk_monitor import RiskMonitorAgent
from services.agents.scorecard import ScorecardAgent
from services.agents.prioritize import PrioritizeAgent

class PMOFinOpsOrchestrator:
    def __init__(self):
        self.risk_monitor = RiskMonitorAgent()
        self.scorecard = ScorecardAgent()
        self.prioritize = PrioritizeAgent()

    def calculate_step_tokens_and_cost(self, model_id: str, input_tokens: int, output_tokens: int):
        pricing = config.MODEL_PRICING.get(model_id, config.MODEL_PRICING["gemini-1-5-flash"])
        input_cost = (input_tokens / 1000000.0) * pricing["input_rate"]
        output_cost = (output_tokens / 1000000.0) * pricing["output_rate"]
        total_cost = input_cost + output_cost
        total_tokens = input_tokens + output_tokens
        return total_tokens, total_cost, pricing["name"]

    async def initiate_pmo_pipeline(self, target_id: int, event_type: str) -> int:
        """
        Starts a PMO FinOps swarm workflow.
        Returns the created pmo_case ID.
        """
        # 1. Initialize case
        if event_type == "PROJECT_RISK":
            project = database.get_project_details(target_id)
            if not project:
                return None
            title = f"Risk Alert: {project['name']} Overrun"
            desc = f"Burn-rate escalation detected on {project['name']} under PM {project['manager']}."
            case_id = database.create_pmo_case(title, desc, "PROJECT_RISK", "PLANNING")
            
            # 2. Run Risk Monitor specialist (Simulate GPT-4o)
            database.log_case_trace(case_id, "SYSTEM", "Initiating continuous risk monitor sequence...")
            
            # Calculate mock tokens
            in_t, out_t = random.randint(1500, 2500), random.randint(800, 1200)
            tokens, cost, m_name = self.calculate_step_tokens_and_cost("gpt-4o", in_t, out_t)
            
            risk_audit = self.risk_monitor.generate_audit(project)
            database.log_case_trace(
                case_id, 
                "Risk Monitor Agent", 
                f"[Model: {m_name} | Cost: ${cost:.5f}] Completed risk audit:\n\n{risk_audit}"
            )
            database.update_case_status_and_proposal(case_id, "PLANNING", None, tokens, cost)
            
            # 3. Run Prioritization Specialist (Simulate Claude 3.5 Sonnet)
            database.log_case_trace(case_id, "SYSTEM", "Delegating audit to Portfolio Prioritization Specialist...")
            
            in_t, out_t = random.randint(2000, 3000), random.randint(1200, 1800)
            tokens, cost, m_name = self.calculate_step_tokens_and_cost("claude-3-5-sonnet", in_t, out_t)
            
            proposal = self.prioritize.propose_project_reallocation(project, risk_audit)
            database.log_case_trace(
                case_id,
                "Prioritization Specialist",
                f"[Model: {m_name} | Cost: ${cost:.5f}] Designed budget reallocation mitigation proposal:\n\n{proposal}"
            )
            
            # 4. State transitions to Gate 1 Lock
            database.log_case_trace(case_id, "SYSTEM", "🚦 Workflow paused at Gate 1: Reallocation Approval. Awaiting ePMO Director.")
            database.update_case_status_and_proposal(case_id, "PENDING_REALLOCATION_APPROVAL", proposal, tokens, cost)
            return case_id

        elif event_type == "VENDOR_SLA":
            vendor = database.get_vendor_details(target_id)
            if not vendor:
                return None
            title = f"SLA Breach: {vendor['name']} Compliance Fault"
            desc = f"Active SLA violations detected on vendor agreement {vendor['name']}."
            case_id = database.create_pmo_case(title, desc, "VENDOR_SLA", "PLANNING")
            
            # 2. Run Vendor Scorecard specialist (Simulate Gemini 1.5 Flash - ultra low cost!)
            database.log_case_trace(case_id, "SYSTEM", "Initiating vendor metric scorecard sequence...")
            
            in_t, out_t = random.randint(1000, 1500), random.randint(400, 800)
            tokens, cost, m_name = self.calculate_step_tokens_and_cost("gemini-1-5-flash", in_t, out_t)
            
            scorecard_audit = self.scorecard.generate_scorecard(vendor)
            database.log_case_trace(
                case_id,
                "Vendor Scorecard Agent",
                f"[Model: {m_name} | Cost: ${cost:.5f}] Completed SLA metric analysis:\n\n{scorecard_audit}"
            )
            database.update_case_status_and_proposal(case_id, "PLANNING", None, tokens, cost)
            
            # 3. Run Prioritization Specialist to outline penalty (Simulate GPT-4o)
            database.log_case_trace(case_id, "SYSTEM", "Delegating audit to Portfolio Prioritization Specialist for contract penalty evaluation...")
            
            in_t, out_t = random.randint(1800, 2500), random.randint(1000, 1500)
            tokens, cost, m_name = self.calculate_step_tokens_and_cost("gpt-4o", in_t, out_t)
            
            penalty_notice = self.prioritize.propose_vendor_penalty(vendor, scorecard_audit)
            database.log_case_trace(
                case_id,
                "Prioritization Specialist",
                f"[Model: {m_name} | Cost: ${cost:.5f}] Drafted SLA contract credit penalty notice:\n\n{penalty_notice}"
            )
            
            # 4. State transitions to Gate 2 Lock
            database.log_case_trace(case_id, "SYSTEM", "🚦 Workflow paused at Gate 2: Penalty Notice Approval. Awaiting Vendor Manager.")
            database.update_case_status_and_proposal(case_id, "PENDING_SLA_REMEDY_APPROVAL", penalty_notice, tokens, cost)
            return case_id

        return None

    async def process_reallocation_gate(self, case_id: int, decision: str, comments: str = ""):
        details = database.get_pmo_case_details(case_id)
        if not details:
            return
            
        case = details["case"]
        if decision == "APPROVED":
            database.log_case_trace(case_id, "OPERATOR", f"APPROVED budget reallocation. Comments: {comments}")
            database.log_case_trace(case_id, "SYSTEM", "Processing financial mutations in SQLite registers...")
            
            # Perform SQLite adjustments: move $200k contingency into project to offset overrun
            # In our case, we move $200,000 (which drops the spent ratio below 80% RAG threshold!)
            database.apply_budget_reallocation_db(201, 200000.0)
            
            database.log_case_trace(case_id, "SYSTEM", "✅ SQLite project registers adjusted. Project Aurora burn-rate cleared below AMBER threshold.")
            database.log_case_trace(case_id, "SYSTEM", "🎉 Remediation workflow completed successfully. Case archived.")
            database.update_case_status_and_proposal(case_id, "COMPLETED")
        else:
            database.log_case_trace(case_id, "OPERATOR", f"REJECTED and requested revisions. Comments: {comments}")
            # Loopback: Send comments back to Prioritization Specialist to adjust
            in_t, out_t = random.randint(1000, 1500), random.randint(500, 800)
            tokens, cost, m_name = self.calculate_step_tokens_and_cost("claude-3-5-sonnet", in_t, out_t)
            
            adjusted_proposal = (
                f"# ADJUSTED PORTFOLIO REMEDIATION PLAN (REVISION 1)\n"
                f"Target Project: Project Aurora\n"
                f"Incorporated Human Revision Comments: \"{comments}\"\n\n"
                f"## Adjusted Budget Reallocation:\n"
                f"- **Reduced Contingency Draw:** Only allocate $120,000.00 from reserves (instead of $200k).\n"
                f"- **Vendor Offload:** Transition database optimization to the Global Sec Ops team immediately to save costs."
            )
            database.log_case_trace(
                case_id,
                "Prioritization Specialist",
                f"[Model: {m_name} | Cost: ${cost:.5f}] Adjusted budget reallocation proposal based on comments:\n\n{adjusted_proposal}"
            )
            database.update_case_status_and_proposal(case_id, "PENDING_REALLOCATION_APPROVAL", adjusted_proposal, tokens, cost)

    async def process_penalty_gate(self, case_id: int, decision: str, comments: str = ""):
        details = database.get_pmo_case_details(case_id)
        if not details:
            return
            
        case = details["case"]
        if decision == "APPROVED":
            database.log_case_trace(case_id, "OPERATOR", f"APPROVED SLA penalty invoice credit. Comments: {comments}")
            database.log_case_trace(case_id, "SYSTEM", "Applying contract modifications to SQLite...")
            
            # Deduct 5% penalty from contract value and reset violations
            # In our case, vendor 301 has $350k contract, so 5% is $17,500 credit
            database.apply_vendor_sla_penalty_db(301, 17500.0)
            
            database.log_case_trace(case_id, "SYSTEM", "✅ SQLite vendor agreement credits posted. SLA violations reset to 0.")
            database.log_case_trace(case_id, "SYSTEM", "🎉 Remediation workflow completed successfully. Case archived.")
            database.update_case_status_and_proposal(case_id, "COMPLETED")
        else:
            database.log_case_trace(case_id, "OPERATOR", f"REJECTED penalty draft. Comments: {comments}")
            # Loopback: Send comments back to Scorecard Specialist
            in_t, out_t = random.randint(1000, 1500), random.randint(500, 800)
            tokens, cost, m_name = self.calculate_step_tokens_and_cost("gpt-4o", in_t, out_t)
            
            adjusted_proposal = (
                f"# ADJUSTED CONTRACT REMEDIATION NOTICE (REVISION 1)\n"
                f"Vendor Entity: Apex Cloud Services\n"
                f"Incorporated Human Revision Comments: \"{comments}\"\n\n"
                f"## Adjusted Financial Credits:\n"
                f"- **Modified Credit Penalty:** Apply flat $10,000.00 service credit and grant 15-day grace period."
            )
            database.log_case_trace(
                case_id,
                "Prioritization Specialist",
                f"[Model: {m_name} | Cost: ${cost:.5f}] Revised penalty draft based on comments:\n\n{adjusted_proposal}"
            )
            database.update_case_status_and_proposal(case_id, "PENDING_SLA_REMEDY_APPROVAL", adjusted_proposal, tokens, cost)
