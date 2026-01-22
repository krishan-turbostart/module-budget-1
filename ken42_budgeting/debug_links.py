import frappe

def debug_links():
    links = frappe.get_all("Workspace Link", 
        filters={"parent": "Build"}, 
        fields=["label", "type", "link_type", "link_to", "onboard", "is_query_report"]
    )
    print(f"Found {len(links)} links for 'Build'")
    for l in links:
        print(l)

if __name__ == "__main__":
    debug_links()
