let portfolio = { projects: [], vendors: [], finops: {} };
let activeProjectId = 201;
let activeVendorId = 301;
let activeCaseId = null;

// Initial Load
document.addEventListener("DOMContentLoaded", () => {
    loadPortfolio();
    loadCases();
    loadPPMSystems();
    
    // Periodically poll database states every 2 seconds
    setInterval(() => {
        loadPortfolio();
        loadCases();
        loadPPMSystems();
        if (activeCaseId) {
            pollActiveCase();
        }
    }, 2000);
});

// Load Projects, Vendors, and FinOps metrics
async function loadPortfolio() {
    try {
        const res = await fetch("/api/portfolio");
        portfolio = await res.json();
        
        // Populate Metric Widgets
        document.getElementById("metric-projects").innerText = portfolio.projects.length;
        document.getElementById("metric-vendors").innerText = portfolio.vendors.length;
        document.getElementById("metric-burn").innerText = `$${portfolio.finops.total_cost.toFixed(2)}`;
        
        // Calculate dynamic SLA compliance rating
        let totalSlas = 0;
        let violations = 0;
        portfolio.vendors.forEach(v => {
            v.slas.forEach(s => {
                totalSlas++;
                if (s.violations > 0) violations++;
            });
        });
        const compliancePct = totalSlas > 0 ? ((totalSlas - violations) / totalSlas) * 100 : 100;
        document.getElementById("metric-sla").innerText = `${compliancePct.toFixed(1)}%`;
        
        // Populate Token FinOps values
        document.getElementById("finops-tpt").innerText = portfolio.finops.tpt_ratio.toFixed(3);
        document.getElementById("finops-tokens").innerText = portfolio.finops.total_tokens.toLocaleString();
        
        // Build Provider Eval Rows
        const tbodyEval = document.getElementById("provider-eval-rows");
        tbodyEval.innerHTML = "";
        Object.entries(portfolio.finops.model_pricing).forEach(([key, val]) => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td><strong>${val.name}</strong></td>
                <td>$${val.input_rate.toFixed(3)}</td>
                <td>$${val.output_rate.toFixed(2)}</td>
                <td><span class="pill">${val.accuracy}</span></td>
                <td>${val.latency}</td>
            `;
            tbodyEval.appendChild(tr);
        });

        // Build Project Registry List (RAG Grid)
        const projDiv = document.getElementById("project-list");
        projDiv.innerHTML = "";
        portfolio.projects.forEach(p => {
            const isAct = p.id === activeProjectId ? "active" : "";
            const div = document.createElement("div");
            div.className = `project-item ${isAct}`;
            div.onclick = () => selectProject(p.id);
            
            const spent_pct = (p.spent / p.budget) * 100;
            
            // Trigger trigger event btn overlay only for non-green projects
            const triggerBtnHtml = p.rag_status !== "GREEN" 
                ? `<div class="alert-trigger-box">
                     <button class="trigger-risk-btn" onclick="event.stopPropagation(); triggerPMOEvent(${p.id}, 'PROJECT_RISK')">⚠️ Trigger Swarm</button>
                   </div>` 
                : "";
                
            div.innerHTML = `
                <div class="project-meta">
                    <span class="project-name">${p.name}</span>
                    <span class="rag-badge ${p.rag_status}">${p.rag_status}</span>
                </div>
                <div class="project-details-mini">
                    <span>Spent: $${p.spent.toLocaleString()} / $${p.budget.toLocaleString()}</span>
                    <span>Progress: ${p.progress_pct}%</span>
                </div>
                <div class="progress-container">
                    <div class="progress-bar" style="width: ${p.progress_pct}%"></div>
                </div>
                ${triggerBtnHtml}
            `;
            projDiv.appendChild(div);
        });

        // Build Vendor Agreement SLA Grid
        const vendDiv = document.getElementById("vendor-list");
        vendDiv.innerHTML = "";
        portfolio.vendors.forEach(v => {
            const isAct = v.id === activeVendorId ? "active" : "";
            const div = document.createElement("div");
            div.className = `vendor-item ${isAct}`;
            div.onclick = () => selectVendor(v.id);
            
            let slaRows = "";
            let breached = false;
            v.slas.forEach(s => {
                const color = s.violations > 0 ? "var(--accent-red)" : "var(--accent-green)";
                if (s.violations > 0) breached = true;
                slaRows += `
                    <div class="sla-meter-item">
                        <span>${s.metric_name} (${s.threshold})</span>
                        <span style="color: ${color}; font-weight: 600">${s.current_value} (${s.violations} Violations)</span>
                    </div>
                `;
            });
            
            const triggerSlaBtnHtml = breached 
                ? `<div class="alert-trigger-box" style="margin-top: 0.6rem">
                     <button class="trigger-risk-btn" style="background: var(--accent-purple)" onclick="event.stopPropagation(); triggerPMOEvent(${v.id}, 'VENDOR_SLA')">🛡️ Audit SLA Penalty</button>
                   </div>` 
                : "";

            div.innerHTML = `
                <div class="project-meta">
                    <span class="project-name" style="font-size: 0.8rem">${v.name} (${v.service_type})</span>
                    <span class="pill" style="font-weight: 600">Score: ${v.performance_score}/100</span>
                </div>
                <div class="project-details-mini">
                    <span>Contract Value: $${v.contract_value.toLocaleString()}</span>
                    <span>Ends: ${v.contract_end_date}</span>
                </div>
                <div class="sla-meter-row">
                    ${slaRows}
                </div>
                ${triggerSlaBtnHtml}
            `;
            vendDiv.appendChild(div);
        });

    } catch (err) {
        console.error("Error loading portfolio summary:", err);
    }
}

// Selection handlers
function selectProject(id) {
    activeProjectId = id;
    document.querySelectorAll(".project-item").forEach((item, idx) => {
        item.classList.toggle("active", portfolio.projects[idx].id === id);
    });
}

function selectVendor(id) {
    activeVendorId = id;
    document.querySelectorAll(".vendor-item").forEach((item, idx) => {
        item.classList.toggle("active", portfolio.vendors[idx].id === id);
    });
}

// Load Intervention logs
async function loadCases() {
    try {
        const res = await fetch("/api/cases");
        const cases = await res.json();
        
        const tbody = document.getElementById("history-rows");
        tbody.innerHTML = "";
        
        if (cases.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--text-muted)">No historic intervention cases logged.</td></tr>`;
            return;
        }
        
        cases.forEach(item => {
            const tr = document.createElement("tr");
            tr.style.cursor = "pointer";
            tr.onclick = () => {
                activeCaseId = item.id;
                pollActiveCase();
            };
            
            const isAct = item.id === activeCaseId ? "background: rgba(255,255,255,0.02)" : "";
            tr.setAttribute("style", isAct);
            
            const classStatus = item.status === "COMPLETED" ? "success" : (item.status.startsWith("PENDING") ? "danger" : "status-pill");
            
            tr.innerHTML = `
                <td>#${item.id}</td>
                <td><strong>${item.title}</strong></td>
                <td><span class="pill">${item.type}</span></td>
                <td>$${item.actual_cost.toFixed(5)}</td>
                <td><span class="pill ${classStatus}">${item.status}</span></td>
                <td>${new Date(item.created_at).toLocaleTimeString()}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        console.error("Error loading PMO cases:", err);
    }
}

// Trigger Simulated Risk alert
async function triggerPMOEvent(targetId, type) {
    try {
        const res = await fetch("/api/trigger", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                target_id: targetId,
                event_type: type
            })
        });
        
        // Instantly poll history to bind selected case
        setTimeout(async () => {
            const histRes = await fetch("/api/cases");
            const cases = await histRes.json();
            if (cases.length > 0) {
                activeCaseId = cases[0].id;
                pollActiveCase();
            }
        }, 300);
    } catch (err) {
        console.error("Error triggering event:", err);
    }
}

// Poll Active case traces
async function pollActiveCase() {
    if (!activeCaseId) return;
    
    try {
        const res = await fetch(`/api/case/${activeCaseId}`);
        if (res.status === 404) {
            activeCaseId = null;
            return;
        }
        const data = await res.json();
        const case_obj = data.case;
        const traces = data.traces;
        
        // Update Stepper steps
        updatePMOStepper(case_obj.status);
        
        // Render Console Trace streams
        const consoleDiv = document.getElementById("terminal-logs");
        consoleDiv.innerHTML = "";
        traces.forEach(t => {
            const timeStr = new Date(t.timestamp).toLocaleTimeString();
            const senderClass = t.sender.toLowerCase().replace(/ /g, "_");
            const div = document.createElement("div");
            div.className = `terminal-line ${senderClass}`;
            div.innerText = `[${timeStr}] [${t.sender}] ${t.message}`;
            consoleDiv.appendChild(div);
        });
        consoleDiv.scrollTop = consoleDiv.scrollHeight;
        
        // Fill Tab Proposals
        if (case_obj.proposed_action) {
            document.getElementById("tab-proposal").innerText = case_obj.proposed_action;
        } else {
            document.getElementById("tab-proposal").innerHTML = `<div class="empty-state">No proposed strategy generated yet. Ingesting active case stream...</div>`;
        }
        
        // Isolate active risk audit text from logs to tab-spec
        const riskMonitorTrace = traces.find(t => t.sender.startsWith("Risk Monitor") || t.sender.startsWith("Vendor Scorecard"));
        if (riskMonitorTrace) {
            document.getElementById("tab-spec").innerText = riskMonitorTrace.message;
        } else {
            document.getElementById("tab-spec").innerHTML = `<div class="empty-state">Compiling continuous telemetry analysis...</div>`;
        }
        
        // Show/Hide HITL Decision Box
        const hitlPanel = document.getElementById("hitl-panel");
        const hitlTitle = document.getElementById("hitl-title");
        
        if (case_obj.status === "PENDING_REALLOCATION_APPROVAL") {
            hitlPanel.classList.remove("hidden");
            hitlTitle.innerText = "🚦 Budget Reallocation Sign-Off Required (Gate 1)";
        } else if (case_obj.status === "PENDING_SLA_REMEDY_APPROVAL") {
            hitlPanel.classList.remove("hidden");
            hitlTitle.innerText = "🚦 Vendor SLA Penalty Notice Sign-Off (Gate 2)";
        } else {
            hitlPanel.classList.add("hidden");
        }
        
    } catch (err) {
        console.error("Error polling case details:", err);
    }
}

// Update UI progress stepper
function updatePMOStepper(status) {
    document.getElementById("active-status-pill").innerText = status;
    
    const steps = ["step-planning", "step-g1", "step-g2", "step-completed"];
    const lines = ["line-planning", "line-g1", "line-g2"];
    
    steps.forEach(s => document.getElementById(s).className = "step-item");
    lines.forEach(l => document.getElementById(l).className = "step-line");
    
    if (status === "PLANNING") {
        document.getElementById("step-planning").className = "step-item active";
    } else if (status === "PENDING_REALLOCATION_APPROVAL") {
        document.getElementById("step-planning").className = "step-item completed";
        document.getElementById("line-planning").className = "step-line completed";
        document.getElementById("step-g1").className = "step-item active";
    } else if (status === "PENDING_SLA_REMEDY_APPROVAL") {
        document.getElementById("step-planning").className = "step-item completed";
        document.getElementById("line-planning").className = "step-line completed";
        document.getElementById("step-g1").className = "step-item completed";
        document.getElementById("line-g1").className = "step-line completed";
        document.getElementById("step-g2").className = "step-item active";
    } else if (status === "COMPLETED") {
        document.getElementById("step-planning").className = "step-item completed";
        document.getElementById("line-planning").className = "step-line completed";
        document.getElementById("step-g1").className = "step-item completed";
        document.getElementById("line-g1").className = "step-line completed";
        document.getElementById("step-g2").className = "step-item completed";
        document.getElementById("line-g2").className = "step-line completed";
        document.getElementById("step-completed").className = "step-item completed";
    }
}

// Switch tabs inside asset inspector
function switchTab(tabId) {
    document.querySelectorAll(".tab-btn").forEach(btn => btn.classList.remove("active"));
    document.querySelectorAll(".tab-pane").forEach(pane => pane.classList.remove("active"));
    
    if (tabId === "tab-spec") {
        document.getElementById("tab-btn-spec").classList.add("active");
        document.getElementById("tab-spec").classList.add("active");
    } else if (tabId === "tab-proposal") {
        document.getElementById("tab-btn-proposal").classList.add("active");
        document.getElementById("tab-proposal").classList.add("active");
    }
}

// Submit PMO Human-in-the-Loop Override
async function submitPMOHITL(decision) {
    if (!activeCaseId) return;
    
    const comments = document.getElementById("hitl-feedback").value;
    
    try {
        const res = await fetch("/api/gate/decision", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                case_id: activeCaseId,
                decision: decision,
                comments: comments
            })
        });
        
        document.getElementById("hitl-feedback").value = "";
        document.getElementById("hitl-panel").classList.add("hidden");
        
        // Instantly reload portfolio registers to display adjustments
        setTimeout(() => {
            loadPortfolio();
            loadCases();
        }, 500);
        
    } catch (err) {
        console.error("Error submitting manual decision:", err);
    }
}

async function loadPPMSystems() {
    try {
        const res = await fetch("/api/ppm/systems");
        const systems = await res.json();
        
        const listDiv = document.getElementById("ppm-systems-list");
        listDiv.innerHTML = "";
        
        Object.entries(systems).forEach(([id, sys]) => {
            const div = document.createElement("div");
            div.className = "ppm-system-item";
            div.setAttribute("style", "margin-bottom: 0.85rem; border-bottom: 1px solid rgba(255,255,255,0.03); padding-bottom: 0.6rem;");
            
            let entityTags = "";
            sys.synced_entities.forEach(ent => {
                entityTags += `<span class="pill" style="font-size: 0.6rem; margin-right: 0.3rem; margin-top: 0.2rem; display: inline-block;">${ent}</span>`;
            });
            
            div.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.3rem;">
                    <div>
                        <span style="font-size: 0.8rem; font-weight: 600; color: var(--text-primary)">${sys.name}</span>
                        <div style="font-size: 0.65rem; color: var(--text-muted)">Syncs: ${sys.sync_count} | Last: ${sys.last_sync}</div>
                    </div>
                    <button class="trigger-risk-btn" style="background: var(--primary); font-size: 0.6rem; padding: 0.2rem 0.5rem" onclick="syncPPMSystem('${id}')">🔄 Sync</button>
                </div>
                <div style="display: flex; flex-wrap: wrap;">
                    ${entityTags}
                </div>
            `;
            listDiv.appendChild(div);
        });
    } catch (err) {
        console.error("Error loading PPM systems:", err);
    }
}

async function syncPPMSystem(id) {
    try {
        await fetch(`/api/ppm/sync/${id}`, { method: "POST" });
        loadPPMSystems();
    } catch (err) {
        console.error("Error syncing PPM system:", err);
    }
}
