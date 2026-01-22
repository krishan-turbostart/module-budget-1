import frappe

def ensure_roles(role_names):
    for r in role_names:
        if not frappe.db.exists("Role", r):
            frappe.get_doc({"doctype": "Role", "role_name": r}).insert(ignore_permissions=True)


def ensure_workflow_states(states):
    for s in states:
        if not frappe.db.exists("Workflow State", s):
            frappe.get_doc({"doctype": "Workflow State", "workflow_state_name": s}).insert(ignore_permissions=True)

def ensure_workflow_actions(actions):
    for a in actions:
        if not frappe.db.exists("Workflow Action Master", a):
            frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": a}).insert(ignore_permissions=True)

def create_doctype(doctype_dict):
    """Idempotent: create only if missing. If exists, ensure custom=1."""
    if frappe.db.exists("DocType", doctype_dict["name"]):
        # Fix for orphaned doctypes deletion: ensure it is marked as custom
        frappe.db.set_value("DocType", doctype_dict["name"], "custom", 1)
        return
    doc = frappe.get_doc(doctype_dict)
    doc.insert(ignore_permissions=True)


def create_workflow(workflow_dict):
    """Idempotent: create only if missing."""
    if frappe.db.exists("Workflow", workflow_dict["workflow_name"]):
        return
    doc = frappe.get_doc(workflow_dict)
    doc.insert(ignore_permissions=True)


