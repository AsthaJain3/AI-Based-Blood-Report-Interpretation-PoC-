
try:
    with open(".env", "r", encoding="utf-8-sig") as f:
        content = f.read()
    
    # Strip any BOM if still present (utf-8-sig should handle it, but being safe)
    if content.startswith('\ufeff'):
        content = content[1:]

    with open(".env", "w", encoding="utf-8") as f:
        f.write(content)
        
    print("Fixed .env logic via utf-8-sig read / utf-8 write.")
except Exception as e:
    print(f"Error fixing .env: {e}")
