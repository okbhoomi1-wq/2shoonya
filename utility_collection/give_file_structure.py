import os

def save_tree(start_path, output_file):
    with open(output_file, "w", encoding="utf-8") as f:
        for root, dirs, files in os.walk(start_path):
            # Calculate depth for indentation
            level = root.replace(start_path, '').count(os.sep)
            indent = '│   ' * level
            folder_name = os.path.basename(root)
            if folder_name == '':
                folder_name = os.path.basename(start_path)
            f.write(f"{indent}📁 {folder_name}\n")
            sub_indent = '│   ' * (level + 1)
            for name in files:
                f.write(f"{sub_indent}📄 {name}\n")
    print(f"✅ Folder structure saved to: {output_file}")

# === Edit these two paths as per your folders ===
project_path = r"E:\File_structure\algo_trade"  # FOLDER FOR WHICH STRUCTURE REQUIRED
output_path = r"E:\algo_trade\notebooks/folder_structure.txt"  #WHRE FILE TO SAVE WITH NAME

# === Run the function ===
save_tree(project_path, output_path)
