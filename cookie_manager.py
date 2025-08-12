from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import json
import time


class CookieManager:
    def __init__(self, driver):
        self.driver = driver

    def add_cookie(self, name, value, domain=None, path="/", secure=False):
        """添加单个Cookie"""
        cookie = {
            'name': name,
            'value': value,
            'path': path,
            'secure': secure
        }
        if domain:
            cookie['domain'] = domain
        self.driver.add_cookie(cookie)

    def add_cookies_from_dict(self, cookies_dict):
        """通过字典批量添加Cookie"""
        for name, value in cookies_dict.items():
            self.add_cookie(name, value)

    def add_cookies_from_json(self, file_path):
        """从JSON文件加载Cookie"""
        with open(file_path, 'r') as f:
            cookies = json.load(f)
            for cookie in cookies:
                self.driver.add_cookie(cookie)

    def save_cookies_to_json(self, file_path):
        """保存当前Cookies到JSON文件"""
        cookies = self.driver.get_cookies()
        with open(file_path, 'w') as f:
            json.dump(cookies, f, indent=4)

    def delete_all_cookies(self):
        """删除所有Cookies"""
        self.driver.delete_all_cookies()
        
    def add_cookies_from_string(self, cookie_string, domain=None):
        """从字符串格式解析并添加Cookie
        
        Args:
            cookie_string: 格式如 "name1=value1; name2=value2" 的Cookie字符串
            domain: Cookie的域名，如果不提供则使用当前网站域名
        """
        cookie_pairs = cookie_string.split('; ')
        for pair in cookie_pairs:
            if '=' in pair:
                name, value = pair.split('=', 1)  # 最多分割一次，避免值中包含等号的情况
                self.add_cookie(name, value, domain)


# 使用示例
if __name__ == "__main__":
    options = Options()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])  # 禁用自动化提示
    options.add_experimental_option("useAutomationExtension", False)  # 禁用扩展
    options.add_argument("--disable-blink-features=AutomationControlled")  # 隐藏自动化特征
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36")
    # 显式指定本地驱动路径（推荐）
    driver = webdriver.Chrome(service=Service(r'D:/Programming/Anaconda/chromedriver.exe'), options=options)
    driver.get("https://www.goofish.com")

    cm = CookieManager(driver)
    
    # 添加字符串格式的Cookie
    cookie_str = 'your_cookie'
    cm.add_cookies_from_string(cookie_str, domain='.goofish.com')

    time.sleep(2)
    # 刷新页面使Cookie生效
    driver.refresh()
    time.sleep(2)

    # 保存当前Cookies
    cm.save_cookies_to_json("cookies.json")

    driver.quit()
