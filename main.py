from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

from cookie_login import cookie_login
from cookie_manager import CookieManager
from logger_setup import setup_logger
from search_results import search_keyword, sendRequest, save_search_result

logger = setup_logger('GooFishCrawler')

if __name__ == "__main__":
    options = Options()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])  # 禁用自动化提示
    options.add_experimental_option("useAutomationExtension", False)  # 禁用扩展
    options.add_argument("--disable-blink-features=AutomationControlled")  # 隐藏自动化特征
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36")
    # 显式指定本地驱动路径（推荐）
    logger.info('打开了浏览器')
    driver = webdriver.Chrome(service=Service(r'D:/Programming/Anaconda/chromedriver.exe'), options=options)
    driver.get("https://www.goofish.com")

    # 添加字符串格式的Cookie
    cookie_str = 'your_cookie'
    logger.info('使用cookie登录')
    cookie_login(driver, cookie_str)
    # driver.refresh()

    # 输入搜索关键词
    # keyword = input("请你输入搜索关键词：\n")
    keyword = "笔记本"
    search_url = f"https://www.goofish.com/search?q={keyword}&spm=a21ybx.search.searchInput.0"
    search_keyword(keyword, driver, search_url)
    # pages参数说明，表示爬取的页数，默认为0，表示爬取所有页
    save_search_result(driver, keyword, 2)

    driver.quit()