from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

from cookie_manager import CookieManager
from logger_setup import setup_logger

logger = setup_logger('GooFishCrawler')

def cookie_login(driver, cookie_str):
    cm = CookieManager(driver)
    # 添加字符串cookie
    cm.add_cookies_from_string(cookie_str, domain='.goofish.com')

    time.sleep(2)
    # 刷新页面使Cookie生效
    driver.refresh()
    time.sleep(5)

    try:
        wait = WebDriverWait(driver, 10)
        login_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'nick--RyNYtDXM')]"))
        )
        if driver.find_element(By.CLASS_NAME, "nick--RyNYtDXM").text == '登录':
            logger.info('未登录，正在登录...')
            login_button.click()
            logger.info('点击了登录按钮')

            # 等待登录框iframe框架加载并切换
            wait.until(
                EC.frame_to_be_available_and_switch_to_it((By.ID, "alibaba-login-box"))
            )

            login_btn = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[tabindex='1']"))
            )
            login_btn.click()
            logger.info('点击了快速进入按钮')
            logger.info('使用cookie登录成功！')
        else:
            logger.info('已登录')
    except Exception as e:
        logger.info(f"使用cookie登录失败，请检查cookie是否为google浏览器中闲鱼的cookie！\n{e}")
        driver.quit()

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
    cookie_str = 'cna=g1cYIbqNJ1ECAW95CF2DLTyE; t=76829af97b95cd2bf9b77e74649eae61; xlly_s=1; cookie2=1e6b8db34dd120b83fe65d65496e1740; _samesite_flag_=true; _tb_token_=eefb36bb4b173; mtop_partitioned_detect=1; _m_h5_tk=c1feb9e86d72289b56cd8c7a5985f82c_1754468857496; _m_h5_tk_enc=09c31eeeb86d3052b0e754ba59b5f2cb; tracknick=xy577174846763; unb=2214106546357; sgcookie=E1008HPGfBcMsQt0bm1ZnBe4mAM%2BPdDV7aN9Er9qB%2FGWbfigbuxVIkd5W4bFGmiN%2B%2B2quEnojNPio7zQ69uOSCd%2F4MEcPpSqe7%2F9YZHBqvBXYCk%3D; csg=b97b4e52; havana_lgc2_77=eyJoaWQiOjIyMTQxMDY1NDYzNTcsInNnIjoiNmQ4ODBhMjU1Yjg2YjI0ZjBlZjE3MzY2YjNmMzM5N2MiLCJzaXRlIjo3NywidG9rZW4iOiIxQWNQYjJTYjNrX0hlYXhiWklKMDJiUSJ9; _hvn_lgc_=77; havana_lgc_exp=1757051529594; sdkSilent=1754545931830; tfstk=gl4EZR_o1wQeiv91RR3y3Mg6a80Ko4WXUzMSZ7VoOvDHRe9ub-2tduZIdQraERnIKzPJzbVue6H59GNL943lht9PlWFdtABQxOglZ50SaequmxNL94d91LjbjWdP4dJKt42oSccot4cnr4bG_jcoremk-hviBb0orXcnIFcxtXxoE8VG_bHiE40uEVfZwADor4c-NuEBBvohsq8WfTlmTDk0tvVQOPc9hxVnIUYoLXoefWDwrU4a4w4ZKvjv1Y3IpWGUeZLK-0rYNbyF8e2zMPeZs-bylvVTGoiL-gTj0VDEVyVFLaPazvo0-cR5G5uZZ8mzXt8jT2ZZ0yrdwdV3hvrmJ7OVd5o4bmhijQ-nRoNbym4h8KHsDbyIC-bD7Vml4V9-sE1aykJk4Dct_x1N_AlYsuhnD38J23nGIfkfgiKJ2Dct_x1N_3K-juhZhsSA.'

    logger.info('使用cookie登录')
    cookie_login(driver, cookie_str)

    # 输入搜索关键词
    # keyword = input("请你输入搜索关键词")
    # search_keyword(keyword)
    # driver.quit()
