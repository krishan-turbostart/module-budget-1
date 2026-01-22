import frappe
from ken42_budgeting.report.budget_vs_actuals.budget_vs_actuals import execute

def verify_university_report():
    # Filter by University Main - should trigger descendant logic
    filters = {
        "budget_cycle": "University Main-2026-27",
        "academic_unit": "UNIV-MAIN"
    }
    
    print(f"Running Report with filters: {filters}")
    columns, data = execute(filters)
    
    total_budget = sum([row["budget_amount"] for row in data])
    total_actual = sum([row["actual_amount"] for row in data])
    
    print(f"Rows: {len(data)}")
    print(f"Total Budget (Consolidated): {total_budget}")
    print(f"Total Actual (Consolidated): {total_actual}")
    
    if total_budget > 900000: # We populated ~1M
        print("SUCCESS: Consolidated Budget seems correct.")
    else:
        print(f"FAILURE: Budget too low ({total_budget}). Hierarchy logic might have failed.")
        
    print("Sample Data:")
    if data:
        print(data[0])

verify_university_report()
