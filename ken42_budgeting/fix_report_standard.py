import frappe

def fix_report_standard():
    report_name = "Budget vs Actuals"
    doc = frappe.get_doc("Report", report_name)
    print(f"Report: {doc.name}")
    print(f"Is Standard: {doc.is_standard}")
    print(f"Report Type: {doc.report_type}")
    print(f"Module: {doc.module}")
    
    if doc.is_standard != "Yes":
        doc.is_standard = "Yes"
        doc.report_type = "Script Report"
        doc.save(ignore_permissions=True)
        print("Updated Report to Standard/Script Report.")
    else:
        print("Report is already Standard.")

fix_report_standard()
