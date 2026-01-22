import frappe
from ken42_budgeting.api import push_actuals_data
from ken42_budgeting.report.budget_vs_actuals.budget_vs_actuals import execute as exec_report

def verify_phase2():
    print("--- Starting Phase 2 Verification ---")
    
    # Setup
    cycle = "University Main-2026-27"
    unit = "SCI01"
    
    # Ensure cycle/unit exists (should be there from previous)
    
    # 1. Test Budget Controls
    print("\n[Test 1] Budget Controls")
    # Set Ceiling
    ceiling_name = frappe.db.get_value("Budget Ceiling", {"budget_cycle": cycle, "academic_unit": unit}, "name")
    if not ceiling_name:
        c = frappe.get_doc({
            "doctype": "Budget Ceiling",
            "budget_cycle": cycle,
            "academic_unit": unit,
            "total_allocated_limit": 50000 
        })
        c.insert()
        print(f"Created Ceiling: 50,000 for {unit}")
    
    # Try creating a version with 60,000
    try:
        bv = frappe.new_doc("Budget Version")
        bv.budget_cycle = cycle
        bv.version_name = "To Fail"
        bv.owned_by_unit = unit
        bv.append("line_items", {
            "academic_unit": unit,
            "category": "Equipment",
            "period": "Yearly",
            "amount": 60000
        })
        bv.insert()
        # Trigger validation (usually on submit or save if logic is in validate)
        # My hook is on 'validate', so insert should trigger it? 
        # Wait, insert calls validate.
        print("!! FAILURE: Created Budget Version exceeding limit without error.")
    except Exception as e:
        print(f"SUCCESS: Caught expected error: {e}")

    # 2. Test Budget Actuals API
    print("\n[Test 2] Push Actuals API")
    data = [
        {
            "academic_unit": unit,
            "budget_cycle": cycle,
            "category": "Equipment",
            "date": "2026-05-15",
            "amount": 15000,
            "description": "Lab Microscopes",
            "reference_id": "INV-2026-001"
        }
    ]
    resp = push_actuals_data(data)
    print(f"API Response: {resp}")
    
    # Verify record
    if frappe.db.exists("Budget Actuals", {"reference_id": "INV-2026-001"}):
        print("SUCCESS: Budget Actuals record created.")
    else:
        print("!! FAILURE: Budget Actuals record NOT found.")

    # 3. Test Report
    print("\n[Test 3] Budget vs Actuals Report")
    # Need an approved budget first to compare against
    # Let's check if we have one or create a small valid one
    # We need to stay under 50k ceiling.
    
    # Check if any approved exists
    approved_exist = frappe.db.count("Budget Version", {"budget_cycle": cycle, "owned_by_unit": unit, "workflow_state": "Approved"})
    if not approved_exist:
        # Create one
        bv = frappe.new_doc("Budget Version")
        bv.budget_cycle = cycle
        bv.version_name = "Approved V1"
        bv.owned_by_unit = unit
        bv.workflow_state = "Draft"
        bv.append("line_items", {
            "academic_unit": unit,
            "category": "Equipment",
            "period": "Yearly",
            "amount": 40000
        })
        bv.insert()
        # Force update status to 'Approved' to bypass workflow rules for test
        frappe.db.set_value("Budget Version", bv.name, "workflow_state", "Approved")
        frappe.db.commit()
        print("Created Approved Budget Version (40k)")
    
    # Run Report
    filters = {"budget_cycle": cycle, "academic_unit": unit}
    columns, data = exec_report(filters)
    print("Report Data:")
    import json
    print(json.dumps(data, indent=2))
    
    # Check values
    # Hardware/Equipment -> Budget: 40k, Actual: 15k, Variance: 25k
    
    print("\n--- Verification Complete ---")

verify_phase2()
