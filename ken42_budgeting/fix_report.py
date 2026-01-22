import frappe

def fix_report():
    if frappe.db.exists("Report", "Budget vs Actuals"):
        doc = frappe.get_doc("Report", "Budget vs Actuals")
        doc.is_standard = "Yes"
        doc.save(ignore_permissions=True)
        print("Updated Report: Budget vs Actuals to Standard")

fix_report()
