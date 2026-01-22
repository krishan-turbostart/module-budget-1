import frappe

def execute():
    roles = ["Budget Maker", "Budget Checker", "Finance Controller"]

    for r in roles:
        if not frappe.db.exists("Role", r):
            frappe.get_doc({"doctype": "Role", "role_name": r}).insert(ignore_permissions=True)

    frappe.db.commit()
