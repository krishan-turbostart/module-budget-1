import frappe

def check_units():
    units = frappe.get_all("Academic Unit", filters={"unit_type": "University"}, fields=["name", "unit_name", "unit_code"])
    print("University Units:")
    for u in units:
        print(f"Name (PK): {u.name} | Unit Name: {u.unit_name} | Code: {u.unit_code}")
        
check_units()
