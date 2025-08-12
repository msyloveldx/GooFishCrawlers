### GooFishCrawlers（闲鱼/淘宝闲置 Goofish 列表爬虫）

本项目用于在登录状态下抓取闲鱼（Goofish）的搜索结果列表数据，并将所需字段导出为 CSV 文件。由于闲鱼列表页采用虚拟列表（懒加载/滚动加载）与登录后可见等机制，项目内实现了自动滚动、元素作用域内查找与基于 Cookie 的登录维持，来提高抓取的稳定性与准确性。

---

### 背景说明

- **必须登录**：闲鱼页面对未登录用户展示有限，且部分数据在登录后才完整显示，因此需要维持登录态（本项目通过持久化 Cookie 来实现）。
- **虚拟/懒加载列表**：列表内容会随着滚动逐步渲染，未滚动到视区的卡片内部元素可能尚未挂载，若直接全局查询容易命中“第一个匹配元素”的文本，导致采集到重复值。
- **反自动化特征**：站点会对典型自动化特征进行识别与限制。本项目通过设置 UA、关闭自动化扩展提示等方式做了基础规避。

---

### 技术栈与关键依赖

- **运行环境**：Python 3.8+（建议 3.10+）、Google Chrome 与对应版本的 ChromeDriver
- **核心库**：
  - Selenium 4（浏览器自动化）
  - Requests、chardet（网络请求与编码探测，适用于非 Selenium 场景）
  - BeautifulSoup4、lxml（HTML 解析的备用工具）
  - Pandas（结果落地 CSV）
  - colorama（命令行着色，仅做日志/提示优化）
  - logging（见 `logger_setup.py`）

依赖清单见 `requirements.txt`。

---

### 目录结构（关键文件）

```text
GooFishCrawlers/
  ├─ main.py                    # 入口：组织登录与抓取流程
  ├─ search_results.py          # 搜索与结果抓取、滚动加载、字段解析与落地
  ├─ cookie_login.py            # 利用持久化 Cookie 登录
  ├─ cookie_manager.py          # Cookie 的保存/加载管理（本项目未用到，可以不用管）
  ├─ get_login.py               # 手动登录流程（便于首次获取 Cookie）
  ├─ logger_setup.py            # 日志封装）
  ├─ requirements.txt           # 依赖
  └─ results/                   # 输出 CSV 目录（例如：`笔记本.csv`）
```

---

### 核心功能点

- **登录维持（Cookie）**：
  - 首次运行可执行 `get_login.py` 进行手动扫码/登录，随后将 Cookie 填入main.py的相应位置，后续运行通过 `cookie_login.py` 直接复用登录态。
  - ![img.png](img/img.png)
  - 适配了 Selenium 的 Cookie 注入时序（需先打开域名，再注入 Cookie 再刷新）。

- **虚拟列表处理**：
  - 使用 `scroll_to_bottom(driver)` 多次滚动触发懒加载，确保当前页面内容充分渲染。
  - 在逐个商品卡片循环中，先对该卡片 `scrollIntoView`，再在“卡片作用域”内查找子元素，避免拿到页面的第一个匹配元素。
  - pages参数说明，表示爬取的页数，默认为0，表示爬取所有页
  - 示例：`save_search_result(driver=driver, keyword="笔记本", pages=0)`

- **元素作用域内查找（避免取到同一值）**：
  - 针对“想要人数”等相同类名的元素，采用 `element.find_element(...)` 与适度 `WebDriverWait`，确保取到当前卡片内部真实文本。

- **结果导出**：
  - 以 CSV 格式写入 `results/关键词.csv`，便于后续分析与二次处理。

---

### 抓取字段说明

当前采集字段可能随版本略有不同，请以你本地的 `search_results.py` 为准。常见字段如下：