def execute():
    # ---------- DocType: Academic Unit (tree) ----------
    create_doctype({
        "doctype": "DocType",
        "name": "Academic Unit",
        "module": "Ken42 Budgeting",
        "custom": 1,
        "istable": 0,
        "autoname": "field:unit_code",
        "naming_rule": "By fieldname",
        "title_field": "unit_name",
        "is_tree": 1,
        "allow_rename": 1,
        "track_changes": 1,
        "fields": [
            {"fieldname": "unit_name", "label": "Unit Name", "fieldtype": "Data", "reqd": 1, "in_list_view": 1},
            {"fieldname": "unit_code", "label": "Unit Code", "fieldtype": "Data", "reqd": 1, "unique": 1, "in_list_view": 1},
            {"fieldname": "unit_type", "label": "Unit Type", "fieldtype": "Select", "options": "\nUniversity\nCampus\nCollege\nDepartment\nProgram\nSpecialisation\nBatch", "reqd": 1, "in_list_view": 1},
            {"fieldname": "parent_academic_unit", "label": "Parent Academic Unit", "fieldtype": "Link", "options": "Academic Unit"},
            {"fieldname": "is_active", "label": "Is Active", "fieldtype": "Check", "default": 1},
            {"fieldname": "cost_center", "label": "Cost Center (optional)", "fieldtype": "Data", "description": "External mapping / ERP mapping if needed"},
        ],
        "permissions": [
            {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1}
        ],
    })

    # ---------- DocType: Budget Cycle ----------
    create_doctype({
        "doctype": "DocType",
        "name": "Budget Cycle",
        "module": "Ken42 Budgeting",
        "custom": 1,
        "istable": 0,
        "autoname": "format:{institution}-{fiscal_year}",
        "naming_rule": "Expression",
        "title_field": "fiscal_year",
        "track_changes": 1,
        "fields": [
            {"fieldname": "institution", "label": "Institution", "fieldtype": "Data", "reqd": 1, "in_list_view": 1},
            {"fieldname": "fiscal_year", "label": "Fiscal Year", "fieldtype": "Data", "reqd": 1, "in_list_view": 1, "description": "Example: 2026-27"},
            {"fieldname": "start_date", "label": "Start Date", "fieldtype": "Date", "reqd": 1},
            {"fieldname": "end_date", "label": "End Date", "fieldtype": "Date", "reqd": 1},
            {"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "\nDraft\nActive\nClosed", "default": "Draft", "in_list_view": 1},
        ],
        "permissions": [
            {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
        ],
    })

    # ---------- DocType: Budget Version ----------
    create_doctype({
        "doctype": "DocType",
        "name": "Budget Version",
        "module": "Ken42 Budgeting",
        "custom": 1,
        "istable": 0,
        "autoname": "format:{budget_cycle}-{version_name}",
        "naming_rule": "Expression",
        "title_field": "version_name",
        "track_changes": 1,
        "is_submittable": 0,
        "fields": [
            {"fieldname": "budget_cycle", "label": "Budget Cycle", "fieldtype": "Link", "options": "Budget Cycle", "reqd": 1, "in_list_view": 1},
            {"fieldname": "version_name", "label": "Version Name", "fieldtype": "Data", "reqd": 1, "in_list_view": 1, "description": "Baseline / Revised-1 / Scenario-A"},
            {"fieldname": "owned_by_unit", "label": "Owned By Unit", "fieldtype": "Link", "options": "Academic Unit", "reqd": 1, "in_list_view": 1},
            {"fieldname": "workflow_state", "label": "Workflow State", "fieldtype": "Data", "read_only": 1, "in_list_view": 1},
            {"fieldname": "locked", "label": "Locked", "fieldtype": "Check", "default": 0, "description": "Lock edits after approval"},
            {"fieldname": "notes", "label": "Notes", "fieldtype": "Small Text"},
        ],
        "permissions": [
            {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
        ],
    })

    # ---------- Child Table: Budget Line Item ----------
    create_doctype({
        "doctype": "DocType",
        "name": "Budget Line Item",
        "module": "Ken42 Budgeting",
        "custom": 1,
        "istable": 1,
        "track_changes": 1,
        "fields": [
            {"fieldname": "academic_unit", "label": "Academic Unit", "fieldtype": "Link", "options": "Academic Unit", "reqd": 1, "in_list_view": 1},
            {"fieldname": "category", "label": "Category", "fieldtype": "Data", "reqd": 1, "in_list_view": 1},
            {"fieldname": "period", "label": "Period", "fieldtype": "Data", "reqd": 1, "in_list_view": 1, "description": "Example: 2026-04 or Q1"},
            {"fieldname": "amount", "label": "Amount", "fieldtype": "Currency", "reqd": 1, "in_list_view": 1},
            {"fieldname": "comments", "label": "Comments", "fieldtype": "Small Text"},
            {"fieldname": "risk_score", "label": "AI Risk Score", "fieldtype": "Float", "read_only": 1},
            {"fieldname": "ai_note", "label": "AI Note", "fieldtype": "Small Text", "read_only": 1},
        ],
    })

    # ---------- Add line items table to Budget Version ----------
    # NOTE: Adding fields after DocType exists requires update.
    # We'll append if missing.
    bv = frappe.get_doc("DocType", "Budget Version")
    if not any(f.fieldname == "line_items" for f in bv.fields):
        bv.append("fields", {
            "fieldname": "line_items",
            "label": "Line Items",
            "fieldtype": "Table",
            "options": "Budget Line Item",
            "reqd": 0
        })
        bv.save(ignore_permissions=True)

    # ---------- Workflow: Budget Version approvals ----------
    ensure_roles(["Budget Maker", "Budget Checker", "Finance Controller"])
    ensure_workflow_states(["Draft", "Submitted", "Revision Requested", "Approved", "Locked"])
    ensure_workflow_actions(["Submit", "Request Revision", "Resubmit", "Approve", "Lock", "Unlock"])

    create_workflow({
        "doctype": "Workflow",
        "workflow_name": "Budget Version Approval",
        "document_type": "Budget Version",
        "is_active": 1,
        "send_email_alert": 0,
        "workflow_state_field": "workflow_state",
        "states": [
            {"state": "Draft", "doc_status": 0, "allow_edit": "Budget Maker"},
            {"state": "Submitted", "doc_status": 0, "allow_edit": "Budget Checker"},
            {"state": "Revision Requested", "doc_status": 0, "allow_edit": "Budget Maker"},
            {"state": "Approved", "doc_status": 0, "allow_edit": "Finance Controller"},
            {"state": "Locked", "doc_status": 0, "allow_edit": "System Manager"},
        ],
        "transitions": [
            {"state": "Draft", "action": "Submit", "next_state": "Submitted", "allowed": "Budget Maker", "allow_self_approval": 1},
            {"state": "Submitted", "action": "Request Revision", "next_state": "Revision Requested", "allowed": "Budget Checker", "allow_self_approval": 1},
            {"state": "Revision Requested", "action": "Resubmit", "next_state": "Submitted", "allowed": "Budget Maker", "allow_self_approval": 1},
            {"state": "Submitted", "action": "Approve", "next_state": "Approved", "allowed": "Budget Checker", "allow_self_approval": 0},
            {"state": "Approved", "action": "Lock", "next_state": "Locked", "allowed": "Finance Controller", "allow_self_approval": 0},
            {"state": "Locked", "action": "Unlock", "next_state": "Approved", "allowed": "System Manager", "allow_self_approval": 1},
        ],
    })

    # Optional: enforce lock flag based on workflow state
    # (You can later move this into hooks/validate)
    frappe.db.commit()
