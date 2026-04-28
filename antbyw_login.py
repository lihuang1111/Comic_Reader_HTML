import urllib.request
import urllib.parse
import http.cookiejar
import re
import sys
import os

def login(username, password):
    cookie_file = 'cookies_antbyw.txt'
    # 使用 MozillaCookieJar 以生成兼容的 Netscape 格式
    cookie_jar = http.cookiejar.MozillaCookieJar(cookie_file)
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))
    
    user_agent = (
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )
    opener.addheaders = [('User-Agent', user_agent)]
    
    print(f"正在尝试登录用户: {username} ...")
    
    try:
        # 1. 获取登录页面的 formhash
        login_page_url = 'https://www.antbyw.com/member.php?mod=logging&action=login'
        with opener.open(login_page_url) as response:
            content = response.read().decode('utf-8', errors='ignore')
            fh_match = re.search(r'name="formhash" value="([a-f0-9]+)"', content)
            if not fh_match:
                print("错误: 无法在登录页面找到 formhash")
                return False
            formhash = fh_match.group(1)
        
        # 2. 提交登录请求
        # Discuz! 的登录接口通常需要这些参数
        login_api = 'https://www.antbyw.com/member.php?mod=logging&action=login&loginsubmit=yes&inajax=1'
        payload = {
            'username': username,
            'password': password,
            'formhash': formhash,
            'loginsubmit': 'yes'
        }
        data = urllib.parse.urlencode(payload).encode('utf-8')
        
        with opener.open(login_api, data=data) as response:
            res_content = response.read().decode('utf-8', errors='ignore')
            
            # 检查登录是否成功
            if '欢迎您回来' in res_content or 'window.location.href' in res_content:
                print("登录成功！")
                # 保存 Cookie
                cookie_jar.save(ignore_discard=True, ignore_expires=True)
                print(f"已生成 {cookie_file}")
                return True
            else:
                # 检查是否由于验证码或密码错误失败
                if '验证码' in res_content:
                    print("登录失败: 触发了验证码，请手动导出 cookies.txt")
                else:
                    print("登录失败: 账号或密码可能错误，或者服务器拒绝请求。")
                    # print(res_content) # 调试时可开启
                return False
                
    except Exception as e:
        print(f"登录过程中出现异常: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("使用方法: python3 antbyw_login.py <用户名> <密码>")
    else:
        login(sys.argv[1], sys.argv[2])