- `shop_category`：关键词/品类
- `shop_url`：商品链接
- `shop_img_url`：首图链接（必要时补全 `https:` 前缀）
- `shop_sale`：售价（列表显式价格）
- `shop_price`：原价或价格说明（如存在）
- `shop_think`：想要人数（例如 “1人想要”）
- `shop_location`：卖家位置（例如 “广东”）
- `shop_comment`：标题或摘要描述

说明：`shop_sale` 与 `shop_price` 的区分来自于部分卡片会在价格区域同时存在“售价/原价/描述”。代码内会按文本特征（是否包含“¥/￥”或“想要”）进行拆分和兜底。

---

### 安装与运行

1) 安装依赖（建议在虚拟环境中）

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) ChromeDriver 准备

- 安装与当前 Chrome 版本匹配的 ChromeDriver，并在代码中设置路径（示例位于 `search_results.py` 与/或 `main.py` 内的 `webdriver.Chrome(service=Service(r'...'), options=options)`）。
- 运行该项目需要下载chromedriver浏览器驱动，下载完成后记得替换`main.py`中项目驱动器路径，文件中各版本下载地址：http://www.yueyingshiguang.top/index.php/2025/08/12/chromedriver%e6%b5%8f%e8%a7%88%e5%99%a8%e9%a9%b1%e5%8a%a8%e5%90%84%e7%89%88%e6%9c%ac%e4%b8%8b%e8%bd%bd/
- ![img_1.png](img/img_1.png)

3) 运行抓取

```powershell
python main.py
```

或在你的控制流中直接调用：

```python
from search_results import search_keyword, save_search_result

# 示例：先打开搜索页面，再保存结果
search_keyword(keyword="笔记本", driver=driver, url="https://www.goofish.com/search?q=笔记本")
save_search_result(driver=driver, keyword="笔记本", pages=0)  # pages=0 表示抓取所有分页
```

---

### 项目亮点

- **稳定的元素获取策略**：在卡片作用域内定位子元素，结合 `scrollIntoView + WebDriverWait`，解决同一类名全局匹配导致的“重复值/取第一个”的问题。
- **基础反自动化处理**：
  - 设置 UA、关闭自动化扩展提示（`excludeSwitches`, `useAutomationExtension`）。
  - 可选关闭 `AutomationControlled` 特征标志。
- **可持续登录**：Cookie 持久化，减少重复登录操作。
- **简单可维护**：日志清晰（`logger_setup.py`），依赖集中（`requirements.txt`），结果直出 CSV。

---

### 常见问题（FAQ）

- **“想要人数（text--MaM9Cmdn）总是同一个值”**
  - 原因：使用了全局 `driver` 查找，命中页面第一个匹配元素。
  - 解决：在循环中对每个 `element` 执行 `element.find_element(...)`，必要时先 `scrollIntoView`，再结合 `WebDriverWait`。项目代码已按此策略处理。

- **StaleElementReferenceException / TimeoutException**
  - 原因：虚拟列表渲染导致元素重建或尚未挂载。
  - 解决：对卡片滚动到视区，适当增加等待时间；出现异常时重试或兜底为空。

- **Chrome 与 ChromeDriver 版本不匹配**
  - 解决：确保二者大版本一致，必要时升级或手动下载匹配版本。

- **依赖缺失（如 `pandas/lxml/chardet`）**
  - 解决：执行 `pip install -r requirements.txt`；若网络受限可配置镜像源。

---

### 合规与声明

- 本项目仅用于技术研究与学习，请遵守目标网站的《用户协议》《隐私政策》与 **robots** 规则，合理控制抓取频率，不要对站点产生负载或影响他人权益。
- 如用于商业用途，请自行评估并承担相应的法律与合规风险，一切后果与作者无关。

---

### 后续可扩展方向

- 多关键词批量抓取与任务队列化
- 失败重试与断点续爬
- 代理池与更完善的反爬策略
- 图片与详情页字段扩展（如商家信用、发布时间、成交量）
- 数据去重、清洗与可视化分析


