import frappe
from frappe import _

@frappe.whitelist(allow_guest=False)
def push_budget_data(budget_cycle, data):
    """
    API to push budget data (Revenue/Expenses).
    
    Args:
        budget_cycle (str): Name of the Budget Cycle (e.g., "2026-27").
        data (list[dict]): List of budget items. Each item must contain:
            - academic_unit (str): Name/ID of the Academic Unit.
            - category (str): Budget Category.
            - amount (float): Amount.
            - period (str): Period string (e.g., "Q1").
            - version_name (str, optional): Defaults to "Draft v1".
    
    Returns:
        dict: Status message and list of processed versions.
    """
    if isinstance(data, str):
        import json
        data = json.loads(data)

    if not frappe.db.exists("Budget Cycle", budget_cycle):
        frappe.throw(_("Budget Cycle {0} not found").format(budget_cycle))

    processed_versions = set()

    for item in data:
        academic_unit = item.get("academic_unit")
        category = item.get("category")
        amount = item.get("amount")
        period = item.get("period")
        version_name = item.get("version_name", "Draft v1")

        if not all([academic_unit, category, amount is not None, period]):
            frappe.throw(_("Missing required fields in data item: {0}").format(item))

        if not frappe.db.exists("Academic Unit", academic_unit):
            frappe.throw(_("Academic Unit {0} not found").format(academic_unit))

        # Find or Create Budget Version
        bv_name = f"{budget_cycle}-{version_name}" # Naming rule is expression, but let's check if we can rely on it or need to find by filters
        
        # We need to find a unique Budget Version for this Cycle + Unit + Version Name
        # The naming rule in patch is format:{budget_cycle}-{version_name} -> This doesn't include Unit!
        # Wait, the patch says "autoname": "format:{budget_cycle}-{version_name}"
        # But "owned_by_unit" is a field.
        # This implies one version per cycle+name globally? Or is naming generic?
        # If naming is generic, multiple documents could have same name if they are different units? No, name is unique.
        # So "Draft v1" for "Biology" and "Draft v1" for "Physics" would conflict if name is just Cycle-Version.
        # Let's check the patch again.
        
        # Patch: "autoname": "format:{budget_cycle}-{version_name}"
        # Field: "budget_cycle", "version_name", "owned_by_unit"
        # If autoname is strictly that, then we can only have ONE "2026-27-Draft v1" system-wide.
        # This seems like a potential bug or design limitation in the patch.
        # However, I should assume I need to work with it or work around it.
        # Maybe version_name should be "Draft v1 - Biology"?
        
        # Let's construct a unique version name if needed, or assume the user sends unique version names.
        # For now, I will append unit to version name to make it unique if strict auto-name is enforced.
        
        full_version_name = f"{version_name} - {academic_unit}"
        
        filters = {
            "budget_cycle": budget_cycle, 
            "version_name": full_version_name,
            "owned_by_unit": academic_unit
        }
        
        bv_list = frappe.get_all("Budget Version", filters=filters)
        
        if bv_list:
            bv = frappe.get_doc("Budget Version", bv_list[0].name)
        else:
            bv = frappe.new_doc("Budget Version")
            bv.budget_cycle = budget_cycle
            bv.version_name = full_version_name
            bv.owned_by_unit = academic_unit
            bv.workflow_state = "Draft"
            bv.save(ignore_permissions=True)
        
        processed_versions.add(bv.name)

        # Upsert Line Item
        # Check if line exists matching period + category
        existing_item = None
        for row in bv.line_items:
            if row.category == category and row.period == period and row.academic_unit == academic_unit:
                existing_item = row
                break
        
        if existing_item:
            existing_item.amount = amount
            existing_item.comments = item.get("comments")
        else:
            bv.append("line_items", {
                "academic_unit": academic_unit, # Line item also has academic_unit? Yes, per patch.
                "category": category,
                "period": period,
                "amount": amount,
                "comments": item.get("comments")
            })
        
        bv.save(ignore_permissions=True)

    return {
        "status": "success",
        "processed_versions": list(processed_versions)
    }

@frappe.whitelist(allow_guest=False)
def push_actuals_data(data):
    """
    API to push actuals data (Expenses/Revenue).
    
    Args:
        data (list[dict]): List of actual transactions.
            - academic_unit (str)
            - budget_cycle (str)
            - category (str)
            - date (str)
            - amount (float)
            - description (str)
            - reference_id (str) - Unique ID from external system
    
    Returns:
        dict: Status and count of processed records.
    """
    if isinstance(data, str):
        import json
        data = json.loads(data)

    processed_count = 0
    errors = []

    for item in data:
        try:
            ref_id = item.get("reference_id")
            if not ref_id:
                errors.append(f"Missing Reference ID for item: {item}")
                continue

            # Check if exists
            filter_ = {"reference_id": ref_id}
            if frappe.db.exists("Budget Actuals", filter_):
                name = frappe.db.get_value("Budget Actuals", filter_, "name")
                doc = frappe.get_doc("Budget Actuals", name)
            else:
                doc = frappe.new_doc("Budget Actuals")
                doc.reference_id = ref_id

            doc.academic_unit = item.get("academic_unit")
            doc.budget_cycle = item.get("budget_cycle")
            doc.posting_date = item.get("date")
            doc.category = item.get("category")
            doc.amount = item.get("amount")
            doc.description = item.get("description")
            
            doc.save(ignore_permissions=True)
            processed_count += 1
            
        except Exception as e:
            errors.append(f"Error processing {item.get('reference_id')}: {str(e)}")

    return {
        "status": "success" if not errors else "partial_success",
        "processed_count": processed_count,
        "errors": errors
    }
