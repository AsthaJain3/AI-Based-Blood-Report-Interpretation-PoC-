from dotenv import load_dotenv
import os

print("--- START DEBUG ---")
success = load_dotenv(override=True) # Force reload
print(f"load_dotenv() result: {success}")

key = os.getenv("OPENAI_API_KEY")
if key:
    print(f"KEY_STATUS: FOUND")
    print(f"KEY_LENGTH: {len(key)}")
else:
    print("KEY_STATUS: MISSING")

print("--- END DEBUG ---")
