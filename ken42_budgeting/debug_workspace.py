import frappe
import json

def debug_workspace():
    if frappe.db.exists("Workspace", "Build"):
        content = frappe.db.get_value("Workspace", "Build", "content")
        print("\n--- Build Content (Full) ---")
        try:
            parsed = json.loads(content)
            print(json.dumps(parsed, indent=2))
        except:
            print(content)

if __name__ == "__main__":
    debug_workspace()
