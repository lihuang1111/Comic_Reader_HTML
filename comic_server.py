import os
import json
import re
import http.server
import socketserver
import urllib.parse

PORT = 8000

def natural_sort_key(s):
    """实现自然排序"""
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split('([0-9]+)', s)]

def scan_comics(base_dir='download'):
    """扫描目录并生成数据结构"""
    comics_data = {}
    if not os.path.exists(base_dir):
        os.makedirs(base_dir, exist_ok=True)
        return {}

    for comic_name in sorted(os.listdir(base_dir)):
        comic_path = os.path.join(base_dir, comic_name)
        if not os.path.isdir(comic_path) or comic_name.startswith('.'):
            continue

        comics_data[comic_name] = {}
        chapters = sorted(os.listdir(comic_path), key=natural_sort_key)
        for chapter_name in chapters:
            chapter_path = os.path.join(comic_path, chapter_name)
            if not os.path.isdir(chapter_path):
                continue
            
            images = []
            for img in sorted(os.listdir(chapter_path), key=natural_sort_key):
                if img.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                    # 使用 URL 编码处理特殊字符（如 &）
                    rel_path = f"download/{urllib.parse.quote(comic_name)}/{urllib.parse.quote(chapter_name)}/{urllib.parse.quote(img)}"
                    images.append(rel_path)
            
            if images:
                comics_data[comic_name][chapter_name] = images

    return comics_data

def update_json():
    """更新本地 JSON 文件"""
    data = scan_comics()
    with open('comics_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return data

class ComicHandler(http.server.SimpleHTTPRequestHandler):
    """自定义请求处理器，处理刷新接口"""
    def do_GET(self):
        if self.path == '/api/refresh':
            print("正在刷新索引...")
            update_json()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success"}).encode())
        else:
            # 其他请求交由基类处理（提供文件服务）
            super().do_GET()

class ThreadedHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    """支持多线程的 HTTP 服务器"""
    pass

def run_server():
    # 启动前先刷新一次
    update_json()

    # 允许端口复用
    socketserver.TCPServer.allow_reuse_address = True
    try:
        with ThreadedHTTPServer(("", PORT), ComicHandler) as httpd:
            print(f"漫画阅读器已启动: http://localhost:{PORT}/reader.html")
            print("点击网页上的刷新按钮可自动更新目录。")
            print("按下 Ctrl+C 可停止服务器。")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n正在停止服务器...")
        # 此处不需要显式关闭，with 语句会自动处理
        print("服务器已安全退出。")


if __name__ == "__main__":
    run_server()
