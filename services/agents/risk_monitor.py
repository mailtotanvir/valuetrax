class RiskMonitorAgent:
    def get_system_prompt(self) -> str:
        return (
            "You are the ePMO Continuous Risk Monitor Agent.\n"
            "Your role is to audit project burn-rates, timelines, and milestone schedules.\n"
            "You analyze data to identify overruns, delays, and critical paths, generating risk audits."
        )

    def generate_audit(self, project: dict) -> str:
        name = project["name"]
        manager = project["manager"]
        budget = project["budget"]
        spent = project["spent"]
        progress = project["progress_pct"]
        
        burn_rate = spent / budget if budget > 0 else 0.0
        overrun_val = spent - budget
        
        milestones_desc = ""
        for m in project.get("milestones", []):
            milestones_desc += f"- {m['milestone_name']} (Due: {m['due_date']}, Status: {m['status']})\n"
            
        audit = (
            f"=== CONTINUOUS RISK MONITOR AUDIT: {name.upper()} ===\n"
            f"Project Manager: {manager}\n"
            f"Financial Status: Budget of ${budget:,.2f} | Spent ${spent:,.2f} ({burn_rate * 100:.1f}% burned)\n"
        )
        
        if spent > budget:
            audit += f"⚠️ EXCEEDED BUDGET ENVELOPE: Overrun of ${overrun_val:,.2f}!\n"
        elif burn_rate >= 0.90:
            audit += "⚠️ HIGH BURNOUT RISK: Less than 10% budget buffer remaining.\n"
        else:
            audit += "✅ FINANCIAL BURNOUT: Within safe contingency envelope.\n"
            
        audit += f"\nActive Project Milestones:\n{milestones_desc}\n"
        
        delayed_items = [m for m in project.get("milestones", []) if m["status"] == "Delayed"]
        if delayed_items:
            audit += f"❌ TIMELINE BLOCKERS DETECTED: {len(delayed_items)} milestones delayed! Critical path impacted."
        else:
            audit += "✅ SCHEDULE HYGIENE: All milestones are current or completed."
            
        return audit
