import frappe

def link_hierarchy():
    parent = "University Main"
    if not frappe.db.exists("Academic Unit", parent):
        doc = frappe.get_doc({
            "doctype": "Academic Unit",
            "academic_unit_name": parent,
            "unit_name": parent,
            "unit_type": "University",
            "unit_code": "UNIV-MAIN",
            "is_group": 1
        })
        doc.insert()
        frappe.db.commit()
        print(f"Created Parent: {parent}")
        
    children = ["SCI01", "ART01", "ENG01"]
    for child in children:
        if frappe.db.exists("Academic Unit", child):
            doc = frappe.get_doc("Academic Unit", child)
            if doc.parent_academic_unit != parent:
                doc.parent_academic_unit = parent
                doc.save(ignore_permissions=True)
                print(f"Linked {child} -> {parent}")
            else:
                print(f"{child} already linked.")

link_hierarchy()
