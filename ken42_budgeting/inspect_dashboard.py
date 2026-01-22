import frappe

def inspect_doctype():
    meta = frappe.get_meta("Dashboard Chart")
    for field in meta.fields:
        print(f"{field.fieldname} ({field.fieldtype}) - Options: {field.options}")

inspect_doctype()
