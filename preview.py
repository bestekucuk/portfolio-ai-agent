"""Offline routing demo using manually annotated examples."""
def sections(role):
    if role == "product":
        return ["Projects", "AI Lab"]
    if role in ("tooling", "none"):
        return ["Projects"]
    return ["Review"]

if __name__ == "__main__":
    for name, role in [("CommerceFlow", "tooling"), ("Portfolio AI Agent", "product")]:
        print(name, "→", ", ".join(sections(role)))
