import frappe
import random
from frappe.utils import add_days, today

def populate_dashboard_data():
    print("--- Populating Dashboard Data ---")
    
    cycle = "University Main-2026-27"
    
    # Categories
    categories = ["Lab Equipment", "Travel", "Research Grants", "Staff Training", "Events"]
    
    # Units
    units = ["SCI01", "ART01", "ENG01"]
    
    for unit in units:
        print(f"\nProcessing Unit: {unit}")
        
        # 1. Create/Update Approved Budget Version
        # Check if exists
        bv_name = f"{cycle}-Approved-{unit}" # Custom name for easy finding?
        # Naming rule is complex, so let's find or create by filters
        filters = {"budget_cycle": cycle, "owned_by_unit": unit, "workflow_state": "Approved"}
        bvs = frappe.get_all("Budget Version", filters=filters)
        
        if bvs:
            bv = frappe.get_doc("Budget Version", bvs[0].name)
            # Clear lines to reset data cleanliness
            bv.line_items = []
        else:
            bv = frappe.new_doc("Budget Version")
            bv.budget_cycle = cycle
            bv.owned_by_unit = unit
            bv.version_name = f"Approved Master - {unit}"
            bv.workflow_state = "Draft" # Start Draft
            
        total_budget = 0
        
        for cat in categories:
            # Random budget between 10k and 100k
            budget_amt = round(random.uniform(10000, 100000), 2)
            
            bv.append("line_items", {
                "academic_unit": unit,
                "category": cat,
                "period": "Yearly",
                "amount": budget_amt
            })
            total_budget += budget_amt
            
            # 2. Create Actuals (some underspend, some overspend)
            # Scenario: 
            # - Lab Equipment: Overspend
            # - Travel: Underspend
            # - Others: Random
            
            if cat == "Lab Equipment":
                actual_amt = budget_amt * 1.2 # Over
            elif cat == "Travel":
                actual_amt = budget_amt * 0.5 # Under
            else:
                actual_amt = budget_amt * random.uniform(0.8, 1.1)
            
            actual_amt = round(actual_amt, 2)
            
            # Create Actuals Record
            # Check if exists to avoid duplicates on re-run
            ref_id = f"ACT-{unit}-{cat[:3]}-001"
            if not frappe.db.exists("Budget Actuals", {"reference_id": ref_id}):
                ac = frappe.get_doc({
                    "doctype": "Budget Actuals",
                    "budget_cycle": cycle,
                    "academic_unit": unit,
                    "category": cat,
                    "posting_date": today(),
                    "amount": actual_amt,
                    "description": f" Expenses for {cat}",
                    "reference_id": ref_id
                })
                ac.insert()
                print(f"  > Created Actual: {cat} - {actual_amt}")
        
        # Ensure Ceiling exists and is high enough BEFORE saving
        ceiling_name = frappe.db.get_value("Budget Ceiling", {"budget_cycle": cycle, "academic_unit": unit}, "name")
        if ceiling_name:
            frappe.db.set_value("Budget Ceiling", ceiling_name, "total_allocated_limit", total_budget * 1.5)
        else:
            frappe.get_doc({
                "doctype": "Budget Ceiling", 
                "budget_cycle": cycle, 
                "academic_unit": unit, 
                "total_allocated_limit": total_budget * 1.5
            }).insert()
            
        # Save Budget
        bv.save(ignore_permissions=True)
        # Force Approve
        frappe.db.set_value("Budget Version", bv.name, "workflow_state", "Approved")
        print(f"  > Updated Approved Budget: Total {total_budget}")

    frappe.db.commit()
    print("\n--- Data Population Complete ---")

populate_dashboard_data()
