import frappe
import json

def cleanup_reports():
    workspace_name = "Ken42 Budgeting"
    report_name = "Budget vs Actuals"
    chart_name = "Budget vs Actuals Chart"
    
    # 1. Update Workspace
    if frappe.db.exists("Workspace", workspace_name):
        ws = frappe.get_doc("Workspace", workspace_name)
        
        # Remove Shortcut
        if ws.shortcuts:
            original_len = len(ws.shortcuts)
            ws.shortcuts = [s for s in ws.shortcuts if s.label != "Budget vs Actuals Report"]
            if len(ws.shortcuts) < original_len:
                print("Removed Shortcut: Budget vs Actuals Report")
                
        # Remove Chart Reference
        if ws.charts:
            original_len = len(ws.charts)
            ws.charts = [c for c in ws.charts if c.chart_name != chart_name]
            if len(ws.charts) < original_len:
                print(f"Removed Chart Ref: {chart_name}")
                
        # Remove from Content JSON
        if ws.content:
            content = json.loads(ws.content)
            new_content = []
            for item in content:
                # Filter out chart blocks
                if item.get("type") == "chart" and item.get("data", {}).get("chart_name") == chart_name:
                    continue
                # Filter out shortcut blocks for the report
                if item.get("type") == "shortcut" and item.get("data", {}).get("shortcut_name") == "Budget vs Actuals Report":
                    continue
                new_content.append(item)
            
            ws.content = json.dumps(new_content)
            
        ws.save(ignore_permissions=True)
        print("Workspace Updated")

    # 2. Delete Dashboard Chart
    if frappe.db.exists("Dashboard Chart", chart_name):
        frappe.delete_doc("Dashboard Chart", chart_name, ignore_permissions=True)
        print(f"Deleted Dashboard Chart: {chart_name}")

    # 3. Delete Report
    if frappe.db.exists("Report", report_name):
        frappe.delete_doc("Report", report_name, ignore_permissions=True)
        print(f"Deleted Report: {report_name}")
        
cleanup_reports()
