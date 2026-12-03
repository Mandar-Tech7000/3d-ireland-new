with open("frontend/index.html", "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if "<script type=\"text/babel\">" in line:
            print(f"{i+1}: {line.strip()[:100]}")

