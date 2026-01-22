import frappe
import json

def inspect_errors():
    errors = frappe.get_all("Error Log", limit=5, order_by="creation desc", fields=["error", "method", "creation"])
    print("Recent Errors:")
    for e in errors:
        print(f"[{e.creation}] {e.method}: {e.error[:200]}") # Truncate error
        
inspect_errors()
