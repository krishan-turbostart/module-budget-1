import frappe
from ken42_budgeting.api import push_budget_data
import random

def populate_data():
    frappe.set_user("Administrator")
    
    # 1. Budget Cycle
    cycle_name = "Univ-2026-27"
    if not frappe.db.exists("Budget Cycle", cycle_name):
        doc = frappe.get_doc({
            "doctype": "Budget Cycle",
            "institution": "University Main",
            "fiscal_year": "2026-27",
            "start_date": "2026-04-01",
            "end_date": "2027-03-31",
            "status": "Active"
        })
        doc.insert(ignore_permissions=True)
        cycle_name = doc.name # Likely "University Main-2026-27"
        print(f"Created Cycle: {cycle_name}")
    else:
        # Fetch real name
        filters = {"institution": "University Main", "fiscal_year": "2026-27"}
        cycle_name = frappe.db.get_value("Budget Cycle", filters, "name") or cycle_name
        print(f"Using Cycle: {cycle_name}")

    # 2. Departments
    depts = ["Science Dept", "Arts Dept", "Engineering Dept"]
    categories = ["Lab Equipment", "Travel", "Office Supplies", "Software Licenses", "Research Grants"]
    
    for d in depts:
        if not frappe.db.exists("Academic Unit", {"unit_name": d}):
            doc = frappe.get_doc({
                "doctype": "Academic Unit",
                "unit_name": d,
                "unit_code": d[:3].upper() + "01",
                "unit_type": "Department"
            })
            doc.insert(ignore_permissions=True)
            unit_name = doc.name
        else:
            unit_name = frappe.db.get_value("Academic Unit", {"unit_name": d}, "name")
        
        # 3. Push Budget Data
        payload = []
        for cat in categories:
            payload.append({
                "academic_unit": unit_name,
                "category": cat,
                "amount": random.randint(1000, 50000),
                "period": "Q1",
                "version_name": "Draft V1"
            })
            
        print(f"Pushing data for {unit_name}...")
        push_budget_data(cycle_name, payload)

    frappe.db.commit()
    print("Data population complete.")

def run():
    try:
        populate_data()
    except Exception as e:
        print(f"Error: {e}")
        frappe.log_error(str(e))

