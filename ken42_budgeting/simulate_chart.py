import frappe
from frappe.desk.query_report import run

def simulate_chart_fetch():
    report_name = "Budget vs Actuals"
    filters = {
        "budget_cycle": "University Main-2026-27",
        "academic_unit": "UNIV-MAIN"
    }
    
    print(f"Fetching Report: {report_name} with Filters: {filters}")
    try:
        res = run(report_name, filters)
        print("Result Keys:", res.keys())
        if "result" in res:
             print(f"Data Rows: {len(res['result'])}")
             if res['result']:
                 print("Sample Row:", res['result'][0])
             else:
                 print("Result is empty list.")
    except Exception as e:
        print(f"Error fetching report: {e}")
        frappe.log_error(f"Chart Fetch Error: {e}")

simulate_chart_fetch()
