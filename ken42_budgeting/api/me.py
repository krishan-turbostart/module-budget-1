import frappe
from frappe import _

@frappe.whitelist()
def get_current_user():
	if frappe.session.user == "Guest":
		return {
			"is_logged_in": False
		}
	
	user = frappe.get_doc("User", frappe.session.user)
	
	roles = frappe.get_roles(user.name)
	
	# Logic to fetch allowed academic units (placeholder for now, adjust based on actual logic)
	# allowed_units = frappe.get_all("Academic Unit", filters={"..."}, pluck="name") 
	allowed_units = [] 

	return {
		"is_logged_in": True,
		"user": {
			"email": user.email,
			"full_name": user.full_name,
			"name": user.name
		},
		"roles": roles,
		"permissions": {
			"allowed_units": allowed_units
			# Add other permissions as needed
		}
	}
