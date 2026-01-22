import frappe
from ken42_budgeting.report.budget_vs_actuals.budget_vs_actuals import execute

def debug_report():
    # Filter used by Chart
    filters = {
        "budget_cycle": "University Main-2026-27"
    }
    
    print(f"Running Report with filters: {filters}")
    columns, data = execute(filters)
    
    print(f"Columns: {len(columns)}")
    print(f"Rows: {len(data)}")
    
    if data:
        print(data[0])
    else:
        print("NO DATA RETURNED")

debug_report()
