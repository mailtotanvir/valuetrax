import unittest
import os
import asyncio
from config import config

# Set test DB in Temp to avoid WSL lock clashes
TEST_PMO_DB_PATH = os.path.join(os.environ.get("TEMP", "/tmp"), "test_valuetrax.db")
config.DB_PATH = TEST_PMO_DB_PATH

import database
from services.orchestrator import PMOFinOpsOrchestrator

class TestPMOSwarm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.path.exists(TEST_PMO_DB_PATH):
            os.remove(TEST_PMO_DB_PATH)
        database.init_db()
        cls.orchestrator = PMOFinOpsOrchestrator()

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(TEST_PMO_DB_PATH):
            try:
                os.remove(TEST_PMO_DB_PATH)
            except Exception:
                pass

    def test_01_portfolio_aggregations(self):
        """Verify database pulls projects with RAG states."""
        data = database.get_pmo_portfolio_details()
        self.assertEqual(len(data["projects"]), 3)
        self.assertEqual(data["projects"][0]["rag_status"], "RED")
        self.assertEqual(data["projects"][0]["manager"], "Sarah Jenkins")

    def test_02_project_risk_pipeline(self):
        """Verify PROJECT_RISK alert triggers monitor and prioritization specialists and halts at Gate 1."""
        case_id = asyncio.run(
            self.orchestrator.initiate_pmo_pipeline(201, "PROJECT_RISK")
        )
        self.assertIsNotNone(case_id)
        
        details = database.get_pmo_case_details(case_id)
        self.assertEqual(details["case"]["status"], "PENDING_REALLOCATION_APPROVAL")
        self.assertIn("contingency", details["case"]["proposed_action"])
        
        # Verify Token Accounting
        self.assertGreater(details["case"]["tokens_consumed"], 0)
        self.assertGreater(details["case"]["actual_cost"], 0.0)

    def test_03_vendor_sla_pipeline(self):
        """Verify VENDOR_SLA alert audits SLAs and pauses at Gate 2."""
        case_id = asyncio.run(
            self.orchestrator.initiate_pmo_pipeline(301, "VENDOR_SLA")
        )
        self.assertIsNotNone(case_id)
        
        details = database.get_pmo_case_details(case_id)
        self.assertEqual(details["case"]["status"], "PENDING_SLA_REMEDY_APPROVAL")
        self.assertIn("SLA PENALTY CREDIT", details["case"]["proposed_action"])

    def test_04_hitl_reallocation_approval_settles_database(self):
        """Verify manual Gate 1 approval triggers budget offsets in SQLite and resolves the case."""
        case_id = asyncio.run(
            self.orchestrator.initiate_pmo_pipeline(201, "PROJECT_RISK")
        )
        
        # Approve reallocation
        asyncio.run(
            self.orchestrator.process_reallocation_gate(case_id, "APPROVED", "Approved by ePMO Director.")
        )
        
        # Verify SQLite DB has settled spent costs and marked RAG status green
        proj = database.get_project_details(201)
        self.assertEqual(proj["spent"], 950000.0)  # Overrun of $200k offset
        self.assertEqual(proj["rag_status"], "GREEN")
        
        details = database.get_pmo_case_details(case_id)
        self.assertEqual(details["case"]["status"], "COMPLETED")

    def test_05_ppm_bridge_sync_and_mcp_schemas(self):
        """Verify the PPM Bridge and MCP tool schemas work seamlessly."""
        from services.ppm_bridge import PPMEnterpriseBridge
        bridge = PPMEnterpriseBridge()
        
        # Test registered PPM systems
        systems = bridge.get_connected_systems()
        self.assertIn("planview", systems)
        self.assertIn("jira_align", systems)
        self.assertIn("clarity", systems)
        
        # Test Sync Trigger increments sync counters
        initial_count = systems["planview"]["sync_count"]
        res = bridge.trigger_system_sync("planview")
        self.assertTrue(res["success"])
        self.assertEqual(res["system"]["sync_count"], initial_count + 1)
        
        # Test MCP Tool Schemas
        tools = bridge.get_mcp_tools_schema()
        self.assertEqual(len(tools), 3)
        self.assertEqual(tools[0]["name"], "get_ppm_project_metrics")
        
        # Test MCP Tool execution
        tool_res = bridge.execute_mcp_tool("sync_contingency_reallocation", {"project_id": 201, "amount": 150000.0})
        self.assertEqual(tool_res["status"], "success")
        self.assertIn("Successfully posted reallocation", tool_res["message"])

if __name__ == "__main__":
    unittest.main()
