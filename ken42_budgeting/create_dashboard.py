import frappe
import json

def create_dashboard():
    # 1. Create Dashboard Chart
    chart_name = "Budget vs Actuals Chart"
    if not frappe.db.exists("Dashboard Chart", chart_name):
        doc = frappe.get_doc({
            "doctype": "Dashboard Chart",
            "chart_name": chart_name,
            "chart_type": "Report",
            "report_name": "Budget vs Actuals",
            "type": "Bar",
            "x_field": "category", 
            "y_axis": [
                {"y_field": "budget_amount", "color": "#7575ff"},
                {"y_field": "actual_amount", "color": "#ff7575"}
            ],
            "module": "Ken42 Budgeting",
            "is_public": 1,
            "filters_json": json.dumps({
                "budget_cycle": "University Main-2026-27",
                "academic_unit": "UNIV-MAIN"
            })
        })
        doc.insert(ignore_permissions=True)
        print(f"Created Chart: {chart_name}")
    else:
        print(f"Chart {chart_name} already exists")

    # 2. Update Workspace
    workspace_name = "Ken42 Budgeting"
    if frappe.db.exists("Workspace", workspace_name):
        ws = frappe.get_doc("Workspace", workspace_name)
        
        # Add Shortcut to Report (Links Table)
        shorts = ws.shortcuts or []
        curr_labels = [s.label for s in shorts]
        if "Budget vs Actuals Report" not in curr_labels:
            ws.append("shortcuts", {
                "label": "Budget vs Actuals Report",
                "type": "Report",
                "link_to": "Budget vs Actuals",
                "color": "Green"
            })
            
        if "Add Budget Actuals" not in curr_labels:
            ws.append("shortcuts", {
                "label": "Add Budget Actuals",
                "type": "DocType",
                "link_to": "Budget Actuals",
                "color": "Blue"
            })

        # Add Chart (Charts Table)
        charts = ws.charts or []
        curr_charts = [c.label for c in charts]
        if chart_name not in curr_charts:
             ws.append("charts", {
                 "label": chart_name,
                 "chart_name": chart_name,
                 "color": "Grey"
             })
        
        # Update Content JSON (Layout)
        if ws.content:
            content = json.loads(ws.content)
        else:
            content = []
            
        # Check if chart block exists
        has_chart = any(item.get("data", {}).get("chart_name") == chart_name for item in content)
        
        if not has_chart:
            # Add Chart Block at the TOP (will be pushed down by shortcuts)
            content.insert(0, {
                "type": "chart",
                "data": {
                    "chart_name": chart_name,
                    "col": 12
                },
                "id": frappe.utils.random_string(10)
            })
            
        # Add Header & Shortcuts at the very top
        shortcuts_to_add = ["Add Budget Actuals", "Budget vs Actuals Report"]
        
        # Check existing shortcuts in content
        existing_shortcuts = [item.get("data", {}).get("shortcut_name") for item in content if item.get("type") == "shortcut"]
        
        for idx, label in enumerate(shortcuts_to_add):
            if label not in existing_shortcuts:
                # Add Spacer if first item
                if idx == 0 and content and content[0].get("type") != "header":
                     content.insert(0, {"type": "spacer", "data": {"col": 12}, "id": frappe.utils.random_string(10)})
                
                content.insert(0, {
                    "type": "shortcut",
                    "data": {
                        "shortcut_name": label,
                        "col": 3
                    },
                    "id": frappe.utils.random_string(10)
                })
        
        # Add Header if missing
        has_header = any("Actions" in item.get("data", {}).get("text", "") for item in content if item.get("type") == "header")
        if not has_header:
             content.insert(0, {
                 "type": "header", 
                 "data": {"text": "<b>Actions</b>", "col": 12}, 
                 "id": frappe.utils.random_string(10)
             })

        ws.content = json.dumps(content)
        ws.save(ignore_permissions=True)
        print(f"Updated Workspace: {workspace_name}")

create_dashboard()
