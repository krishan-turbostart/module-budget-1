import frappe
from frappe import _

def validate_budget_limit(doc, method):
    """
    Validate if Budget Version exceeds the allocated Budget Ceiling.
    Triggered on 'validate' or 'on_submit'.
    """
    # Only validate if we are in a state that matters (e.g. not Draft?) 
    # Or always validate? Let's always validate on save for feedback.
    
    # 1. Check if Ceiling exists
    ceiling_filters = {
        "budget_cycle": doc.budget_cycle, 
        "academic_unit": doc.owned_by_unit
    }
    ceiling_name = frappe.db.get_value("Budget Ceiling", ceiling_filters, "name")
    
    if not ceiling_name:
        return # No limit defined, so allow.

    limit = frappe.db.get_value("Budget Ceiling", ceiling_name, "total_allocated_limit")
    
    if not limit:
        return

    # 2. Calculate Total Budget in this Version
    total_budget = 0
    for item in doc.line_items:
        total_budget += item.amount
        
    # 3. Compare
    if total_budget > limit:
        frappe.throw(
            _("Total Budget ({0}) exceeds allocated Budget Ceiling ({1}) for {2}").format(
                total_budget, limit, doc.owned_by_unit
            )
        )
