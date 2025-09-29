import os

# ====== 导入标准库 / Standard Library Imports ======
import os
import glob
import re

def _fmt(zh: str, en: str | None = None) -> str:
    """
    返回格式化的双语消息（中文在上，英文在下）。
    Return a formatted bilingual message (Chinese above, English below).
    """
    if en is None:
        en = zh
    return f"{zh}\n{en}"

def info(zh: str, en: str | None = None) -> None:
    print(f"[INFO]  {_fmt(zh, en)}")

def success(zh: str, en: str | None = None) -> None:
    print(f"[OK]    {_fmt(zh, en)}")

def warn(zh: str, en: str | None = None) -> None:
    print(f"[WARN]  {_fmt(zh, en)}")

def error(zh: str, en: str | None = None) -> None:
    print(f"[ERROR] {_fmt(zh, en)}")

def ask_yes_no(zh: str, en: str | None = None, prompt: str = "(y/n): ") -> bool:
    """
    显示双语提示并返回用户是否输入 'y'。
    Show bilingual prompt and return True if user enters 'y'.
    """
    message = _fmt(zh, en)
    resp = input(f"{message}\n{prompt}").strip().lower()
    return resp == 'y'

def get_script_directory():
    """
    获取脚本所在目录作为根目录。
    Get the directory where the script is located as root.
    """
    return os.path.dirname(os.path.abspath(__file__))

def modify_config_file(file_path, search_pattern, replacement, description):
    """
    修改配置文件。
    Modify configuration file.
    """
    info(f"正在检查文件: {file_path}", f"Checking file: {file_path}")

    if not os.path.exists(file_path):
        warn(f"文件不存在: {file_path}", f"File does not exist: {file_path}")
        return 0

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # 统计匹配数量 / Count matches
        matches = re.findall(re.escape(search_pattern), content)
        match_count = len(matches)

        if match_count > 0:
            info(f"发现 {match_count} 处匹配项", f"Found {match_count} match(es)")
            info(f"描述: {description}", f"Description: {description}")

            # 询问用户是否修改 / Ask user to modify
            if ask_yes_no("是否要修改？", "Modify?"):
                new_content = content.replace(search_pattern, replacement)
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                success(f"成功修改 {match_count} 处", f"Successfully modified {match_count} location(s)")
                return match_count
            else:
                warn("用户取消修改", "Modification cancelled by user")
                return 0
        else:
            info("没有找到匹配项，无需修改", "No matches found, no modification needed")
            return 0

    except Exception as e:
        error(f"处理文件时出错 {file_path}: {str(e)}", f"Error processing file {file_path}: {str(e)}")
        return 0

def delete_mod_files(mods_directory, file_patterns):
    """
    删除指定的mod文件。
    Delete specified mod files.
    """
    info(f"\n正在检查mods目录: {mods_directory}", f"Checking mods directory: {mods_directory}")

    if not os.path.exists(mods_directory):
        warn("mods目录不存在", "mods directory does not exist")
        return 0

    deleted_count = 0
    for pattern in file_patterns:
        # 使用通配符匹配文件 / Use wildcard to match files
        search_pattern = f"*{pattern}*.jar"
        matching_files = glob.glob(os.path.join(mods_directory, search_pattern))

        if matching_files:
            info(f"\n找到与 '{pattern}' 匹配的文件:", f"Found files matching '{pattern}':")
            for file_path in matching_files:
                print(f"  - {os.path.basename(file_path)}")

            # 询问用户是否删除 / Ask user to delete
            if ask_yes_no("是否删除这些文件？", "Delete these files?"):
                for file_path in matching_files:
                    try:
                        os.remove(file_path)
                        success(f"已删除: {os.path.basename(file_path)}", f"Deleted: {os.path.basename(file_path)}")
                        deleted_count += 1
                    except Exception as e:
                        error(f"删除文件失败 {file_path}: {str(e)}", f"Failed to delete file {file_path}: {str(e)}")
            else:
                warn("用户取消删除操作", "Deletion cancelled by user")
        else:
            info(f"未找到与 '{pattern}' 匹配的jar文件", f"No jar files found matching '{pattern}'")

    return deleted_count

def main():

    """
    主函数 / Main function
    """
    root_dir = get_script_directory()
    print(f"检测到根目录: {root_dir}")
    print(f"Root directory detected: {root_dir}")

    total_modifications = 0
    total_deletions = 0

    # ====== 修改 Pollution.cfg 文件 / Modify Pollution.cfg ======
    pollution_file = os.path.join(root_dir, "config", "GregTech", "Pollution.cfg")
    search1 = (
        """# if true, enables pollution in the game. [default: true]\n"
        "B:\"Activate Pollution\"=true"""
    )
    replace1 = (
        """# if true, enables pollution in the game. [default: true]\n"
        "B:\"Activate Pollution\"=false"""
    )
    total_modifications += modify_config_file(
        pollution_file,
        search1,
        replace1,
        "禁用污染系统 / Disable pollution system"
    )

    # ====== 修改 serverutilities.cfg 文件 / Modify serverutilities.cfg ======
    serverutils_file = os.path.join(root_dir, "serverutilities", "serverutilities.cfg")

    # 1. 区块声明 / Chunk claiming
    search2 = (
        """# Enables chunk claiming. [default: true]\n"
        "B:chunk_claiming=false"""
    )
    replace2 = (
        """# Enables chunk claiming. [default: true]\n"
        "B:chunk_claiming=true"""
    )
    total_modifications += modify_config_file(
        serverutils_file,
        search2,
        replace2,
        "启用区块声明 / Enable chunk claiming"
    )

    # 2. 自动关闭 / Auto-shutdown
    search3 = (
        """# Enables auto-shutdown. [default: false]\n"
        "B:enabled=false"""
    )
    replace3 = (
        """# Enables auto-shutdown. [default: false]\n"
        "B:enabled=true"""
    )
    total_modifications += modify_config_file(
        serverutils_file,
        search3,
        replace3,
        "启用自动关闭 / Enable auto-shutdown"
    )

    # 3. home 功能 / Home functionality
    search4 = (
        """#  [default: true]\n"
        "B:home=false"""
    )
    replace4 = (
        """#  [default: true]\n"
        "B:home=true"""
    )
    total_modifications += modify_config_file(
        serverutils_file,
        search4,
        replace4,
        "启用home功能 / Enable home functionality"
    )

    # ====== 删除 mod 文件 / Delete mod files ======
    mods_directory = os.path.join(root_dir, "mods")
    mods_to_delete = ["Hardcore", "defaultserverlist", "CraftPresence"]
    total_deletions = delete_mod_files(mods_directory, mods_to_delete)

    # ====== 最终总结 / Final Summary ======
    print("\n" + "=" * 50)
    print("配置修改总结 / Configuration Modification Summary")
    print("=" * 50)

    if total_modifications > 0:
        print(f"总共完成 {total_modifications} 处配置修改")
        print(f"Total configuration modifications: {total_modifications}")
    else:
        print("没有进行任何配置修改")
        print("No configuration modifications were made")

    if total_deletions > 0:
        print(f"总共删除 {total_deletions} 个mod文件")
        print(f"Total mod files deleted: {total_deletions}")
    else:
        print("没有删除任何mod文件")
        print("No mod files were deleted")

    if total_modifications == 0 and total_deletions == 0:
        print("\n没有修改项/删除项")
        print("No modifications/deletions")

    print("\n脚本执行完成 / Script execution completed")
    input("按Enter键退出 / Press Enter to exit...")

if __name__ == "__main__":
    main()