# 本地密码管理器

一个纯命令行的本地密码管理工具，使用 Python 标准库开发，无需安装额外依赖，全平台通用。

## 功能特性

### 核心功能
- ✅ **主密码验证** - 首次使用设置主密码，后续验证解锁
- ✅ **添加账号** - 保存站点、账号、密码、备注信息
- ✅ **查看密码** - 支持查看单个站点或特定账号
- ✅ **搜索账号** - 关键词搜索快速定位
- ✅ **删除密码** - 支持删除单个账号或整个站点
- ✅ **列出所有** - 表格化展示所有密码
- ✅ **导出功能** - 导出为 CSV 文件（带安全警告）

### 安全特性
- 🔒 **本地加密存储** - 使用 PBKDF2 密钥派生 + XOR 加密
- 🔒 **输入隐藏** - 密码输入时自动隐藏显示
- 🔒 **主密码哈希** - 主密码使用 PBKDF2-SHA256 哈希存储
- 🔒 **无网络传输** - 所有数据仅在本地存储

### 用户体验
- 💡 支持 `--help` 查看详细帮助
- 💡 表格化展示数据，清晰易读
- 💡 交互模式，操作更友好
- 💡 安全提示和警告信息

## 安装要求

- Python 3.6 或更高版本
- 仅使用标准库，无需安装额外依赖

## 快速开始

### 1. 查看帮助

```bash
python password_manager.py --help
```

### 2. 首次使用（设置主密码）

```bash
python password_manager.py
```

系统会提示：
```
==================================================
  首次使用 - 设置主密码
==================================================
⚠ 主密码将用于加密所有密码，请务必牢记！
⚠ 忘记主密码将无法恢复数据！

设置主密码: ******
确认主密码: ******
✓ 主密码设置成功！
```

### 3. 添加密码

**方式一：交互式添加**
```bash
python password_manager.py add
```

**方式二：命令行参数**
```bash
python password_manager.py add -s github -u myuser -p mypass -n "工作账号"
```

### 4. 查看密码

**列出所有密码**
```bash
python password_manager.py list
```

输出示例：
```
站点                 账号                 密码                 备注
---------------------------------------------------------------------------
github              myuser              mypass              工作账号
google              test@gmail.com      googlepass          
---------------------------------------------------------------------------
共 2 条记录
```

**查看指定站点**
```bash
python password_manager.py get -s github
```

**查看指定账号**
```bash
python password_manager.py get -s github -u myuser
```

### 5. 搜索密码

```bash
python password_manager.py search -k git
```

### 6. 删除密码

**删除指定账号**
```bash
python password_manager.py del -s github -u myuser
```

**删除整个站点**
```bash
python password_manager.py del -s github
```

### 7. 导出密码

```bash
python password_manager.py export -o backup.csv
```

⚠️ **警告**：导出文件包含明文密码，请妥善保管！

### 8. 交互模式

```bash
python password_manager.py
```

进入交互模式后可用命令：
- `add` - 添加新密码
- `list` - 列出所有密码
- `get` - 查看指定密码
- `del` - 删除密码
- `search` - 搜索密码
- `export` - 导出密码
- `help` - 查看帮助
- `quit` - 退出程序

## 命令行参数

| 参数 | 说明 |
|------|------|
| `command` | 操作命令：add/list/get/del/search/export/interactive |
| `-s, --site` | 站点名称 |
| `-u, --username` | 账号 |
| `-p, --password` | 密码（不推荐在命令行使用） |
| `-n, --notes` | 备注 |
| `-k, --keyword` | 搜索关键词 |
| `-o, --output` | 导出文件路径 |

## 文件说明

| 文件 | 说明 |
|------|------|
| `password_manager.py` | 主程序文件 |
| `passwords.json` | 数据文件（自动创建） |

## 安全提示

1. **主密码安全**
   - 请牢记主密码，忘记后将无法恢复数据
   - 主密码至少需要 6 个字符
   - 建议使用强密码

2. **数据备份**
   - 定期备份 `passwords.json` 文件
   - 备份文件同样需要主密码才能解密

3. **使用环境**
   - 不要在不安全的电脑上使用
   - 不要在公共电脑上保存密码文件

4. **导出警告**
   - 导出文件包含明文密码
   - 导出后请妥善保管或及时删除

## 技术实现

### 加密算法
- **密钥派生**：PBKDF2-HMAC-SHA256（100,000 次迭代）
- **数据加密**：XOR 加密（密钥来自主密码派生）
- **密码哈希**：PBKDF2-HMAC-SHA256

### 依赖库
仅使用 Python 标准库：
- `json` - 数据存储
- `argparse` - 命令行参数解析
- `hashlib` - 加密哈希
- `getpass` - 密码输入隐藏
- `os` - 系统操作

### 跨平台支持
- ✅ Windows
- ✅ Linux
- ✅ macOS

## 使用示例

### 完整工作流程

```bash
# 1. 首次使用，设置主密码
$ python password_manager.py
设置主密码: MySecret123
确认主密码: MySecret123
✓ 主密码设置成功！

# 2. 添加几个密码
$ python password_manager.py add -s github -u developer -p gitpass123 -n "工作账号"
✓ 已保存: github - developer

$ python password_manager.py add -s google -u me@gmail.com -p googlepass -n "个人邮箱"
✓ 已保存: google - me@gmail.com

$ python password_manager.py add -s taobao -u buyer -p taobaopass
✓ 已保存: taobao - buyer

# 3. 列出所有密码
$ python password_manager.py list
主密码: MySecret123

站点                 账号                 密码                 备注
---------------------------------------------------------------------------
github              developer           gitpass123          工作账号
google              me@gmail.com        googlepass          个人邮箱
taobao              buyer               taobaopass          
---------------------------------------------------------------------------
共 3 条记录

# 4. 搜索包含 "git" 的记录
$ python password_manager.py search -k git
主密码: MySecret123

站点                 账号                 密码                 备注
---------------------------------------------------------------------------
github              developer           gitpass123          工作账号
---------------------------------------------------------------------------
共 1 条记录

# 5. 查看指定站点的密码
$ python password_manager.py get -s github
主密码: MySecret123

==================================================
站点: github
账号: developer
密码: gitpass123
备注: 工作账号
==================================================

# 6. 删除密码
$ python password_manager.py del -s taobao -u buyer
主密码: MySecret123
✓ 已删除: taobao - buyer
```

## 常见问题

**Q: 忘记主密码怎么办？**
A: 很遗憾，主密码无法找回。所有数据都经过加密，没有主密码无法解密。建议定期备份 `passwords.json` 文件并牢记主密码。

**Q: 数据文件可以复制到其他电脑吗？**
A: 可以。只需复制 `passwords.json` 文件到新电脑，使用相同的主密码即可访问。

**Q: 加密强度如何？**
A: 使用 PBKDF2-HMAC-SHA256 进行密钥派生，100,000 次迭代，安全性较高。但对于极其敏感的数据，建议使用专业密码管理器。

**Q: 可以多个用户共享吗？**
A: 可以，但需要共享主密码。建议每人使用独立的数据文件和主密码。

## 许可证

本项目仅供学习和个人使用。

## 贡献

欢迎提交 Issue 和 Pull Request！
