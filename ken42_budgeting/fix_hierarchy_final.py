import frappe

def link_hierarchy_final():
    parent_name = "UNIV-MAIN"
    
    # Check if exists
    if not frappe.db.exists("Academic Unit", parent_name):
        print(f"Parent {parent_name} NOT FOUND! Creating...")
        # Fallback creation (should not happen if duplicate error was real)
        try:
            frappe.get_doc({
                "doctype": "Academic Unit",
                "academic_unit_name": "University Main",
                "unit_name": "University Main",
                "unit_type": "University",
                "unit_code": "UNIV-MAIN",
                "is_group": 1
            }).insert()
            print("Created UNIV-MAIN")
        except Exception as e:
            print(f"Creation failed: {e}")
            # Maybe it exists by different name but same code?
            parent_name = frappe.db.get_value("Academic Unit", {"unit_code": "UNIV-MAIN"}, "name")
            print(f"Found by code: {parent_name}")
            
    children = ["SCI01", "ART01", "ENG01"]
    for child in children:
        if frappe.db.exists("Academic Unit", child):
            doc = frappe.get_doc("Academic Unit", child)
            if doc.parent_academic_unit != parent_name:
                doc.parent_academic_unit = parent_name
                doc.save(ignore_permissions=True)
                print(f"Linked {child} -> {parent_name}")
            else:
                print(f"{child} already linked.")
        else:
             print(f"Child {child} NOT FOUND")
             
    frappe.db.commit()

link_hierarchy_final()
