#!/usr/bin/env python3
"""
本地密码管理器 - 纯命令行工具
使用Python标准库实现，无需额外依赖
"""

import os
import sys
import json
import hashlib
import getpass
import argparse
from datetime import datetime


class CryptoManager:
    """简单的加密管理器 - 使用XOR+哈希实现"""

    def __init__(self, master_password: str):
        self.key = hashlib.sha256(master_password.encode()).digest()

    def encrypt(self, data: str) -> str:
        """加密字符串数据"""
        data_bytes = data.encode('utf-8')
        encrypted = bytearray()
        for i, byte in enumerate(data_bytes):
            encrypted.append(byte ^ self.key[i % len(self.key)])
        return encrypted.hex()

    def decrypt(self, hex_data: str) -> str:
        """解密字符串数据"""
        try:
            encrypted = bytearray.fromhex(hex_data)
            decrypted = bytearray()
            for i, byte in enumerate(encrypted):
                decrypted.append(byte ^ self.key[i % len(self.key)])
            return decrypted.decode('utf-8')
        except Exception:
            return None


class PasswordManager:
    """密码管理器主类"""

    DATA_FILE = "passwords.dat"
    MASTER_HASH_FILE = ".master_hash"

    def __init__(self):
        self.crypto = None
        self.data = {}
        self.unlocked = False

    def _get_master_hash_path(self) -> str:
        """获取主密码哈希文件路径"""
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), self.MASTER_HASH_FILE)

    def _get_data_path(self) -> str:
        """获取数据文件路径"""
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), self.DATA_FILE)

    def _hash_password(self, password: str) -> str:
        """计算密码哈希"""
        return hashlib.sha256(password.encode()).hexdigest()

    def is_first_run(self) -> bool:
        """检查是否是首次运行"""
        return not os.path.exists(self._get_master_hash_path())

    def setup_master_password(self, password: str) -> bool:
        """设置主密码"""
        if len(password) < 6:
            print("错误: 主密码至少需要6个字符")
            return False

        password_hash = self._hash_password(password)
        try:
            with open(self._get_master_hash_path(), 'w') as f:
                f.write(password_hash)
            self.crypto = CryptoManager(password)
            self._save_data()
            self.unlocked = True
            return True
        except Exception as e:
            print(f"设置主密码失败: {e}")
            return False

    def unlock(self, password: str) -> bool:
        """解锁密码管理器"""
        try:
            with open(self._get_master_hash_path(), 'r') as f:
                stored_hash = f.read().strip()

            if self._hash_password(password) == stored_hash:
                self.crypto = CryptoManager(password)
                self._load_data()
                self.unlocked = True
                return True
            return False
        except Exception as e:
            print(f"解锁失败: {e}")
            return False

    def _save_data(self):
        """保存加密数据到文件"""
        if not self.crypto:
            return

        encrypted_data = self.crypto.encrypt(json.dumps(self.data))
        with open(self._get_data_path(), 'w') as f:
            f.write(encrypted_data)

    def _load_data(self):
        """从文件加载加密数据"""
        data_path = self._get_data_path()
        if not os.path.exists(data_path):
            self.data = {}
            return

        try:
            with open(data_path, 'r') as f:
                encrypted_data = f.read()

            decrypted = self.crypto.decrypt(encrypted_data)
            if decrypted is None:
                print("错误: 数据解密失败，主密码可能已更改")
                self.data = {}
            else:
                self.data = json.loads(decrypted)
        except Exception as e:
            print(f"加载数据失败: {e}")
            self.data = {}

    def add_entry(self, name: str, username: str, password: str, url: str = "", notes: str = "") -> bool:
        """添加密码条目"""
        if not self.unlocked:
            print("错误: 请先解锁密码管理器")
            return False

        if name in self.data:
            print(f"警告: '{name}' 已存在，将被覆盖")

        self.data[name] = {
            "username": username,
            "password": password,
            "url": url,
            "notes": notes,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self._save_data()
        return True

    def delete_entry(self, name: str) -> bool:
        """删除密码条目"""
        if not self.unlocked:
            print("错误: 请先解锁密码管理器")
            return False

        if name not in self.data:
            print(f"错误: 未找到 '{name}'")
            return False

        del self.data[name]
        self._save_data()
        return True

    def get_entry(self, name: str) -> dict:
        """获取单个密码条目"""
        if not self.unlocked:
            print("错误: 请先解锁密码管理器")
            return None

        return self.data.get(name)

    def search_entries(self, keyword: str) -> dict:
        """搜索密码条目"""
        if not self.unlocked:
            print("错误: 请先解锁密码管理器")
            return {}

        results = {}
        keyword_lower = keyword.lower()
        for name, entry in self.data.items():
            if (keyword_lower in name.lower() or
                keyword_lower in entry.get("username", "").lower() or
                keyword_lower in entry.get("url", "").lower() or
                keyword_lower in entry.get("notes", "").lower()):
                results[name] = entry
        return results

    def list_all(self) -> dict:
        """列出所有密码条目"""
        if not self.unlocked:
            print("错误: 请先解锁密码管理器")
            return {}

        return self.data

    def change_master_password(self, new_password: str) -> bool:
        """修改主密码"""
        if not self.unlocked:
            print("错误: 请先解锁密码管理器")
            return False

        if len(new_password) < 6:
            print("错误: 新密码至少需要6个字符")
            return False

        # 重新加密所有数据
        old_crypto = self.crypto
        new_crypto = CryptoManager(new_password)

        # 更新加密器并保存
        self.crypto = new_crypto
        self._save_data()

        # 更新主密码哈希
        password_hash = self._hash_password(new_password)
        with open(self._get_master_hash_path(), 'w') as f:
            f.write(password_hash)

        return True


def print_table(headers: list, rows: list):
    """打印简单表格"""
    if not rows:
        return

    # 计算每列宽度
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    # 打印表头
    header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    print(header_line)
    print("-" * len(header_line))

    # 打印数据行
    for row in rows:
        print(" | ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row)))


def print_entry_details(name: str, entry: dict, show_password: bool = False):
    """打印条目详情"""
    print(f"\n{'='*50}")
    print(f"名称: {name}")
    print(f"用户名: {entry.get('username', '')}")
    if show_password:
        print(f"密码: {entry.get('password', '')}")
    else:
        print(f"密码: {'*' * len(entry.get('password', ''))}")
    if entry.get('url'):
        print(f"网址: {entry.get('url', '')}")
    if entry.get('notes'):
        print(f"备注: {entry.get('notes', '')}")
    print(f"创建时间: {entry.get('created_at', '')}")
    print(f"更新时间: {entry.get('updated_at', '')}")
    print(f"{'='*50}\n")


def interactive_mode(pm: PasswordManager):
    """交互式模式"""
    print("\n" + "="*50)
    print("       本地密码管理器 - 交互模式")
    print("="*50)
    print("输入 'help' 查看帮助，输入 'exit' 退出\n")

    while True:
        try:
            command = input("pm> ").strip().lower()

            if command == "exit" or command == "quit":
                print("已退出密码管理器")
                break

            elif command == "help":
                print("\n可用命令:")
                print("  add     - 添加新账号")
                print("  list    - 列出所有账号")
                print("  get     - 查看指定账号密码")
                print("  search  - 搜索账号")
                print("  delete  - 删除账号")
                print("  changepw - 修改主密码")
                print("  clear   - 清屏")
                print("  help    - 显示此帮助")
                print("  exit    - 退出程序\n")

            elif command == "clear":
                os.system('cls' if os.name == 'nt' else 'clear')

            elif command == "add":
                name = input("账号名称: ").strip()
                if not name:
                    print("错误: 账号名称不能为空")
                    continue

                username = input("用户名: ").strip()
                password = getpass.getpass("密码: ")
                confirm = getpass.getpass("确认密码: ")

                if password != confirm:
                    print("错误: 两次输入的密码不一致")
                    continue

                url = input("网址 (可选): ").strip()
                notes = input("备注 (可选): ").strip()

                if pm.add_entry(name, username, password, url, notes):
                    print(f"成功添加账号 '{name}'")

            elif command == "list":
                entries = pm.list_all()
                if not entries:
                    print("暂无保存的账号")
                else:
                    print(f"\n共 {len(entries)} 个账号:\n")
                    rows = []
                    for name, entry in entries.items():
                        rows.append([
                            name,
                            entry.get('username', ''),
                            entry.get('url', '')[:30],
                            entry.get('updated_at', '')
                        ])
                    print_table(["名称", "用户名", "网址", "更新时间"], rows)
                    print()

            elif command == "get":
                name = input("请输入账号名称: ").strip()
                entry = pm.get_entry(name)
                if entry:
                    print_entry_details(name, entry, show_password=True)
                else:
                    print(f"未找到账号 '{name}'")

            elif command == "search":
                keyword = input("搜索关键词: ").strip()
                if not keyword:
                    print("错误: 搜索关键词不能为空")
                    continue

                results = pm.search_entries(keyword)
                if not results:
                    print(f"未找到包含 '{keyword}' 的账号")
                else:
                    print(f"\n找到 {len(results)} 个结果:\n")
                    rows = []
                    for name, entry in results.items():
                        rows.append([
                            name,
                            entry.get('username', ''),
                            entry.get('url', '')[:30]
                        ])
                    print_table(["名称", "用户名", "网址"], rows)
                    print()

            elif command == "delete":
                name = input("请输入要删除的账号名称: ").strip()
                confirm = input(f"确认删除 '{name}'? (yes/no): ").strip().lower()
                if confirm == "yes":
                    if pm.delete_entry(name):
                        print(f"已删除账号 '{name}'")
                else:
                    print("已取消删除")

            elif command == "changepw":
                new_password = getpass.getpass("请输入新主密码 (至少6个字符): ")
                confirm = getpass.getpass("确认新主密码: ")
                if new_password != confirm:
                    print("错误: 两次输入的密码不一致")
                    continue
                if pm.change_master_password(new_password):
                    print("主密码修改成功")

            elif command == "":
                continue

            else:
                print(f"未知命令: {command}")
                print("输入 'help' 查看可用命令")

        except KeyboardInterrupt:
            print("\n已退出密码管理器")
            break
        except EOFError:
            print("\n已退出密码管理器")
            break


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="本地密码管理器 - 安全存储您的账号密码",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s                    # 启动交互模式
  %(prog)s -a -n github       # 添加新账号
  %(prog)s -l                 # 列出所有账号
  %(prog)s -g -n github       # 查看指定账号
  %(prog)s -s -k google       # 搜索账号

安全提示:
  - 主密码用于加密所有数据，请妥善保管
  - 首次运行需要设置主密码
  - 所有数据存储在本地加密文件中
        """
    )

    parser.add_argument('-a', '--add', action='store_true',
                        help='添加新账号')
    parser.add_argument('-n', '--name', type=str,
                        help='账号名称')
    parser.add_argument('-u', '--username', type=str,
                        help='用户名')
    parser.add_argument('-p', '--password', type=str,
                        help='密码 (不指定则交互式输入)')
    parser.add_argument('--url', type=str, default='',
                        help='网址 (可选)')
    parser.add_argument('--notes', type=str, default='',
                        help='备注 (可选)')
    parser.add_argument('-l', '--list', action='store_true',
                        help='列出所有账号')
    parser.add_argument('-g', '--get', action='store_true',
                        help='查看指定账号详情')
    parser.add_argument('-s', '--search', action='store_true',
                        help='搜索账号')
    parser.add_argument('-k', '--keyword', type=str,
                        help='搜索关键词')
    parser.add_argument('-d', '--delete', action='store_true',
                        help='删除账号')
    parser.add_argument('--changepw', action='store_true',
                        help='修改主密码')

    args = parser.parse_args()

    pm = PasswordManager()

    # 首次运行设置主密码
    if pm.is_first_run():
        print("首次运行，请设置主密码")
        while True:
            master_pw = getpass.getpass("设置主密码 (至少6个字符): ")
            confirm = getpass.getpass("确认主密码: ")
            if master_pw != confirm:
                print("错误: 两次输入的密码不一致")
                continue
            if pm.setup_master_password(master_pw):
                print("主密码设置成功！")
                break
    else:
        # 验证主密码
        master_pw = getpass.getpass("请输入主密码: ")
        if not pm.unlock(master_pw):
            print("错误: 主密码错误")
            sys.exit(1)
        print("解锁成功！\n")

    # 处理命令行参数
    if args.add:
        if not args.name:
            print("错误: 添加账号需要指定名称 (-n)")
            sys.exit(1)

        username = args.username or input("用户名: ").strip()
        password = args.password or getpass.getpass("密码: ")
        url = args.url
        notes = args.notes

        if pm.add_entry(args.name, username, password, url, notes):
            print(f"成功添加账号 '{args.name}'")

    elif args.list:
        entries = pm.list_all()
        if not entries:
            print("暂无保存的账号")
        else:
            print(f"\n共 {len(entries)} 个账号:\n")
            rows = []
            for name, entry in entries.items():
                rows.append([
                    name,
                    entry.get('username', ''),
                    entry.get('url', '')[:30],
                    entry.get('updated_at', '')
                ])
            print_table(["名称", "用户名", "网址", "更新时间"], rows)
            print()

    elif args.get:
        if not args.name:
            print("错误: 查看账号需要指定名称 (-n)")
            sys.exit(1)

        entry = pm.get_entry(args.name)
        if entry:
            print_entry_details(args.name, entry, show_password=True)
        else:
            print(f"未找到账号 '{args.name}'")

    elif args.search:
        if not args.keyword:
            print("错误: 搜索需要指定关键词 (-k)")
            sys.exit(1)

        results = pm.search_entries(args.keyword)
        if not results:
            print(f"未找到包含 '{args.keyword}' 的账号")
        else:
            print(f"\n找到 {len(results)} 个结果:\n")
            rows = []
            for name, entry in results.items():
                rows.append([
                    name,
                    entry.get('username', ''),
                    entry.get('url', '')[:30]
                ])
            print_table(["名称", "用户名", "网址"], rows)
            print()

    elif args.delete:
        if not args.name:
            print("错误: 删除账号需要指定名称 (-n)")
            sys.exit(1)

        if pm.delete_entry(args.name):
            print(f"已删除账号 '{args.name}'")

    elif args.changepw:
        new_password = getpass.getpass("请输入新主密码 (至少6个字符): ")
        confirm = getpass.getpass("确认新主密码: ")
        if new_password != confirm:
            print("错误: 两次输入的密码不一致")
            sys.exit(1)
        if pm.change_master_password(new_password):
            print("主密码修改成功")

    else:
        # 无参数时进入交互模式
        interactive_mode(pm)


if __name__ == "__main__":
    main()
