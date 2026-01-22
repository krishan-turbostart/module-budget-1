import frappe
import json

def create_workspace():
    # Define Layout (Content JSON)
    content = [
        {
            "type": "card",
            "data": {"card_name": "Budget Documents", "col": 4},
            "id": frappe.generate_hash(length=10)
        },
        {
            "type": "card",
            "data": {"card_name": "Master Data", "col": 4},
            "id": frappe.generate_hash(length=10)
        }
    ]

    # Define Links (Child Table)
    links = [
        {"type": "Card Break", "label": "Budget Documents"},
        {"type": "Link", "label": "Budget Cycle", "link_type": "DocType", "link_to": "Budget Cycle"},
        {"type": "Link", "label": "Budget Version", "link_type": "DocType", "link_to": "Budget Version"},
        {"type": "Card Break", "label": "Master Data"},
        {"type": "Link", "label": "Academic Unit", "link_type": "DocType", "link_to": "Academic Unit"},
        {"type": "Link", "label": "Budget Line Item", "link_type": "DocType", "link_to": "Budget Line Item"},
    ]

    workspace_name = "Ken42 Budgeting"
    
    if frappe.db.exists("Workspace", workspace_name):
        doc = frappe.get_doc("Workspace", workspace_name)
        doc.content = json.dumps(content)
        doc.links = [] # Clear existing
        for link in links:
            doc.append("links", link)
        doc.save(ignore_permissions=True)
        print(f"Updated Workspace: {workspace_name}")
        return

    doc = frappe.get_doc({
        "doctype": "Workspace",
        "label": workspace_name,
        "name": workspace_name,
        "module": "Ken42 Budgeting",
        "public": 1,
        "content": json.dumps(content),
        "title": "Ken42 Budgeting",
        "extends_another_page": 0,
        "is_standard": 0,
        "developer_mode_only": 0,
        "links": links
    })
    
    doc.insert(ignore_permissions=True)
    print(f"Created Workspace: {workspace_name}")

if __name__ == "__main__":
    create_workspace()
