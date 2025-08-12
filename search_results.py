import os.path
import chardet
from colorama import Fore, Style
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import requests
from bs4 import BeautifulSoup
from lxml import etree
import pandas as pd
import re
from cookie_manager import CookieManager
from logger_setup import setup_logger

logger = setup_logger('GooFishCrawler')


# 发出请求
def sendRequest(url, headers):
    for i in range(5):
        try:
            response = requests.get(url)
            # 自动检测编码
            encoding = chardet.detect(response.content)['encoding']
            response.encoding = encoding if encoding else 'utf-8'
            if response.status_code == 200:
                return response
            else:
                print(Fore.RED + f"请求失败，状态码: {response.status_code}" + Style.RESET_ALL)
                time.sleep(3)
        except requests.exceptions.RequestException as e:
            print(Fore.RED + f"请求失败！\n{e}" + Style.RESET_ALL)
    return None

def scroll_to_bottom(driver):
    # 获取初始页面高度
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        # 滚动到页面底部
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)  # 等待内容加载
        # 计算新高度
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:  # 高度未变化说明已到底部
            break
        last_height = new_height


def search_keyword(keyword, driver, url):
    try:
        # 导航到搜索页面
        driver.get(url)
        driver.refresh()
        # 等待商品列表加载
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "feeds-list-container--UkIMBPNk")))
        logger.info(f"点击了搜索框并输入关键词{keyword}进行搜索")
    except Exception as e:
        logger.info(f"使用关键词搜索失败\n{e}")
        driver.quit()


def save_search_result(driver, keyword, pages=0):
    global shop_price, shop_think
    df = pd.DataFrame(columns=["shop_category", "shop_url", "shop_img_url", "shop_sale", "shop_price", "shop_think","shop_location", "shop_comment"])   # shop_price:原价
    shop_category = f"{keyword}"
    page = 1
    # shop_title, shop_url, shop_price, shop_sales, shop_comment, shop_img_url = [], [], [], [], [], []
    total_count = 0
    while True:
        logger.info(f"正在爬取第{page}页")
        print("=" * 100)
        # 滑动到底部以加载数据
        scroll_to_bottom(driver)

        # 统计当前页
        current_page_elements = driver.find_elements(By.CLASS_NAME, 'feeds-item-wrap--rGdH_KoF')
        total_count += len(current_page_elements)
        # logger.info(f"当前页共有{len(current_page_elements)}个匹配元素")

        for element in current_page_elements:
            shop_url = element.get_attribute('href')
            shop_img_url = WebDriverWait(element, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, "img"))).get_attribute("src")    # 确保图片加载成功
            shop_comment = element.find_element(By.CLASS_NAME, "row1-wrap-title--qIlOySTh").get_attribute('title')
            shop_sale = element.find_element(By.CLASS_NAME, "number--NKh1vXWM").text
            # 确保在每个商品元素作用域内查找“想要人数”，避免全局取第一个元素
            try:
                # 将当前元素滚动到可见，防止虚拟列表未渲染子节点
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                # 等待该商品内部的“想要人数”出现（相对 element 查找）
                price_or_think_el = WebDriverWait(driver, 5).until(
                    lambda d: element.find_element(By.CSS_SELECTOR, ".row3-wrap-price--IZmX7M0K .price-desc--hxYyq3i3 .text--MaM9Cmdn")
                )
                # 使用 textContent 更稳妥
                price_or_think = price_or_think_el.get_attribute("textContent").strip()
                if "￥" in price_or_think:
                    shop_price = price_or_think
                    shop_think = ""
                elif "想要" in price_or_think:
                    shop_price = ""
                    shop_think = price_or_think
            except (TimeoutException, NoSuchElementException):
                # 退化为直接相对查找，仍未取到则置空
                try:
                    price_or_think = element.find_element(By.CSS_SELECTOR, ".text--MaM9Cmdn").text.strip()
                    if "¥" in price_or_think:
                        shop_price = price_or_think
                        shop_think = ""
                    elif "想要" in price_or_think:
                        shop_price = ""
                        shop_think = price_or_think
                except Exception:
                    shop_price = ""
                    shop_think = ""
            shop_location = element.find_element(By.CLASS_NAME, "seller-text-wrap--yZYFxBkK").get_attribute('title')
            # time.sleep(1)

            df.loc[len(df)] = [shop_category, shop_url, shop_img_url, shop_sale, shop_price, shop_think, shop_location, shop_comment]

            logger.info(f"商品类别：{shop_category}"
                        f"\n商品链接：{shop_url}"
                        f"\n商品图片链接：{shop_img_url}"
                        f"\n商品售价：¥{shop_sale}"
                        f"\n商品原价：¥{shop_price}"
                        f"\n想要人数：{shop_think}"
                        f"\n商品位置：{shop_location}"
                        f"\n商品描述：{shop_comment}")
        # 尝试翻页
        try:
            # 没有传入页码，则默认爬取所有商品
            if pages == 0:
                next_button = driver.find_element(By.CLASS_NAME, 'search-pagination-arrow-container--lt2kCP6J')
                next_button.click()
                page += 1
                # logger.info('点击了下一页按钮')
                driver.refresh()
                # 等待商品列表加载
                WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CLASS_NAME, "feeds-list-container--UkIMBPNk")))
                time.sleep(2)  # 等待新页面加载
            # 传入了页码参数，则只爬取指定页码的商品
            elif page < pages:
                next_button = driver.find_element(By.CLASS_NAME, 'search-pagination-arrow-container--lt2kCP6J')
                next_button.click()
                page += 1
                # logger.info('点击了下一页按钮')
                driver.refresh()
                # 等待商品列表加载
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "feeds-list-container--UkIMBPNk")))
                time.sleep(2)  # 等待新页面加载
            else:
                break
        except Exception as e:
            logger.info(f"商品爬取失败，请检查网络连接和页面是否正常加载！\n{e}")
            break  # 没有下一页了

    if not os.path.exists("results"):
        os.mkdir("results")
    df.to_csv(f"results/{keyword}.csv", index=False)
    print(f"爬取结果已保存到results/{keyword}.csv"
          f"\n所有页码共加载 {total_count} 个匹配元素")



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
    driver.refresh()

    keyword = "笔记本电脑"
    save_search_result(driver, keyword, 0)