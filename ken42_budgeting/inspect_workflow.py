import frappe

def inspect_workflow():
    wf_name = frappe.db.get_value("Workflow", {"document_type": "Budget Version", "is_active": 1}, "name")
    print(f"Active Workflow: {wf_name}")
    
    if wf_name:
        transitions = frappe.get_all("Workflow Transition", filters={"parent": wf_name}, fields=["state", "action", "next_state", "allowed"])
        for t in transitions:
            print(f"State: {t.state} -> Action: {t.action} -> Next: {t.next_state} (Allowed: {t.allowed})")

inspect_workflow()
