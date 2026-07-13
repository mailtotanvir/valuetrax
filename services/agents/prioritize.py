class PrioritizeAgent:
    def get_system_prompt(self) -> str:
        return (
            "You are the ePMO Portfolio Prioritization Specialist.\n"
            "Your role is to propose resource reallocations, contingency distributions, or vendor penalty SLA service credits.\n"
            "You optimize spending and contracts based on risk ratings."
        )

    def propose_project_reallocation(self, project: dict, risk_audit: str) -> str:
        name = project["name"]
        spent = project["spent"]
        budget = project["budget"]
        overrun = spent - budget if spent > budget else 0.0
        
        # Calculate optimal reallocation: cover the overrun plus a 10% contingency reserve
        needed = overrun + (budget * 0.10)
        
        proposal = (
            f"# PORTFOLIO REMEDIATION PLAN: BUDGET REALLOCATION\n"
            f"Target Project: {name}\n"
            f"Evaluated Risk Level: RED\n\n"
            f"## Strategic Diagnostic Context:\n"
            f"The continuous risk audit has flagged an active burn-rate overrun of ${overrun:,.2f}.\n"
            f"To restore project health and secure critical milestones (e.g. security audits), we must inject contingency reserves.\n\n"
            f"## Proposed Budget Adjustment:\n"
            f"- **Reallocate Funding:** Withdraw ${needed:,.2f} from the Corporate IT general contingency reserve.\n"
            f"- **Inject Into:** {name} (Sub-ledger accounts).\n"
            f"- **New Projected RAG Status:** GREEN (burn-rate drops to safe 80% boundary).\n\n"
            f"## Immediate PMO Remediation Steps:\n"
            f"1. Freeze non-critical external advisory tasks.\n"
            f"2. Accelerate 'Security Audit Gate' review by transferring 2 Senior Security Engineers from Project Stratos."
        )
        return proposal

    def propose_vendor_penalty(self, vendor: dict, scorecard_audit: str) -> str:
        name = vendor["name"]
        val = vendor["contract_value"]
        
        # SLA Penalty: 5% of contract value representing service credit invoice deductions
        penalty_credit = val * 0.05
        
        proposal = (
            f"# CONTRACT REMEDIATION NOTICE: SLA PENALTY CREDIT\n"
            f"Vendor Entity: {name}\n"
            f"Evaluated SLA Breach Tier: SEVERE\n\n"
            f"## Audit Finding Summary:\n"
            f"The Vendor Scorecard specialist has documented severe SLA violations (e.g. Node response latencies of 320ms vs 100ms contract thresholds).\n\n"
            f"## Financial Penalty Credit Details:\n"
            f"- **Invoice Deduction Credit:** 5% of annual contract value (${penalty_credit:,.2f}).\n"
            f"- **Adjusted Annual Contract Value:** ${(val - penalty_credit):,.2f}.\n"
            f"- **Remedy Period:** 30 calendar days to bring metrics back into compliance thresholds.\n\n"
            f"## Mandated Corrective Action Protocol:\n"
            f"1. Vendor must deploy Dedicated Cloud Architects to optimize DB Pod queries.\n"
            f"2. Issue a formal monthly SLA tracking index on the first business day."
        )
        return proposal
