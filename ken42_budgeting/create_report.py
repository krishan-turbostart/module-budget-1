import frappe

def create_report():
    if not frappe.db.exists("Report", "Budget vs Actuals"):
        doc = frappe.get_doc({
            "doctype": "Report",
            "report_name": "Budget vs Actuals",
            "ref_doctype": "Budget Actuals", 
            "report_type": "Script Report",
            "is_standard": "No", # Yes if exporting, but for now No/Custom-ish
            "module": "Ken42 Budgeting",
        })
        doc.insert(ignore_permissions=True)
        print("Created Report: Budget vs Actuals")
    else:
        print("Report Budget vs Actuals already exists")

    frappe.db.commit()

create_report()
