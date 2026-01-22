import frappe
from ken42_budgeting.api import push_budget_data

def test_budget_flow():
    frappe.set_user("Administrator")
    
    # 1. Setup Prerequisites
    cycle_name = "TEST-2026"
    if not frappe.db.exists("Budget Cycle", cycle_name):
        doc = frappe.get_doc({
            "doctype": "Budget Cycle",
            "institution": "Test Univ",
            "fiscal_year": "2026-27",
            "start_date": "2026-04-01",
            "end_date": "2027-03-31",
            "status": "Active"
        })
        doc.insert(ignore_permissions=True)
        cycle_name = doc.name
        print(f"Created/Found Budget Cycle: {cycle_name}")
    else:
        doc = frappe.get_doc("Budget Cycle", cycle_name)
        cycle_name = doc.name
        print(f"Found Budget Cycle: {cycle_name}")

    unit_name = "Test Dept"
    if not frappe.db.exists("Academic Unit", {"unit_name": unit_name}):
        doc = frappe.get_doc({
            "doctype": "Academic Unit",
            "unit_name": unit_name,
            "unit_code": "TD01",
            "unit_type": "Department"
        })
        doc.insert(ignore_permissions=True)
        unit_name = doc.name
        print(f"Created Academic Unit: {unit_name}")
    else:
        unit_name = frappe.db.get_value("Academic Unit", {"unit_name": unit_name}, "name")
        print(f"Found Academic Unit: {unit_name}")

    # 2. Call API
    payload = [
        {
            "academic_unit": unit_name,
            "category": "Office Supplies",
            "amount": 5000,
            "period": "Q1",
            "version_name": "Test V1"
        },
        {
            "academic_unit": unit_name,
            "category": "Travel",
            "amount": 12000,
            "period": "Q1",
            "version_name": "Test V1"
        }
    ]

    print("Pushing data...")
    response = push_budget_data(cycle_name, payload)
    print("Response:", response)

    # 3. Verify
    processed = response.get("processed_versions", [])
    if not processed:
        print("FAILED: No versions processed")
        return

    bv_name = processed[0]
    bv = frappe.get_doc("Budget Version", bv_name)
    
    print(f"Verifying Budget Version: {bv.name}")
    print(f"Items: {len(bv.line_items)}")
    
    found_supplies = False
    found_travel = False
    
    for item in bv.line_items:
        if item.category == "Office Supplies" and item.amount == 5000:
            found_supplies = True
        if item.category == "Travel" and item.amount == 12000:
            found_travel = True
            
    if found_supplies and found_travel:
        print("SUCCESS: Budget items created correctly.")
    else:
        print(f"FAILED: Items mismatch. Found: {[(i.category, i.amount) for i in bv.line_items]}")
