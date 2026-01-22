import frappe

def run_global_query_report():
    print("--- Executing GLOBAL Budget vs Actuals Query ---")
    
    sql = """
SELECT
    base.unit as "Academic Unit:Link/Academic Unit:150",
    base.category as "Category:Data:150",
    COALESCE(b.total_budget, 0) as "Budgeted Amount:Currency:120",
    COALESCE(a.total_actual, 0) as "Actual Amount:Currency:120",
    (COALESCE(b.total_budget, 0) - COALESCE(a.total_actual, 0)) as "Variance:Currency:120"
FROM
(
    SELECT DISTINCT bv.owned_by_unit as unit, item.category 
    FROM `tabBudget Version` bv
    JOIN `tabBudget Line Item` item ON item.parent = bv.name
    WHERE bv.docstatus < 2
    
    UNION
    
    SELECT DISTINCT academic_unit as unit, category 
    FROM `tabBudget Actuals`
) base
LEFT JOIN
(
    SELECT
        bv.owned_by_unit as unit, item.category, SUM(item.amount) as total_budget
    FROM
        `tabBudget Version` bv
    JOIN
        `tabBudget Line Item` item ON item.parent = bv.name
    WHERE
        bv.docstatus < 2
        -- AND bv.workflow_state = 'Approved' -- Optional: Strict check
    GROUP BY bv.owned_by_unit, item.category
) b ON base.unit = b.unit AND base.category = b.category
LEFT JOIN
(
     SELECT
        academic_unit as unit, category, SUM(amount) as total_actual
    FROM
        `tabBudget Actuals`
    GROUP BY academic_unit, category
) a ON base.unit = a.unit AND base.category = a.category
ORDER BY base.unit, base.category
    """
    
    data = frappe.db.sql(sql, as_dict=True)
    
    print(f"\nResults Rows: {len(data)}")
    if data:
        # Print Header
        print(f"{'Unit':<20} | {'Category':<20} | {'Budget':<15} | {'Actual':<15} | {'Variance'}")
        print("-" * 80)
        for row in data:
            u = row.get("Academic Unit:Link/Academic Unit:150")
            c = row.get("Category:Data:150")
            b = row.get("Budgeted Amount:Currency:120")
            a_val = row.get("Actual Amount:Currency:120")
            v = row.get("Variance:Currency:120")
            print(f"{str(u):<20} | {str(c):<20} | {b:<15.2f} | {a_val:<15.2f} | {v:.2f}")

run_global_query_report()

