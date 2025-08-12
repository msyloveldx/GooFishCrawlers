from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time
from logger_setup import setup_logger

logger = setup_logger('GooFishCrawler')

def get_login(users, driver, LOGIN_TYPE):
    """
        presence_of_element_located: 用于快速检测元素是否存在
        element_to_be_clickable: 用于检测元素是否可点击
    """
    wait = WebDriverWait(driver, 10)

    # 验证码登录
    if LOGIN_TYPE == 'verification':
        logger.info('点击了登录按钮')
        # login_button = wait.until(
        #     EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'nick--RyNYtDXM')]"))
        # )
        login_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'nick--RyNYtDXM')]"))
        )
        login_button.click()

        # 等待登录框iframe框架加载并切换
        wait.until(
            EC.frame_to_be_available_and_switch_to_it((By.ID, "alibaba-login-box"))
        )
        # 短信登录
        sms_login = wait.until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(@class,'sms-login')]"))
        )
        sms_login.click()

        # 点击同意隐私协议
        privacy_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//input[contains(@id, 'fm-agreement-checkbox')]"))
        )
        privacy_button.click()

        input_name = driver.find_element(By.XPATH, "//input[contains(@id, 'fm-sms-login-id')]")
        input_name.click()
        input_name.send_keys(users['userName'])

        input_verificationCode = driver.find_element(By.LINK_TEXT, "获取验证码")
        input_verificationCode.click()
        # input_verificationCode.send_keys('你的验证码')
        # 等待验证码输入
        time.sleep(10)

        login_btn = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[tabindex='3']"))
        )
        login_btn.click()
    else:              # 选择密码登录
        logger.info('点击了登录按钮')
        login_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'nick--RyNYtDXM')]"))
        )
        login_button.click()

        # 等待登录框iframe框架加载并切换
        wait.until(
            EC.frame_to_be_available_and_switch_to_it((By.ID, "alibaba-login-box"))
        )

        logger.info('点击了密码登录按钮')
        password_login = driver.find_element(By.LINK_TEXT, "密码登录")
        password_login.click()

        # 点击同意隐私协议
        privacy_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//input[contains(@id, 'fm-agreement-checkbox')]"))
        )
        privacy_button.click()

        input_name = driver.find_element(By.XPATH, "//input[contains(@id, 'fm-login-id')]")
        input_name.click()
        input_name.send_keys(users['userName'])

        input_password = driver.find_element(By.XPATH, "//input[contains(@id, 'fm-login-password')]")
        input_password.click()
        input_password.send_keys(users['passWord'])

        login_btn = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[tabindex='3']"))
        )
        login_btn.click()

        # 检测账密错误与否
        text_un_pw = driver.find_element(By.CSS_SELECTOR, "div.login-error-msg").text
        # test_un_pw = driver.find_element(By.XPATH, "//div[contains(@class, 'login-error-msg')]")
        if text_un_pw == '账密错误':
            logger.info('账号或者密码错误！请你确认账号密码正确后重试！')

if __name__ == '__main__':
    users = {
        'userName': '193********',      # 11位手机号
        'passWord': '123456'         # 密码
    }
    logger.info('打开浏览器')
    # print('打开浏览器')
    # 设置浏览器相关
    options = Options()
    options.add_experimental_option("excludeSwitches", ["enable-automation"])  # 禁用自动化提示
    options.add_experimental_option("useAutomationExtension", False)  # 禁用扩展
    options.add_argument("--disable-blink-features=AutomationControlled")   # 隐藏自动化特征
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36")
    # 显式指定本地驱动路径（推荐）
    driver = webdriver.Chrome(service=Service(r'D:/Programming/Anaconda/chromedriver.exe'), options=options)
    # driver.add_cookie("cna=g1cYIbqNJ1ECAW95CF2DLTyE; t=76829af97b95cd2bf9b77e74649eae61; xlly_s=1; cookie2=1e6b8db34dd120b83fe65d65496e1740; _samesite_flag_=true; _tb_token_=eefb36bb4b173; mtop_partitioned_detect=1; _m_h5_tk=c1feb9e86d72289b56cd8c7a5985f82c_1754468857496; _m_h5_tk_enc=09c31eeeb86d3052b0e754ba59b5f2cb; tracknick=xy577174846763; unb=2214106546357; sgcookie=E1008HPGfBcMsQt0bm1ZnBe4mAM%2BPdDV7aN9Er9qB%2FGWbfigbuxVIkd5W4bFGmiN%2B%2B2quEnojNPio7zQ69uOSCd%2F4MEcPpSqe7%2F9YZHBqvBXYCk%3D; csg=b97b4e52; havana_lgc2_77=eyJoaWQiOjIyMTQxMDY1NDYzNTcsInNnIjoiNmQ4ODBhMjU1Yjg2YjI0ZjBlZjE3MzY2YjNmMzM5N2MiLCJzaXRlIjo3NywidG9rZW4iOiIxQWNQYjJTYjNrX0hlYXhiWklKMDJiUSJ9; _hvn_lgc_=77; havana_lgc_exp=1757051529594; sdkSilent=1754545931830; tfstk=gl4EZR_o1wQeiv91RR3y3Mg6a80Ko4WXUzMSZ7VoOvDHRe9ub-2tduZIdQraERnIKzPJzbVue6H59GNL943lht9PlWFdtABQxOglZ50SaequmxNL94d91LjbjWdP4dJKt42oSccot4cnr4bG_jcoremk-hviBb0orXcnIFcxtXxoE8VG_bHiE40uEVfZwADor4c-NuEBBvohsq8WfTlmTDk0tvVQOPc9hxVnIUYoLXoefWDwrU4a4w4ZKvjv1Y3IpWGUeZLK-0rYNbyF8e2zMPeZs-bylvVTGoiL-gTj0VDEVyVFLaPazvo0-cR5G5uZZ8mzXt8jT2ZZ0yrdwdV3hvrmJ7OVd5o4bmhijQ-nRoNbym4h8KHsDbyIC-bD7Vml4V9-sE1aykJk4Dct_x1N_AlYsuhnD38J23nGIfkfgiKJ2Dct_x1N_3K-juhZhsSA.")

    # 设置浏览器大小：全屏
    # driver.maximize_window()
    url = 'https://www.goofish.com'
    driver.get(url)

    # 登录标识(verification：验证码登录，password：密码登录)
    LOGIN_TYPE = 'password'
    # get_login(users, driver, LOGIN_TYPE)
