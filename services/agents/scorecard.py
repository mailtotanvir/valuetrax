class ScorecardAgent:
    def get_system_prompt(self) -> str:
        return (
            "You are the ePMO Vendor Scorecard Specialist.\n"
            "Your role is to inspect SLAs, SLA violations, contract values, and performance scores.\n"
            "You generate vendor scorecards and issue violation audits."
        )

    def generate_scorecard(self, vendor: dict) -> str:
        name = vendor["name"]
        service = vendor["service_type"]
        val = vendor["contract_value"]
        rating = vendor["performance_score"]
        
        sla_desc = ""
        total_violations = 0
        for s in vendor.get("slas", []):
            sla_desc += f"- {s['metric_name']}: Threshold: {s['threshold']} | Current: {s['current_value']} (Violations: {s['violations']})\n"
            total_violations += s["violations"]
            
        audit = (
            f"=== VENDOR PERFORMANCE SCORECARD: {name.upper()} ===\n"
            f"Service Category: {service}\n"
            f"Contract Value: ${val:,.2f} | Performance Rating: {rating}/100\n"
            f"\nSLA Monitor Status:\n{sla_desc}\n"
        )
        
        if total_violations >= 5:
            audit += f"❌ SEVERE SLA BREACH DETECTED: {total_violations} active violations logged! Initiating vendor penalty review."
        elif total_violations > 0:
            audit += f"⚠️ MODERATE SLA RISK: {total_violations} warning flags. Needs close supervision."
        else:
            audit += "✅ COMPLIANT SLA HYGIENE: Zero violations logged across active contracts."
            
        return audit
