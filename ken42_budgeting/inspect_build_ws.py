import frappe
import json

def inspect_build_workspace():
    ws = frappe.get_doc("Workspace", "Build")
    print("Build Workspace Content:")
    if ws.content:
        content = json.loads(ws.content)
        print(json.dumps(content, indent=2))
        
inspect_build_workspace()
