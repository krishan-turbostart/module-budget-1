import frappe
import json

def fix_chart():
    chart_name = "Budget vs Actuals Chart"
    if frappe.db.exists("Dashboard Chart", chart_name):
        doc = frappe.get_doc("Dashboard Chart", chart_name)
        print(f"Current Filters: {doc.filters_json}")
        print(f"Current Y-Axis: {doc.y_axis}")
        
        # Force Update
        doc.chart_type = "Report"
        doc.report_name = "Budget vs Actuals"
        doc.type = "Bar"
        doc.x_field = "category"
        
        # Re-define Y-Axis child table
        doc.y_axis = []
        doc.append("y_axis", {"y_field": "budget_amount", "color": "#7575ff", "label": "Budget"})
        doc.append("y_axis", {"y_field": "actual_amount", "color": "#ff7575", "label": "Actuals"})
        
        doc.filters_json = json.dumps({
            "budget_cycle": "University Main-2026-27",
            "academic_unit": "UNIV-MAIN"
        })
        
        doc.save(ignore_permissions=True)
        print("Updated Dashboard Chart Config")
        
        # Verify
        print(f"New Y-Axis len: {len(doc.y_axis)}")

fix_chart()
