# Ant搬运网漫画下载器 (Antbyw Comic Downloader)

这是一个用于自动下载 [Ant搬运网](https://www.antbyw.com/) 漫画单话章节的 Python 脚本。它支持自动解析章节、下载 ZIP 包、校验解压并清理临时文件。

## 功能特性

- **通用支持**：支持通过 URL 下载该站点内的任意漫画。
- **自动处理**：自动解析所有“单话”章节，跳过“单行本”卷。
- **进度显示**：实时显示下载百分比、已下载大小及总大小。
- **解压清理**：下载完成后自动解压到对应章节目录，并删除原始 ZIP 文件。
- **断点续传**：自动检测已下载并解压的章节，避免重复下载。

## 环境要求

- **Python 3.x**
- 仅使用 Python 标准库，无需安装第三方依赖。

## 准备工作

您需要获取 Ant搬运网的 Cookie 才能进行下载。有两种方式可以生成所需的文件：

### 方式 A：使用自动登录脚本（推荐）

运行以下命令自动生成 `cookies_antbyw.txt`：

```bash
python3 antbyw_login.py <用户名> <密码>
```

脚本会自动处理登录并保存 Cookie。下载脚本会自动优先查找 `cookies.txt`，如果不存在则使用 `cookies_antbyw.txt`。

### 方式 B：手动导出

1. **登录账号**：在浏览器中登录您的 Ant搬运网账号。
2. **导出 Cookie**：
   - 使用浏览器的开发者工具或插件（如 "Get cookies.txt"）导出该站点的 Cookie（Netscape 格式）。
   - 将导出的内容保存为项目根目录下的 `cookies.txt`。
   - 确保包含 `u0F3_2132_auth` 和 `u0F3_2132_saltkey` 字段。

## 使用方法

### 下载漫画

在终端运行以下命令：

```bash
python3 antbyw_download_comics.py '<漫画详情页URL>'
```

示例：
```bash
python3 antbyw_download_comics.py 'https://www.antbyw.com/plugin.php?id=jameson_manhua&c=index&a=bofang&kuid=173282'
```

### 阅读漫画

脚本附带了一个本地 Web 阅读器，方便浏览下载的漫画：

1. **启动服务器**：
   ```bash
   python3 comic_server.py
   ```
2. **访问阅读器**：在浏览器打开 `http://localhost:8000/reader.html`。
3. **自动刷新**：在网页上点击“刷新”按钮，服务器会自动重新扫描 `download` 目录并更新列表。

## 文件说明

- `antbyw_download_comics.py`: 核心下载脚本。
- `antbyw_login.py`: 自动登录并生成 Cookie 的脚本。
- `comic_server.py`: 本地 Web 服务端，负责扫描目录和提供接口。
- `reader.html`: 功能完整的 Web 端阅读器界面。
- `cookies.txt` / `cookies_antbyw.txt`: 存储登录会话信息（已被 `.gitignore` 忽略）。
- `download/`: 漫画图片存储目录。
- `page_<kuid>.html`: 脚本运行时生成的临时页面缓存。

## 注意事项

- **积分消耗**：下载操作会根据您的账户权限消耗站点积分（金钱），请确保账号有足够余额。
- **频率限制**：脚本内置了 1.5 秒的请求间隔以保护服务器，请勿过度频繁运行。
- **安全性**：请勿将您的 `cookies.txt` 文件分享给他人或提交到公共代码仓库。

## 许可证

仅供学习研究使用，请勿用于商业用途。
