import sqlite3
import os
from datetime import datetime
from config import config

def get_db_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Projects Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            manager TEXT NOT NULL,
            budget REAL NOT NULL,
            spent REAL NOT NULL,
            progress_pct INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            rag_status TEXT NOT NULL
        )
    """)
    
    # 2. Project Milestones Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS project_milestones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            milestone_name TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
    """)
    
    # 3. Vendors Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendors (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            service_type TEXT NOT NULL,
            contract_value REAL NOT NULL,
            contract_end_date TEXT NOT NULL,
            performance_score INTEGER NOT NULL
        )
    """)
    
    # 4. Vendor SLAs Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendor_slas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor_id INTEGER NOT NULL,
            metric_name TEXT NOT NULL,
            threshold TEXT NOT NULL,
            current_value TEXT NOT NULL,
            violations INTEGER NOT NULL,
            FOREIGN KEY (vendor_id) REFERENCES vendors(id)
        )
    """)
    
    # 5. PMO Cases Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pmo_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            type TEXT NOT NULL,
            status TEXT NOT NULL,
            proposed_action TEXT,
            actual_cost REAL DEFAULT 0.0,
            tokens_consumed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)
    
    # 6. PMO Case Traces Table (Auditor Logging)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pmo_case_traces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id INTEGER NOT NULL,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (case_id) REFERENCES pmo_cases(id)
        )
    """)
    
    conn.commit()
    
    # Check if we need to seed
    cursor.execute("SELECT COUNT(*) FROM projects")
    if cursor.fetchone()[0] == 0:
        # Seed Projects
        cursor.execute("INSERT INTO projects VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                       (201, "Project Aurora: Core Banking Cloud Migration", "Sarah Jenkins", 1200000.0, 1150000.0, 75, "2025-01-10", "2026-09-30", "RED"))
        cursor.execute("INSERT INTO projects VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                       (202, "Project Stratos: Edge API Gateway", "Marcus Vance", 450000.0, 200000.0, 50, "2025-06-15", "2026-12-31", "GREEN"))
        cursor.execute("INSERT INTO projects VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                       (203, "Project Helios: Corporate Data Lakehouse", "Diana Prince", 800000.0, 650000.0, 80, "2025-03-01", "2026-06-30", "AMBER"))
        
        # Seed Milestones
        cursor.execute("INSERT INTO project_milestones (project_id, milestone_name, due_date, status) VALUES (?, ?, ?, ?)",
                       (201, "Security Audit Gate Review", "2026-06-15", "Delayed"))
        cursor.execute("INSERT INTO project_milestones (project_id, milestone_name, due_date, status) VALUES (?, ?, ?, ?)",
                       (201, "Multi-Region DB Failover Sync", "2026-08-01", "Pending"))
        cursor.execute("INSERT INTO project_milestones (project_id, milestone_name, due_date, status) VALUES (?, ?, ?, ?)",
                       (202, "OAuth2 & JWT Token Verification Core", "2026-01-30", "Completed"))
        cursor.execute("INSERT INTO project_milestones (project_id, milestone_name, due_date, status) VALUES (?, ?, ?, ?)",
                       (203, "Metadata Lineage Catalogs", "2026-05-10", "Completed"))
        
        # Seed Vendors
        cursor.execute("INSERT INTO vendors VALUES (?, ?, ?, ?, ?, ?)",
                       (301, "Apex Cloud Services", "Managed Kubernetes & Cloud Hosting", 350000.0, "2027-03-31", 68))
        cursor.execute("INSERT INTO vendors VALUES (?, ?, ?, ?, ?, ?)",
                       (302, "Global Sec Ops", "SOC Monitoring & Penetration Auditing", 120000.0, "2026-12-31", 94))
        
        # Seed SLAs
        cursor.execute("INSERT INTO vendor_slas (vendor_id, metric_name, threshold, current_value, violations) VALUES (?, ?, ?, ?, ?)",
                       (301, "API Pod Latency", "< 100ms", "320ms", 12))
        cursor.execute("INSERT INTO vendor_slas (vendor_id, metric_name, threshold, current_value, violations) VALUES (?, ?, ?, ?, ?)",
                       (301, "Nodes System Uptime", "> 99.9%", "98.4%", 3))
        cursor.execute("INSERT INTO vendor_slas (vendor_id, metric_name, threshold, current_value, violations) VALUES (?, ?, ?, ?, ?)",
                       (302, "Incident Triaging Handback", "< 15 mins", "8 mins", 0))
                       
        conn.commit()
    conn.close()

# Database Helper Functions
def get_pmo_portfolio_details():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Projects
    cursor.execute("SELECT * FROM projects")
    projects = [dict(row) for row in cursor.fetchall()]
    for p in projects:
        cursor.execute("SELECT * FROM project_milestones WHERE project_id = ?", (p["id"],))
        p["milestones"] = [dict(row) for row in cursor.fetchall()]
        
    # Vendors
    cursor.execute("SELECT * FROM vendors")
    vendors = [dict(row) for row in cursor.fetchall()]
    for v in vendors:
        cursor.execute("SELECT * FROM vendor_slas WHERE vendor_id = ?", (v["id"],))
        v["slas"] = [dict(row) for row in cursor.fetchall()]
        
    conn.close()
    return {"projects": projects, "vendors": vendors}

def get_project_details(project_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    project_row = cursor.fetchone()
    if not project_row:
        conn.close()
        return None
    project = dict(project_row)
    cursor.execute("SELECT * FROM project_milestones WHERE project_id = ?", (project_id,))
    project["milestones"] = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return project

def get_vendor_details(vendor_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vendors WHERE id = ?", (vendor_id,))
    vendor_row = cursor.fetchone()
    if not vendor_row:
        conn.close()
        return None
    vendor = dict(vendor_row)
    cursor.execute("SELECT * FROM vendor_slas WHERE vendor_id = ?", (vendor_id,))
    vendor["slas"] = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return vendor

def get_all_pmo_cases():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pmo_cases ORDER BY id DESC")
    cases = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return cases

def get_pmo_case_details(case_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pmo_cases WHERE id = ?", (case_id,))
    case_row = cursor.fetchone()
    if not case_row:
        conn.close()
        return None
    case = dict(case_row)
    cursor.execute("SELECT * FROM pmo_case_traces WHERE case_id = ? ORDER BY id ASC", (case_id,))
    traces = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {"case": case, "traces": traces}

def create_pmo_case(title: str, description: str, case_type: str, initial_status: str = "PLANNING"):
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO pmo_cases (title, description, type, status, created_at) VALUES (?, ?, ?, ?, ?)",
        (title, description, case_type, initial_status, created_at)
    )
    case_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return case_id

def log_case_trace(case_id: int, sender: str, message: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO pmo_case_traces (case_id, sender, message, timestamp) VALUES (?, ?, ?, ?)",
        (case_id, sender, message, timestamp)
    )
    conn.commit()
    conn.close()

def update_case_status_and_proposal(case_id: int, status: str, proposed_action: str = None, add_tokens: int = 0, add_cost: float = 0.0):
    conn = get_db_connection()
    cursor = conn.cursor()
    if proposed_action is not None:
        cursor.execute(
            "UPDATE pmo_cases SET status = ?, proposed_action = ?, tokens_consumed = tokens_consumed + ?, actual_cost = actual_cost + ? WHERE id = ?",
            (status, proposed_action, add_tokens, add_cost, case_id)
        )
    else:
        cursor.execute(
            "UPDATE pmo_cases SET status = ?, tokens_consumed = tokens_consumed + ?, actual_cost = actual_cost + ? WHERE id = ?",
            (status, add_tokens, add_cost, case_id)
        )
    conn.commit()
    conn.close()

# FinOps mutations
def apply_budget_reallocation_db(project_id: int, amount: float):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Subtract from target project spend (reducing outstanding burn) or inject budget reserves
    cursor.execute("UPDATE projects SET spent = spent - ? WHERE id = ?", (amount, project_id))
    # Update RAG status if progress/spent levels are corrected
    cursor.execute("SELECT spent, budget FROM projects WHERE id = ?", (project_id,))
    row = cursor.fetchone()
    if row:
        spent, budget = row
        pct_used = spent / budget
        if pct_used <= 0.85:
            cursor.execute("UPDATE projects SET rag_status = 'GREEN' WHERE id = ?", (project_id,))
        elif pct_used <= 0.98:
            cursor.execute("UPDATE projects SET rag_status = 'AMBER' WHERE id = ?", (project_id,))
    conn.commit()
    conn.close()

def apply_vendor_sla_penalty_db(vendor_id: int, credit_amount: float):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Deduct contract value representing penalty invoice reduction credit
    cursor.execute("UPDATE vendors SET contract_value = contract_value - ? WHERE id = ?", (credit_amount, vendor_id))
    # Reset SLA violations representing that the current breach has been settled/remedied
    cursor.execute("UPDATE vendor_slas SET violations = 0 WHERE vendor_id = ?", (vendor_id,))
    conn.commit()
    conn.close()
