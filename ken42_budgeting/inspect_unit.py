import frappe

def inspect_unit_options():
    try:
        meta = frappe.get_meta("Academic Unit")
        field = meta.get_field("unit_type")
        print(f"Unit Type Options: {field.options}")
    except Exception as e:
        print(e)
        
inspect_unit_options()
