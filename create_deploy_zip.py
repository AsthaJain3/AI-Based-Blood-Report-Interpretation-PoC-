import zipfile
import os

def zip_project(output_filename):
    print(f"Creating {output_filename}...")
    with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 1. Add Backend
        for root, dirs, files in os.walk('backend'):
            # Skip __pycache__ and venv if present
            if '__pycache__' in root or 'venv' in root or '.pytest_cache' in root:
                continue
            for file in files:
                if file.endswith('.pyc'): continue
                file_path = os.path.join(root, file)
                zipf.write(file_path, file_path) # Keep path relative
        
        # 2. Add Frontend Dist
        if os.path.exists('frontend/dist'):
            for root, dirs, files in os.walk('frontend/dist'):
                for file in files:
                    file_path = os.path.join(root, file)
                    # We want it to be inside 'frontend/dist' in the zip or just 'dist'?
                    # Guide said: zip containing backend/ and frontend/dist/ and serve_spa.py
                    zipf.write(file_path, file_path)
        else:
            print("Warning: frontend/dist not found!")

        # 3. Add serve_spa.py
        if os.path.exists('frontend/serve_spa.py'):
            zipf.write('frontend/serve_spa.py', 'frontend/serve_spa.py')
        
    print(f"Successfully created {output_filename}")

if __name__ == "__main__":
    zip_project('blood_report_deploy.zip')
