def format_citation(result):

    section = result.get("section")

    section_label = (
        f"Section {section} (candidate)"
        if section
        else "Section unidentified"
    )
    if result.get("section_status") == "schedule":
     section_label = "Schedule passage"

    return (
        f"{result['act']} | "
        f"{section_label} | "
        f"PDF page {result['page']} | "
        f"{result['filename']}"
    )