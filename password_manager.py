#!/usr/bin/env python3
"""
本地密码管理器 - 纯命令行工具
功能：添加账号、查看密码、搜索账号、加密存储
依赖：仅使用Python标准库（json、argparse、hashlib、getpass、os）
"""

import json
import argparse
import hashlib
import getpass
import os
import sys
from typing import Optional, Dict, List


DATA_FILE = "passwords.json"
MASTER_KEY_FILE = ".master_key"


def derive_key(password: str, salt: bytes) -> bytes:
    """从主密码派生加密密钥"""
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)


def encrypt_data(data: str, key: bytes) -> str:
    """简单加密：使用密钥对数据进行XOR加密并返回十六进制字符串"""
    key_repeated = (key * ((len(data) // len(key)) + 1))[:len(data)]
    encrypted = bytes([ord(d) ^ k for d, k in zip(data, key_repeated)])
    return encrypted.hex()


def decrypt_data(encrypted_hex: str, key: bytes) -> str:
    """解密：将十六进制字符串解密为原始数据"""
    try:
        encrypted = bytes.fromhex(encrypted_hex)
        key_repeated = (key * ((len(encrypted) // len(key)) + 1))[:len(encrypted)]
        decrypted = ''.join([chr(e ^ k) for e, k in zip(encrypted, key_repeated)])
        return decrypted
    except (ValueError, TypeError):
        return ""


def hash_password(password: str, salt: bytes) -> str:
    """对密码进行哈希处理"""
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000).hex()


def load_data() -> Dict:
    """加载数据文件"""
    if not os.path.exists(DATA_FILE):
        return {"salt": os.urandom(16).hex(), "entries": {}}
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {"salt": os.urandom(16).hex(), "entries": {}}


def save_data(data: Dict) -> None:
    """保存数据到文件"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def verify_master_password(master_password: str, data: Dict) -> bool:
    """验证主密码"""
    if "master_hash" not in data:
        return True
    salt = bytes.fromhex(data["salt"])
    return hash_password(master_password, salt) == data["master_hash"]


def setup_master_password(master_password: str, data: Dict) -> Dict:
    """设置主密码"""
    salt = bytes.fromhex(data["salt"])
    data["master_hash"] = hash_password(master_password, salt)
    return data


def add_entry(master_password: str, site: str, username: str, password: str, notes: str = "") -> None:
    """添加或更新密码条目"""
    data = load_data()
    salt = bytes.fromhex(data["salt"])
    key = derive_key(master_password, salt)
    
    encrypted_password = encrypt_data(password, key)
    
    if site not in data["entries"]:
        data["entries"][site] = {}
    
    data["entries"][site][username] = {
        "password": encrypted_password,
        "notes": notes
    }
    
    save_data(data)
    print(f"✓ 已保存: {site} - {username}")


def get_entry(master_password: str, site: str, username: Optional[str] = None) -> None:
    """查看密码条目"""
    data = load_data()
    salt = bytes.fromhex(data["salt"])
    key = derive_key(master_password, salt)
    
    if site not in data["entries"]:
        print(f"✗ 未找到: {site}")
        return
    
    entries = data["entries"][site]
    
    if username:
        if username not in entries:
            print(f"✗ 未找到: {site} - {username}")
            return
        decrypted = decrypt_data(entries[username]["password"], key)
        notes = entries[username].get("notes", "")
        print(f"\n{'='*50}")
        print(f"站点: {site}")
        print(f"账号: {username}")
        print(f"密码: {decrypted}")
        if notes:
            print(f"备注: {notes}")
        print(f"{'='*50}\n")
    else:
        print(f"\n站点: {site}")
        print("-" * 40)
        for uname, entry in entries.items():
            decrypted = decrypt_data(entry["password"], key)
            notes = entry.get("notes", "")
            print(f"  账号: {uname}")
            print(f"  密码: {decrypted}")
            if notes:
                print(f"  备注: {notes}")
            print("-" * 40)


def list_entries(master_password: str, search: Optional[str] = None) -> None:
    """列出所有密码条目"""
    data = load_data()
    salt = bytes.fromhex(data["salt"])
    key = derive_key(master_password, salt)
    
    if not data["entries"]:
        print("暂无保存的密码")
        return
    
    results = []
    for site, accounts in data["entries"].items():
        if search and search.lower() not in site.lower():
            continue
        for username, entry in accounts.items():
            decrypted = decrypt_data(entry["password"], key)
            notes = entry.get("notes", "")
            results.append((site, username, decrypted, notes))
    
    if not results:
        print(f"未找到匹配 '{search}' 的记录")
        return
    
    print(f"\n{'站点':<20} {'账号':<20} {'密码':<20} {'备注':<15}")
    print("-" * 75)
    for site, username, password, notes in results:
        print(f"{site:<20} {username:<20} {password:<20} {notes:<15}")
    print("-" * 75)
    print(f"共 {len(results)} 条记录\n")


def delete_entry(master_password: str, site: str, username: Optional[str] = None) -> None:
    """删除密码条目"""
    data = load_data()
    
    if site not in data["entries"]:
        print(f"✗ 未找到: {site}")
        return
    
    if username:
        if username not in data["entries"][site]:
            print(f"✗ 未找到: {site} - {username}")
            return
        del data["entries"][site][username]
        if not data["entries"][site]:
            del data["entries"][site]
        print(f"✓ 已删除: {site} - {username}")
    else:
        del data["entries"][site]
        print(f"✓ 已删除: {site}")
    
    save_data(data)


def export_entries(master_password: str, output_file: str) -> None:
    """导出密码到明文文件（警告：不安全）"""
    data = load_data()
    salt = bytes.fromhex(data["salt"])
    key = derive_key(master_password, salt)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("站点,账号,密码,备注\n")
        for site, accounts in data["entries"].items():
            for username, entry in accounts.items():
                decrypted = decrypt_data(entry["password"], key)
                notes = entry.get("notes", "")
                f.write(f"{site},{username},{decrypted},{notes}\n")
    
    print(f"✓ 已导出到: {output_file}")
    print("⚠ 警告：导出文件包含明文密码，请妥善保管！")


def interactive_mode(master_password: str) -> None:
    """交互式模式"""
    print("\n" + "="*50)
    print("  密码管理器 - 交互模式")
    print("="*50)
    print("命令: add/list/get/del/search/export/help/quit")
    print("-"*50)
    
    while True:
        try:
            cmd = input("\n> ").strip().lower()
            
            if cmd in ['quit', 'exit', 'q']:
                print("再见！")
                break
            
            elif cmd == 'help':
                print("\n可用命令:")
                print("  add     - 添加新密码")
                print("  list    - 列出所有密码")
                print("  get     - 查看指定密码")
                print("  del     - 删除密码")
                print("  search  - 搜索密码")
                print("  export  - 导出密码")
                print("  quit    - 退出程序")
            
            elif cmd == 'add':
                site = input("站点: ").strip()
                username = input("账号: ").strip()
                password = getpass.getpass("密码: ")
                notes = input("备注(可选): ").strip()
                if site and username and password:
                    add_entry(master_password, site, username, password, notes)
                else:
                    print("✗ 站点、账号和密码不能为空")
            
            elif cmd == 'list':
                list_entries(master_password)
            
            elif cmd == 'get':
                site = input("站点: ").strip()
                username = input("账号(可选，回车查看全部): ").strip()
                if site:
                    get_entry(master_password, site, username if username else None)
                else:
                    print("✗ 站点不能为空")
            
            elif cmd == 'del':
                site = input("站点: ").strip()
                username = input("账号(可选，回车删除全部): ").strip()
                if site:
                    delete_entry(master_password, site, username if username else None)
                else:
                    print("✗ 站点不能为空")
            
            elif cmd == 'search':
                keyword = input("搜索关键词: ").strip()
                if keyword:
                    list_entries(master_password, keyword)
                else:
                    print("✗ 请输入搜索关键词")
            
            elif cmd == 'export':
                output = input("导出文件名: ").strip()
                if output:
                    confirm = input("⚠ 警告：将导出明文密码，确认？(y/n): ").lower()
                    if confirm == 'y':
                        export_entries(master_password, output)
                else:
                    print("✗ 请输入文件名")
            
            else:
                print("未知命令，输入 'help' 查看帮助")
        
        except KeyboardInterrupt:
            print("\n再见！")
            break
        except Exception as e:
            print(f"错误: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='本地密码管理器 - 安全存储和管理您的密码',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s                      进入交互模式
  %(prog)s add                  添加新密码
  %(prog)s list                 列出所有密码
  %(prog)s get -s github        查看github的密码
  %(prog)s search -k google     搜索包含google的记录
  %(prog)s del -s github        删除github的密码
  %(prog)s export -o backup.csv 导出密码到文件

安全提示:
  - 请牢记主密码，忘记后将无法恢复
  - 定期备份 passwords.json 文件
  - 不要在不安全的电脑上使用
        """
    )
    
    parser.add_argument('command', nargs='?', default='interactive',
                       choices=['add', 'list', 'get', 'del', 'search', 'export', 'interactive'],
                       help='操作命令 (default: interactive)')
    parser.add_argument('-s', '--site', help='站点名称')
    parser.add_argument('-u', '--username', help='账号')
    parser.add_argument('-p', '--password', help='密码(不推荐在命令行使用)')
    parser.add_argument('-n', '--notes', default='', help='备注')
    parser.add_argument('-k', '--keyword', help='搜索关键词')
    parser.add_argument('-o', '--output', help='导出文件路径')
    
    args = parser.parse_args()
    
    data = load_data()
    
    is_new = "master_hash" not in data
    
    if is_new:
        print("\n" + "="*50)
        print("  首次使用 - 设置主密码")
        print("="*50)
        print("⚠ 主密码将用于加密所有密码，请务必牢记！")
        print("⚠ 忘记主密码将无法恢复数据！\n")
        
        while True:
            master_password = getpass.getpass("设置主密码: ")
            if len(master_password) < 6:
                print("✗ 主密码至少需要6个字符")
                continue
            confirm = getpass.getpass("确认主密码: ")
            if master_password != confirm:
                print("✗ 两次密码不一致")
                continue
            break
        
        data = setup_master_password(master_password, data)
        save_data(data)
        print("✓ 主密码设置成功！\n")
    
    else:
        master_password = getpass.getpass("主密码: ")
        if not verify_master_password(master_password, data):
            print("✗ 主密码错误！")
            sys.exit(1)
    
    if args.command == 'interactive':
        interactive_mode(master_password)
    
    elif args.command == 'add':
        if not args.site:
            args.site = input("站点: ").strip()
        if not args.username:
            args.username = input("账号: ").strip()
        if not args.password:
            args.password = getpass.getpass("密码: ")
        if not args.notes:
            args.notes = input("备注(可选): ").strip()
        
        if args.site and args.username and args.password:
            add_entry(master_password, args.site, args.username, args.password, args.notes)
        else:
            print("✗ 站点、账号和密码不能为空")
    
    elif args.command == 'list':
        list_entries(master_password)
    
    elif args.command == 'get':
        if not args.site:
            args.site = input("站点: ").strip()
        if args.site:
            get_entry(master_password, args.site, args.username)
        else:
            print("✗ 站点不能为空")
    
    elif args.command == 'del':
        if not args.site:
            args.site = input("站点: ").strip()
        if args.site:
            delete_entry(master_password, args.site, args.username)
        else:
            print("✗ 站点不能为空")
    
    elif args.command == 'search':
        if not args.keyword:
            args.keyword = input("搜索关键词: ").strip()
        if args.keyword:
            list_entries(master_password, args.keyword)
        else:
            print("✗ 请输入搜索关键词")
    
    elif args.command == 'export':
        if not args.output:
            args.output = input("导出文件名: ").strip()
        if args.output:
            print("⚠ 警告：将导出明文密码！")
            confirm = input("确认导出？(y/n): ").lower()
            if confirm == 'y':
                export_entries(master_password, args.output)
        else:
            print("✗ 请输入文件名")


if __name__ == '__main__':
    main()
