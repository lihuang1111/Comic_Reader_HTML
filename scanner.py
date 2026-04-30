import os
import json
import re

def scan_comics(base_dir='download'):
    comics_data = {}
    if not os.path.exists(base_dir):
        print(f"目录 {base_dir} 不存在")
        return {}

    # 遍历漫画名目录
    for comic_name in sorted(os.listdir(base_dir)):
        comic_path = os.path.join(base_dir, comic_name)
        if not os.path.isdir(comic_path) or comic_name.startswith('.'):
            continue

        comics_data[comic_name] = {}
        
        # 遍历章节目录
        chapters = sorted(os.listdir(comic_path), key=lambda x: natural_sort_key(x))
        for chapter_name in chapters:
            chapter_path = os.path.join(comic_path, chapter_name)
            if not os.path.isdir(chapter_path):
                continue
            
            # 查找图片文件
            images = []
            for img in sorted(os.listdir(chapter_path), key=lambda x: natural_sort_key(x)):
                if img.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                    # 使用相对路径供网页加载
                    rel_path = os.path.join(base_dir, comic_name, chapter_name, img)
                    images.append(rel_path)
            
            if images:
                comics_data[comic_name][chapter_name] = images

    return comics_data

def natural_sort_key(s):
    """实现自然排序（如：第2话会在第10话之前）"""
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split('([0-9]+)', s)]

if __name__ == "__main__":
    data = scan_comics()
    with open('comics_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("已更新 comics_data.json")
