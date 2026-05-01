# 本地漫画阅读器 & 下载器 (Comic Reader & Downloader)

这是一个轻量级的本地漫画管理工具，包含一个功能丰富的 **Web 阅读器** 和一个 **Ant搬运网下载器**。

## 🌟 主要功能：Web 阅读器

项目核心是一个基于浏览器的漫画阅读器，专为本地漫画目录优化，支持流畅的阅读体验。

### 阅读器特性
- **实时搜索**：侧边栏支持按名称快速过滤漫画。
- **章节切换**：自动识别漫画目录结构，轻松切换章节。
- **自定义缩放**：支持 10% - 200% 的图片缩放，适配各种屏幕。
- **极速扫描**：内置多线程 Python 服务端，点击“刷新”即可自动同步本地 `download` 目录的变化。
- **流畅交互**：响应式侧边栏、自定义滚动条以及优雅的过渡动画。

### 如何启动
1. **启动服务端**：
   ```bash
   python3 comic_server.py
   ```
2. **开始阅读**：
   在浏览器访问 [http://localhost:8000/reader.html](http://localhost:8000/reader.html)。

---

## 📥 扩展功能：Ant搬运网下载器

附带的脚本可以从 [Ant搬运网](https://www.antbyw.com/) 自动下载漫画章节。

### 下载器特性
- **通用支持**：支持通过 URL 下载该站点内的任意漫画。
- **自动处理**：解析章节、下载 ZIP、自动校验解压并清理临时文件。
- **断点续传**：自动检测已下载章节，避免重复下载及积分浪费。
- **进度显示**：实时显示下载百分比及大小。

### 准备工作 (Cookie 配置)
您需要获取站点的 Cookie 才能进行下载。有两种方式：

#### 方式 A：自动登录 (推荐)
运行以下命令自动生成 `cookies_antbyw.txt`：
```bash
python3 antbyw_login.py <用户名> <密码>
```

#### 方式 B：手动导出
1. 在浏览器登录后，使用插件导出 Netscape 格式的 Cookie。
2. 保存为项目根目录下的 `cookies.txt`（包含 `u0F3_2132_auth` 和 `u0F3_2132_saltkey`）。

### 使用方法
在终端运行：
```bash
python3 antbyw_download_comics.py '<漫画详情页URL>'
```
*示例：*
`python3 antbyw_download_comics.py 'https://www.antbyw.com/plugin.php?id=jameson_manhua&c=index&a=bofang&kuid=173282'`

---

## 📂 项目结构

- `comic_server.py`: **核心服务端**。负责多线程静态服务及索引扫描。
- `reader.html`: **核心前端**。美观、流畅的 Web 阅读器界面。
- `antbyw_download_comics.py`: 漫画下载工具脚本。
- `antbyw_login.py`: 下载器配套的登录工具。
- `download/`: 默认的漫画存储根目录。

## 🛠 环境要求
- **Python 3.x** (仅使用标准库，无需 `pip install`)

## ⚠️ 注意事项
- **积分消耗**：下载会消耗站点积分（金钱），请确保账号有足够余额。
- **频率限制**：脚本内置了请求间隔以保护服务器，请勿过度频繁运行。
- **隐私安全**：请勿分享或提交您的 `cookies.txt` 文件。

## 许可证
仅供个人学习研究使用。
