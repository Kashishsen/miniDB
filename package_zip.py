"""
MiniDB - Project Packaging Script
Bundles the complete MiniDB project into a clean distribution ZIP archive.
"""

import os
import zipfile


def create_zip():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    zip_filename = "MiniDB_Final_Project.zip"
    zip_path = os.path.join(project_dir, zip_filename)

    # Exclusions
    exclude_dirs = {"__pycache__", ".pytest_cache", "build", "dist", ".git", ".idea", ".vscode"}
    exclude_extensions = {".pyc", ".pyo", ".tmp"}

    print("=" * 60)
    print(f"Creating project distribution bundle: {zip_filename}")
    print("=" * 60)

    total_files = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(project_dir):
            # Prune excluded directories in-place
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for file in files:
                # Skip zip file itself and temp files
                if file == zip_filename or any(file.endswith(ext) for ext in exclude_extensions):
                    continue

                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, project_dir)
                archive_name = os.path.join("MiniDB", rel_path)

                zipf.write(abs_path, archive_name)
                total_files += 1

    zip_size_kb = os.path.getsize(zip_path) / 1024.0
    print(f"[SUCCESS] Successfully packaged {total_files} files into {zip_filename}")
    print(f"Archive Location: {zip_path}")
    print(f"Archive Size: {zip_size_kb:.2f} KB")
    print("=" * 60)
    return zip_path


if __name__ == "__main__":
    create_zip()
