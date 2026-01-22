import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_field

def create_doctypes():
    # 1. Budget Ceiling
    if not frappe.db.exists("DocType", "Budget Ceiling"):
        doc = frappe.get_doc({
            "doctype": "DocType",
            "module": "Ken42 Budgeting",
            "name": "Budget Ceiling",
            "custom": 0,
            "beta": 0,
            "fields": [
                {"label": "Budget Cycle", "fieldname": "budget_cycle", "fieldtype": "Link", "options": "Budget Cycle", "reqd": 1, "in_list_view": 1},
                {"label": "Academic Unit", "fieldname": "academic_unit", "fieldtype": "Link", "options": "Academic Unit", "reqd": 1, "in_list_view": 1},
                {"label": "Total Allocated Limit", "fieldname": "total_allocated_limit", "fieldtype": "Currency", "reqd": 1, "in_list_view": 1},
                {"label": "Locked", "fieldname": "locked", "fieldtype": "Check", "default": "0"},
            ],
            "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1}],
            "naming_rule": "Expression",
            "autoname": "format:{budget_cycle}-{academic_unit}"
        })
        doc.insert()
        print("Created Budget Ceiling")
    else:
        print("Budget Ceiling already exists")

    # 2. Budget Actuals
    if not frappe.db.exists("DocType", "Budget Actuals"):
        doc = frappe.get_doc({
            "doctype": "DocType",
            "module": "Ken42 Budgeting",
            "name": "Budget Actuals",
            "custom": 0,
            "beta": 0,
            "fields": [
                {"label": "Budget Cycle", "fieldname": "budget_cycle", "fieldtype": "Link", "options": "Budget Cycle", "reqd": 1, "in_list_view": 1},
                {"label": "Academic Unit", "fieldname": "academic_unit", "fieldtype": "Link", "options": "Academic Unit", "reqd": 1, "in_list_view": 1},
                {"label": "Posting Date", "fieldname": "posting_date", "fieldtype": "Date", "reqd": 1, "in_list_view": 1},
                {"label": "Category", "fieldname": "category", "fieldtype": "Data", "reqd": 1, "in_list_view": 1},
                {"label": "Amount", "fieldname": "amount", "fieldtype": "Currency", "reqd": 1, "in_list_view": 1},
                {"label": "Description", "fieldname": "description", "fieldtype": "Small Text"},
                {"label": "Reference ID", "fieldname": "reference_id", "fieldtype": "Data", "unique": 1, "in_list_view": 1},
            ],
            "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1}],
            "naming_rule": "Random", 
            "autoname": "hash"
        })
        doc.insert()
        print("Created Budget Actuals")
    else:
        print("Budget Actuals already exists")

    frappe.db.commit()

create_doctypes()
