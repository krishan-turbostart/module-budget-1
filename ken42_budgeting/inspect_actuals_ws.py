import frappe
import json

def inspect_config():
    # 1. Budget Actuals Config
    if frappe.db.exists("DocType", "Budget Actuals"):
        doc = frappe.get_meta("Budget Actuals")
        print(f"Budget Actuals Autoname: {doc.autoname}")
        print("Fields:")
        for f in doc.fields:
            if f.reqd:
                print(f" - {f.fieldname} (Reqd)")
                
    # 2. Workspace Config
    ws = frappe.get_doc("Workspace", "Ken42 Budgeting")
    print("\nWorkspace Configuration:")
    # Check shortcuts
    for s in ws.shortcuts:
        print(f" - Shortcut: {s.label} ({s.type} -> {s.link_to})")
    # Check charts
    for c in ws.charts:
        print(f" - Chart: {c.label}")

inspect_config()
