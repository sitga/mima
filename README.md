# 本地密码管理器

一个纯命令行本地密码管理器工具，使用 Python 内置标准库实现，无需 GUI、无需网页、仅终端运行。功能完整、简洁实用、中等复杂度。

## 特性

- **纯命令行运行** - 无需图形界面，终端即可操作
- **本地加密存储** - 使用 SHA256 + XOR 加密算法保护数据
- **主密码保护** - 单主密码解锁所有数据
- **输入隐藏** - 密码输入时自动隐藏，保护隐私
- **全平台兼容** - 仅使用 Python 标准库，Windows/macOS/Linux 通用
- **零依赖** - 无需安装任何第三方包

## 项目结构

```
.
├── password_manager.py    # 主程序文件
├── .master_hash          # 主密码哈希文件（自动创建）
├── passwords.dat         # 加密数据文件（自动创建）
└── README.md             # 使用说明
```

## 核心功能

1. **主密码验证** - 首次运行设置主密码，后续解锁使用
2. **账号密码增删查** - 添加、删除、查看、搜索账号密码
3. **本地加密存储** - 所有数据本地加密保存
4. **数据文件管理** - 自动管理数据文件，无需手动操作

## 运行方式

### 基本运行

```bash
python password_manager.py
```

### 查看帮助

```bash
python password_manager.py --help
```

## 使用示例

### 首次运行

首次运行时需要设置主密码：

```bash
$ python password_manager.py
首次运行，请设置主密码
设置主密码 (至少6个字符):
确认主密码:
主密码设置成功！
解锁成功！

==================================================
       本地密码管理器 - 交互模式
==================================================
输入 'help' 查看帮助，输入 'exit' 退出

pm>
```

### 交互模式命令

进入交互模式后，可以使用以下命令：

```
pm> help        # 显示帮助
pm> add         # 添加新账号
pm> list        # 列出所有账号
pm> get         # 查看指定账号密码
pm> search      # 搜索账号
pm> delete      # 删除账号
pm> changepw    # 修改主密码
pm> clear       # 清屏
pm> exit        # 退出程序
```

### 命令行快速操作

```bash
# 添加新账号
python password_manager.py -a -n github -u myusername -p mypassword --url github.com

# 列出所有账号
python password_manager.py -l

# 查看指定账号
python password_manager.py -g -n github

# 搜索账号
python password_manager.py -s -k google

# 删除账号
python password_manager.py -d -n github

# 修改主密码
python password_manager.py --changepw
```

## 完整运行示例

### 示例 1：交互模式添加账号

```bash
$ python password_manager.py
请输入主密码:
解锁成功！

==================================================
       本地密码管理器 - 交互模式
==================================================
输入 'help' 查看帮助，输入 'exit' 退出

pm> add
账号名称: github
用户名: myusername
密码:
确认密码:
网址 (可选): github.com
备注 (可选): 个人GitHub账号
成功添加账号 'github'

pm> list

共 1 个账号:

名称   | 用户名       | 网址                           | 更新时间
-----------------------------------------------------------------
github | myusername | github.com                     | 2024-01-15 10:30:25

pm> get
请输入账号名称: github

==================================================
名称: github
用户名: myusername
密码: mypassword
网址: github.com
备注: 个人GitHub账号
创建时间: 2024-01-15 10:30:25
更新时间: 2024-01-15 10:30:25
==================================================

pm> exit
已退出密码管理器
```

### 示例 2：命令行快速操作

```bash
# 添加多个账号
$ python password_manager.py -a -n gmail -u user@gmail.com -p mygmailpass
请输入主密码:
解锁成功！
成功添加账号 'gmail'

$ python password_manager.py -a -n github -u devuser -p githubpass123 --url github.com
请输入主密码:
解锁成功！
成功添加账号 'github'

# 列出所有账号
$ python password_manager.py -l
请输入主密码:
解锁成功！

共 2 个账号:

名称   | 用户名            | 网址                           | 更新时间
------------------------------------------------------------------------
gmail  | user@gmail.com  |                                | 2024-01-15 10:35:10
github | devuser         | github.com                     | 2024-01-15 10:36:22

# 搜索账号
$ python password_manager.py -s -k git
请输入主密码:
解锁成功！

找到 1 个结果:

名称   | 用户名  | 网址
---------------------------
github | devuser | github.com

# 查看密码
$ python password_manager.py -g -n github
请输入主密码:
解锁成功！

==================================================
名称: github
用户名: devuser
密码: githubpass123
网址: github.com
创建时间: 2024-01-15 10:36:22
更新时间: 2024-01-15 10:36:22
==================================================
```

## 安全提示

1. **主密码安全** - 主密码用于加密所有数据，请务必牢记，丢失后无法恢复数据
2. **密码强度** - 建议设置复杂的主密码，至少8位以上，包含大小写字母、数字和符号
3. **文件保护** - `.master_hash` 和 `passwords.dat` 文件包含敏感信息，请妥善保管
4. **定期备份** - 建议定期备份 `passwords.dat` 文件，防止数据丢失
5. **不要在公共环境使用** - 避免在公共电脑或不受信任的环境中使用

## 技术实现

### 加密方案

- **主密码哈希**：使用 SHA256 对主密码进行哈希存储
- **数据加密**：使用 SHA256 派生密钥 + XOR 加密算法
- **数据存储**：JSON 格式序列化后加密存储

### 模块说明

- `CryptoManager` - 加密管理器，负责数据加密解密
- `PasswordManager` - 密码管理器，负责业务逻辑和数据管理
- `interactive_mode` - 交互式命令行界面
- `main` - 主函数，处理命令行参数

## 兼容性

- **Python 版本**：Python 3.6+
- **操作系统**：Windows、macOS、Linux
- **依赖**：仅使用 Python 标准库

## 文件说明

| 文件 | 说明 |
|------|------|
| `password_manager.py` | 主程序，包含完整功能代码 |
| `.master_hash` | 主密码哈希文件，用于验证主密码 |
| `passwords.dat` | 加密数据文件，存储所有账号密码 |

## 注意事项

1. 请勿手动修改 `.master_hash` 和 `passwords.dat` 文件
2. 如果忘记主密码，数据将无法恢复
3. 删除程序时建议同时删除数据文件以保护隐私
