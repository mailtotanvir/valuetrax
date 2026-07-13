import logging
import random
from typing import Dict, Any, List

logger = logging.getLogger("ppm_bridge")

class PPMEnterpriseBridge:
    """
    Enterprise Bridge for PPM Systems (Planview, Jira Align, Clarity)
    Exposes unified standard APIs and an MCP (Model Context Protocol) tool interface.
    """
    def __init__(self):
        # Seeded connection states
        self.systems = {
            "planview": {
                "name": "Planview Enterprise Portfolio",
                "connected": True,
                "last_sync": "Just now",
                "sync_count": 42,
                "endpoint": "https://planview.enterprise.internal/api/v1/portfolios",
                "synced_entities": ["Corporate IT General Contingency", "Strategic Growth Basket"]
            },
            "jira_align": {
                "name": "Atlassian Jira Align",
                "connected": True,
                "last_sync": "5 mins ago",
                "sync_count": 128,
                "endpoint": "https://jira-align.enterprise.internal/api/v2/epics",
                "synced_entities": ["Cloud Migration Epic", "Edge Security Gateway Feature"]
            },
            "clarity": {
                "name": "Broadcom Clarity PPM",
                "connected": True,
                "last_sync": "1 hour ago",
                "sync_count": 19,
                "endpoint": "https://clarity.enterprise.internal/api/v3/resources",
                "synced_entities": ["Sarah Jenkins (Resource Allocation)", "Cloud Security Staffing Pool"]
            }
        }

    def get_connected_systems(self) -> Dict[str, Any]:
        return self.systems

    def trigger_system_sync(self, system_id: str) -> Dict[str, Any]:
        if system_id not in self.systems:
            return {"success": False, "error": "System not recognized."}
            
        sys = self.systems[system_id]
        sys["sync_count"] += 1
        sys["last_sync"] = "Just now"
        
        # Simulate syncing entity updates
        if system_id == "planview":
            sys["synced_entities"] = ["Corporate IT General Contingency", "Strategic Growth Basket", f"Remediation Offset #{random.randint(100,999)}"]
        elif system_id == "jira_align":
            sys["synced_entities"] = ["Cloud Migration Epic", "Edge Security Gateway Feature", f"Jira Issue JIRA-{random.randint(1000,9999)}"]
        elif system_id == "clarity":
            sys["synced_entities"] = ["Sarah Jenkins (Resource Allocation)", "Cloud Security Staffing Pool", f"Staff Allocation Resource CL-{random.randint(10,99)}"]
            
        return {
            "success": True,
            "system": sys
        }

    # Model Context Protocol (MCP) Interface Definition
    def get_mcp_tools_schema(self) -> List[Dict[str, Any]]:
        """
        Returns MCP schemas so compatible LLM clients (e.g., Cursor, Claude Desktop)
        can auto-discover and call these tools to interact with Planview, Jira Align, or Clarity.
        """
        return [
            {
                "name": "get_ppm_project_metrics",
                "description": "Reads operational metrics, budgets, and staff allocations from Planview, Jira Align, or Clarity.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "system": {"type": "string", "enum": ["planview", "jira_align", "clarity"], "description": "Target PPM platform"},
                        "project_id": {"type": "integer", "description": "Target entity or project identifier"}
                    },
                    "required": ["system", "project_id"]
                }
            },
            {
                "name": "sync_contingency_reallocation",
                "description": "Pushes approved budget reallocation back to Planview strategic ledgers.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "project_id": {"type": "integer", "description": "Target project identifier"},
                        "amount": {"type": "number", "description": "Contingency dollar amount to reallocate"}
                    },
                    "required": ["project_id", "amount"]
                }
            },
            {
                "name": "create_sla_violation_jira_align_ticket",
                "description": "Automatically opens a blocking issue inside Jira Align linked to epic milestone delays.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "vendor_id": {"type": "integer", "description": "Vendor identifier causing the delay"},
                        "epic_name": {"type": "string", "description": "Jira Align epic title or feature summary"}
                    },
                    "required": ["vendor_id", "epic_name"]
                }
            }
        ]

    def execute_mcp_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes an incoming MCP tool call from the agent client.
        """
        if tool_name == "get_ppm_project_metrics":
            system = arguments.get("system")
            proj_id = arguments.get("project_id")
            if system == "planview":
                return {
                    "status": "success",
                    "metrics": {
                        "entity_id": proj_id,
                        "strategic_alignment": "95%",
                        "financial_rag": "AMBER",
                        "contingency_draw_limit": "$500,000"
                    }
                }
            elif system == "jira_align":
                return {
                    "status": "success",
                    "metrics": {
                        "epic_id": proj_id,
                        "sprint_velocity": "84 pts",
                        "scope_change_pct": "+12%",
                        "blocking_dependencies": "2"
                    }
                }
            elif system == "clarity":
                return {
                    "status": "success",
                    "metrics": {
                        "resource_id": proj_id,
                        "staffing_coverage_pct": "100% Allocated",
                        "billed_burn_rate_daily": "$2,400"
                    }
                }
            return {"status": "error", "message": "Unknown system."}

        elif tool_name == "sync_contingency_reallocation":
            proj_id = arguments.get("project_id")
            amount = arguments.get("amount")
            # Log action simulating push to Planview endpoint
            logger.info(f"Pushed to Planview Endpoint: Project {proj_id} offset by {amount}")
            return {
                "status": "success",
                "message": f"Successfully posted reallocation of ${amount:,.2f} to Planview financial ledger.",
                "ledger_transaction_id": f"TX-PV-{random.randint(100000,999999)}"
            }

        elif tool_name == "create_sla_violation_jira_align_ticket":
            vendor_id = arguments.get("vendor_id")
            epic_name = arguments.get("epic_name")
            logger.info(f"Opened JIRA Align Ticket: SLA violations for Vendor {vendor_id} on Epic {epic_name}")
            return {
                "status": "success",
                "message": f"Created Jira Align Block Epic ticket for epic '{epic_name}'. Ref: JIRA-ALIGN-{random.randint(1000,9999)}",
                "is_blocking": True
            }

        return {"status": "error", "message": "Tool not recognized."}
