import os
import re
import json
import urllib.request
import urllib.parse
import time
import sys
import zipfile

# --- 配置 ---
COOKIE_FILE = 'cookies.txt'
LOGGED_IN_PAGE = 'page_logged_in.html'
BASE_URL = 'https://www.antbyw.com/'
USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
COMIC_PAGE_URL = 'https://www.antbyw.com/plugin.php?id=jameson_manhua&c=index&a=bofang&kuid=173282'

def load_cookies(cookie_file):
    cookies = {}
    if not os.path.exists(cookie_file):
        return cookies
    try:
        with open(cookie_file, 'r') as f:
            for line in f:
                if line.startswith('#HttpOnly_'):
                    line = line[len('#HttpOnly_'):]
                elif line.startswith('#'):
                    continue
                if line.strip():
                    parts = line.split('\t')
                    if len(parts) >= 7 and 'antbyw.com' in parts[0]:
                        cookies[parts[5]] = parts[6].strip()
    except Exception as e:
        print(f"加载 Cookie 失败: {e}")
    return cookies

def unzip_file(zip_path, extract_path):
    try:
        if not zipfile.is_zipfile(zip_path):
            return False
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
        return True
    except:
        return False

def download_file(url, save_path, cookie_str):
    req = urllib.request.Request(url)
    req.add_header('User-Agent', USER_AGENT)
    req.add_header('Cookie', cookie_str)
    req.add_header('Referer', COMIC_PAGE_URL)
    
    try:
        with urllib.request.urlopen(req) as response:
            total_size = int(response.info().get('Content-Length', 0))
            downloaded = 0
            with open(save_path, 'wb') as out_file:
                while True:
                    chunk = response.read(1024 * 64)
                    if not chunk: break
                    out_file.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = downloaded * 100 // total_size
                        sys.stdout.write(f"\r    -> 下载中: {percent}% [{downloaded}/{total_size} bytes]")
                        sys.stdout.flush()
            print("\n    -> 下载完成")
        return True
    except Exception as e:
        print(f"\n    -> 下载失败: {e}")
        return False

def main():
    cookie_dict = load_cookies(COOKIE_FILE)
    if not cookie_dict:
        print("未找到有效 Cookie，请确认已登录")
        return
    cookie_str = "; ".join([f"{k}={v}" for k, v in cookie_dict.items()])
    
    # 如果本地没有页面，先抓取一个
    if not os.path.exists(LOGGED_IN_PAGE):
        print(f"正在抓取漫画页面...")
        req = urllib.request.Request(COMIC_PAGE_URL)
        req.add_header('User-Agent', USER_AGENT)
        req.add_header('Cookie', cookie_str)
        with urllib.request.urlopen(req) as response:
            html = response.read().decode('utf-8', errors='ignore')
            with open(LOGGED_IN_PAGE, 'w', encoding='utf-8') as f:
                f.write(html)
    else:
        with open(LOGGED_IN_PAGE, 'r', encoding='utf-8', errors='ignore') as f:
            html = f.read()
    
    title_match = re.search(r'<title>([^<]*)', html)
    comic_name = re.sub(r'[\\/:*?"<>|]', '_', title_match.group(1).split('_')[0].strip()) if title_match else "Unknown"
    
    fh_match = re.search(r'formhash=([a-f0-9]+)', html)
    formhash = fh_match.group(1) if fh_match else None
    
    if not formhash:
        print("错误: 无法获取 formhash，可能 Cookie 已过期")
        return
        
    print(f"漫画: {comic_name}")
    
    pattern = r"dl\('[^']+', this, '(\d+)'\).*?title=\"([^\"]*)\""
    matches = re.findall(pattern, html, re.DOTALL)
    
    chapters = []
    for zjid, full_title in matches:
        if "卷" in full_title: continue
        chapter_name = full_title.split('_')[-1] if '_' in full_title else full_title
        chapters.append({'zjid': zjid, 'full_title': full_title, 'chapter_name': chapter_name})
    
    chapters.reverse()
    total = len(chapters)
    print(f"共发现 {total} 个单话章节。")
    
    for i, chapter in enumerate(chapters, 1):
        chapter_dir = f"download/{comic_name}/{chapter['chapter_name']}"
        os.makedirs(chapter_dir, exist_ok=True)
        zip_path = os.path.join(chapter_dir, f"{chapter['chapter_name']}.zip")
        
        print(f"[{i}/{total}] 正在处理: {chapter['chapter_name']}")
        
        # 检查是否已经解压 (如果目录下有图片文件则认为已解压)
        has_images = any(f.lower().endswith(('.jpg', '.png', '.webp')) for f in os.listdir(chapter_dir))
        if has_images:
            print(f"    -> 已解压，跳过")
            continue

        if not os.path.exists(zip_path) or os.path.getsize(zip_path) < 1000:
            payload = {
                'optype': 'check_dl',
                'file_name': chapter['full_title'],
                'zjid': chapter['zjid'],
                'formhash': formhash
            }
            post_data = urllib.parse.urlencode(payload).encode('utf-8')
            ajax_url = f"{BASE_URL}plugin.php?id=jameson_manhua:ajax&inajax=1&formhash={formhash}"
            
            req = urllib.request.Request(ajax_url, data=post_data)
            req.add_header('User-Agent', USER_AGENT)
            req.add_header('Cookie', cookie_str)
            req.add_header('Referer', COMIC_PAGE_URL)
            req.add_header('X-Requested-With', 'XMLHttpRequest')
            req.add_header('Content-Type', 'application/x-www-form-urlencoded')
            
            try:
                with urllib.request.urlopen(req) as response:
                    res_raw = response.read().decode('utf-8')
                if "<root>" in res_raw:
                    res_raw = re.sub(r'<root>.*<!\[CDATA\[', '', res_raw, flags=re.DOTALL)
                    res_raw = re.sub(r'\]\]>.*</root>', '', res_raw, flags=re.DOTALL)
                res_json = json.loads(res_raw.strip())
                
                if res_json.get('code') == 3 and res_json.get('msg'):
                    dl_url = res_json['msg']
                    final_url = f"{dl_url}?n={urllib.parse.quote(chapter['full_title'])}"
                    if not download_file(final_url, zip_path, cookie_str):
                        continue
                else:
                    print(f"    -> 无法下载: {res_json.get('msg')}")
                    if res_json.get('code') == 2: break
                    continue
            except Exception as e:
                print(f"    -> 错误: {e}")
                continue

        # 下载后解压
        if os.path.exists(zip_path):
            print(f"    -> 正在解压...")
            if unzip_file(zip_path, chapter_dir):
                print(f"    -> 解压完成")
                # os.remove(zip_path) # 可选：解压后删除 zip
            else:
                print(f"    -> 解压失败")
            
        time.sleep(1.5)

if __name__ == "__main__":
    main()
