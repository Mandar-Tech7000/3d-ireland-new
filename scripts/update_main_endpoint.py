with open('backend/app/main.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = 'docx_path = DOCS_DIR / "MSc_Practicum_Approval_Form.docx"'
replacement = '''docx_path = DOCS_DIR / "MSc_Practicum_Approval_Form_Completed.docx"
    if not docx_path.exists():
        docx_path = DOCS_DIR / "MSc_Practicum_Approval_Form.docx"'''

assert target in text, "Target not found!"
text = text.replace(target, replacement, 1)

with open('backend/app/main.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated download endpoint successfully!")

