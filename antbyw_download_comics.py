import os
import re
import json
import urllib.request
import urllib.parse
import time
import sys
import zipfile
import shutil

# --- 基础配置 ---
COOKIE_FILES = ['cookies.txt', 'cookies_antbyw.txt']
BASE_URL = 'https://www.antbyw.com/'
USER_AGENT = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
    'AppleWebKit/537.36 (KHTML, like Gecko) '
    'Chrome/120.0.0.0 Safari/537.36'
)


def load_cookies(cookie_file):
    """从 cookies.txt 加载 Discuz! 会话 Cookie。"""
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
    """解压 ZIP 文件并处理可能产生的冗余一级目录。"""
    try:
        if not zipfile.is_zipfile(zip_path):
            return False
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_path)

        # 检查是否产生了一级冗余目录
        # 获取解压后的所有内容，排除掉当前的 zip 文件和隐藏文件
        zip_file_name = os.path.basename(zip_path)
        content = [
            f for f in os.listdir(extract_path)
            if not f.startswith('.') and f != zip_file_name
        ]

        if len(content) == 1:
            sub_path = os.path.join(extract_path, content[0])
            if os.path.isdir(sub_path):
                # 将子目录内容上移
                for item in os.listdir(sub_path):
                    shutil.move(
                        os.path.join(sub_path, item),
                        os.path.join(extract_path, item)
                    )
                # 删除现在的空子目录
                os.rmdir(sub_path)
        return True
    except Exception as e:
        print(f"解压处理出错: {e}")
        return False


def download_file(url, save_path, cookie_str, referer):
    """下载文件并显示进度，包含基本的文件大小校验。"""
    req = urllib.request.Request(url)
    req.add_header('User-Agent', USER_AGENT)
    req.add_header('Cookie', cookie_str)
    req.add_header('Referer', referer)

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            total_size = int(response.info().get('Content-Length', 0))
            downloaded = 0
            with open(save_path, 'wb') as out_file:
                while True:
                    chunk = response.read(1024 * 128)  # 128KB chunks
                    if not chunk:
                        break
                    out_file.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = downloaded * 100 // total_size
                        sys.stdout.write(
                            f"\r    -> 下载中: {percent}% "
                            f"[{downloaded}/{total_size} bytes]"
                        )
                        sys.stdout.flush()

            # 校验逻辑：检查下载是否完整
            if total_size > 0 and downloaded < total_size:
                print(f"\n    -> 警告: 下载不完整 ({downloaded}/{total_size})")
                return False

            if downloaded <= 65536:  # 恰好 64KB 或更小，通常是损坏的
                print(f"\n    -> 警告: 文件大小异常 ({downloaded} bytes)")
                return False

            print("\n    -> 下载完成")
        return True
    except Exception as e:
        print(f"\n    -> 下载失败: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("使用方法: python3 antbyw_download_comics.py <URL>")
        print(
            "例如: python3 antbyw_download_comics.py "
            "'https://www.antbyw.com/plugin.php?id=jameson_manhua&c=index&a=bofang&kuid=169390'"
        )
        return

    target_url = sys.argv[1]
    
    # 查找可用的 Cookie 文件
    cookie_dict = {}
    used_cookie_file = None
    for cf in COOKIE_FILES:
        if os.path.exists(cf):
            cookie_dict = load_cookies(cf)
            if cookie_dict:
                used_cookie_file = cf
                break
    
    if not cookie_dict:
        print(f"未找到有效 Cookie，请确认 {COOKIE_FILES} 之一存在且包含登录信息")
        return
    
    print(f"加载 Cookie 成功 (源: {used_cookie_file})")
    cookie_str = "; ".join([f"{k}={v}" for k, v in cookie_dict.items()])

    # 提取 kuid 用于区分缓存页面
    kuid_match = re.search(r'kuid=(\d+)', target_url)
    if not kuid_match:
        print("无效的 URL，未找到 kuid")
        return
    kuid = kuid_match.group(1)
    cache_page = f"page_{kuid}.html"

    # 获取页面内容
    print(f"正在获取/加载页面: {target_url}...")
    if not os.path.exists(cache_page):
        req = urllib.request.Request(target_url)
        req.add_header('User-Agent', USER_AGENT)
        req.add_header('Cookie', cookie_str)
        try:
            with urllib.request.urlopen(req) as response:
                html = response.read().decode('utf-8', errors='ignore')
                with open(cache_page, 'w', encoding='utf-8') as f:
                    f.write(html)
        except Exception as e:
            print(f"获取页面失败: {e}")
            return
    else:
        with open(cache_page, 'r', encoding='utf-8', errors='ignore') as f:
            html = f.read()

    # 解析漫画信息
    title_match = re.search(r'<title>([^<]*)', html)
    comic_name = re.sub(
        r'[\\/:*?"<>|]', '_',
        title_match.group(1).split('_')[0].strip()
    ) if title_match else f"Comic_{kuid}"

    fh_match = re.search(r'formhash=([a-f0-9]+)', html)
    formhash = fh_match.group(1) if fh_match else None

    if not formhash:
        print("错误: 无法获取 formhash，可能 Cookie 已失效。")
        return

    print(f"漫画: {comic_name}")

    # 提取所有章节下载链接
    pattern = r"dl\('[^']+', this, '(\d+)'\).*?title=\"([^\"]*)\""
    matches = re.findall(pattern, html, re.DOTALL)

    chapters = []
    for zjid, full_title in matches:
        if "卷" in full_title:
            continue  # 过滤单行本，只下“单话”
        chapter_name = full_title.split('_')[-1] if '_' in full_title else full_title
        chapters.append({
            'zjid': zjid,
            'full_title': full_title,
            'chapter_name': chapter_name
        })

    chapters.reverse()  # 从第一话开始
    total = len(chapters)
    if total == 0:
        print("未发现可下载的单话章节。")
        return
    print(f"共发现 {total} 个单话章节。")

    ajax_base = f"{BASE_URL}plugin.php?id=jameson_manhua:ajax&inajax=1"
    ajax_url_with_fh = f"{ajax_base}&formhash={formhash}"

    for i, chapter in enumerate(chapters, 1):
        chapter_dir = f"download/{comic_name}/{chapter['chapter_name']}"
        os.makedirs(chapter_dir, exist_ok=True)
        zip_path = os.path.join(chapter_dir, f"{chapter['chapter_name']}.zip")

        print(f"[{i}/{total}] 正在处理: {chapter['chapter_name']}")

        # 跳过已解压的目录
        has_images = any(
            f.lower().endswith(('.jpg', '.png', '.webp'))
            for f in os.listdir(chapter_dir)
        )
        if has_images:
            print("    -> 已解压，跳过")
            continue

        if not os.path.exists(zip_path) or os.path.getsize(zip_path) < 1000:
            payload = {
                'optype': 'check_dl',
                'file_name': chapter['full_title'],
                'zjid': chapter['zjid'],
                'formhash': formhash
            }
            post_data = urllib.parse.urlencode(payload).encode('utf-8')

            req = urllib.request.Request(ajax_url_with_fh, data=post_data)
            req.add_header('User-Agent', USER_AGENT)
            req.add_header('Cookie', cookie_str)
            req.add_header('Referer', target_url)
            req.add_header('X-Requested-With', 'XMLHttpRequest')
            req.add_header('Content-Type', 'application/x-www-form-urlencoded')

            try:
                with urllib.request.urlopen(req) as response:
                    res_raw = response.read().decode('utf-8')

                if "<![CDATA[" in res_raw:
                    res_raw = re.sub(r'.*?<!\[CDATA\[', '', res_raw, flags=re.DOTALL)
                    res_raw = re.sub(r'\]\]>.*', '', res_raw, flags=re.DOTALL)

                res_json = json.loads(res_raw.strip())

                if res_json.get('code') == 3 and res_json.get('msg'):
                    dl_url = res_json['msg']
                    final_url = f"{dl_url}?n={urllib.parse.quote(chapter['full_title'])}"

                    success = False
                    for attempt in range(3):
                        if download_file(final_url, zip_path, cookie_str, target_url):
                            success = True
                            break
                        else:
                            print(f"    -> 尝试 {attempt + 1} 失败，准备重试...")
                            time.sleep(3)

                    if not success:
                        continue
                else:
                    msg = res_json.get('msg', '未知错误')
                    print(f"    -> 无法下载: {msg}")
                    if res_json.get('code') == 2:
                        break
                    continue
            except Exception as e:
                print(f"    -> 获取下载地址时出错: {e}")
                continue

        # 解压并删除 zip
        if os.path.exists(zip_path):
            print("    -> 正在解压...")
            if unzip_file(zip_path, chapter_dir):
                print("    -> 解压完成")
                os.remove(zip_path)
            else:
                print("    -> 解压失败")

        time.sleep(1.5)

    # 清理临时页面缓存
    if os.path.exists(cache_page):
        os.remove(cache_page)
        print(f"已清理临时缓存文件: {cache_page}")


if __name__ == "__main__":
    main()
