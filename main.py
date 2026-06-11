import time
import os
import json
import sys
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

# 动态获取当前 main.py 所在的绝对路径，并将其加入到 Python 的模块搜索路径中
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# 导入青龙的 notify 模块
try:
    from notify import send
except ImportError:
    print("未在同级目录下找到 notify.py 文件，消息推送功能将无法使用。")
    def send(title, content): pass

class CloudGameAutoTask:
    def __init__(self, login_url, game_url, account, password, headless=False):
        self.login_url = login_url
        self.game_url = game_url
        self.account = account
        self.password = password
        self.headless = headless
        self.driver = self._init_driver()
        
    def _init_driver(self):
        options = Options()
        if self.headless:
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--disable-extensions")
            options.add_argument("--window-size=1920,1080")
            
        options.set_preference("dom.webdriver.enabled", False)
        options.set_preference("dom.ipc.processCount", 1)
        options.set_preference("browser.cache.disk.enable", False)
        options.set_preference("browser.cache.memory.capacity", 10240)
        options.set_preference("permissions.default.image", 1)
        options.set_preference("permissions.default.video", 1)
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        if os.name == "nt":
            driver_path = os.path.join(current_dir, "geckodriver.exe")
        else:
            driver_path = os.path.join(current_dir, "geckodriver")
            options.binary_location = os.path.join(current_dir, "firefox", "firefox")
            if os.path.exists(driver_path):
                try: os.chmod(driver_path, 0o755)
                except: pass
                
        service = Service(executable_path=driver_path)
        driver = webdriver.Firefox(service=service, options=options)
        return driver
        
    def _safe_find_element(self, by, locator, retries=3):
        from selenium.common.exceptions import StaleElementReferenceException
        for i in range(retries):
            try:
                element = self.driver.find_element(by, locator)
                element.is_enabled()
                return element
            except StaleElementReferenceException:
                if i == retries - 1:
                    raise
                time.sleep(0.5)
    
    def _safe_send_keys(self, by, locator, text, retries=3):
        from selenium.common.exceptions import StaleElementReferenceException
        for i in range(retries):
            try:
                element = self.driver.find_element(by, locator)
                element.clear()
                element.send_keys(text)
                return
            except StaleElementReferenceException:
                if i == retries - 1:
                    raise
                time.sleep(0.5)

    def login(self):
        self.driver.get(self.login_url)
        time.sleep(3)
        
        print(f"[{self.account}] 正在点击登录/注册按钮...")
        try:
            login_register_btn = WebDriverWait(self.driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//a[.//span[contains(text(), '登录/注册')]]"))
            )
            login_register_btn.click()
            print(f"[{self.account}] 已点击登录/注册按钮")
        except Exception as e:
            print(f"[{self.account}] 点击登录/注册按钮失败: {e}")
            return False
            
        print(f"[{self.account}] 正在自动登录...")
        try:
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='text' or @name='username' or @id='username']"))
            )
            time.sleep(1)
            
            self._safe_send_keys(By.XPATH, "//input[@type='text' or @name='username' or @id='username']", self.account)
            self._safe_send_keys(By.XPATH, "//input[@type='password' or @name='password' or @id='password']", self.password)
            
            try:
                agreement_checkbox = self._safe_find_element(By.XPATH, "//div[contains(@class,'v-input--checkbox')]")
                if agreement_checkbox and not agreement_checkbox.is_selected():
                    agreement_checkbox.click()
                print(f"[{self.account}] 已点击同意协议")
            except Exception as e:
                print(f"[{self.account}] 未找到同意协议复选框: {e}")
                
            login_button = self._safe_find_element(By.XPATH, "//button[.//span[contains(text(),'登录')]]")
            if login_button:
                login_button.click()
            
            time.sleep(3)
            print(f"[{self.account}] 登录成功")
            return True
        except Exception as e:
            print(f"[{self.account}] 自动登录失败: {e}")
            return False
        
    def enter_game(self):
        main_window = self.driver.current_window_handle
        self.driver.get(self.game_url)
        time.sleep(3)
        
        try:
            start_game_btn = WebDriverWait(self.driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, "//*[contains(text(), '开始游戏')]"))
            )
            from selenium.common.exceptions import StaleElementReferenceException
            try:
                start_game_btn.click()
            except StaleElementReferenceException:
                start_game_btn = self._safe_find_element(By.XPATH, "//*[contains(text(), '开始游戏')]")
                if start_game_btn:
                    start_game_btn.click()
            print(f"[{self.account}] 已点击开始游戏")
        except Exception as e:
            print(f"[{self.account}] 点击开始游戏失败: {e}")
            return False
            
        time.sleep(3)
        
        try:
            all_windows = self.driver.window_handles
            for window in all_windows:
                if window != main_window:
                    self.driver.switch_to.window(window)
                    print(f"[{self.account}] 已切换到新窗口: {window}")
                    break
            time.sleep(5)
            return True
        except Exception as e:
            print(f"[{self.account}] 切换窗口失败: {e}")
            return False
        
    def game_interaction(self):
        print(f"[{self.account}] 等待云游戏加载 (60秒)...")
        time.sleep(60)
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        try:
            canvas = self._safe_find_element(By.TAG_NAME, "canvas")
            print(f"[{self.account}] 找到游戏画布，准备操作...")
            
            actions = ActionChains(self.driver)
            
            print(f"[{self.account}] 正在点击屏幕中心...")
            for i in range(3):
                actions.move_to_element(canvas).click().perform()
                print(f"[{self.account}] 已点击第{i+1}次屏幕中心")
                time.sleep(2)
                
            print(f"[{self.account}] 等待1秒...")
            time.sleep(1)
            
            print(f"[{self.account}] 准备发送 Q 键...")
            actions.key_down('q').pause(0.5).key_up('q').perform()
            print(f"[{self.account}] Q 键发送完毕，等待15秒观察结果...")
            
            time.sleep(15)
            
            screenshot_path = os.path.join(current_dir, f"game_{self.account}.png")
            self.driver.save_screenshot(screenshot_path)
            print(f"[{self.account}] 页面截图已保存到 {screenshot_path}")
            time.sleep(5)
        except Exception as e:
            print(f"[{self.account}] 交互操作发生异常: {e}")
            error_screenshot_path = os.path.join(current_dir, f"error_{self.account}.png")
            self.driver.save_screenshot(error_screenshot_path)
            print(f"[{self.account}] 错误截图已保存到 {error_screenshot_path}")
            
    def close(self):
        time.sleep(5)
        self.driver.quit()
        print(f"[{self.account}] 已关闭浏览器")
        
    def run(self):
        try:
            if not self.login(): return False
            if not self.enter_game(): return False
            self.game_interaction()
            return True
        except Exception:
            return False
        finally: 
            self.close()

def load_config():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_file = os.path.join(current_dir, "config.json")
    env_account = os.environ.get("JIYOUSHE_ACCOUNT")
    env_password = os.environ.get("JIYOUSHE_PASSWORD")
    
    # 默认值
    notify_switch = True  
    users = []
    
    if os.path.exists(config_file):
        try:
            with open(config_file, "r", encoding="utf-8") as f:
                config = json.load(f)
            notify_switch = config.get("notify", True)  # 【修改】变量名缩短为 notify
            users = config.get("users", [])
        except Exception as e:
            print(f"读取配置文件失败: {e}")
            
    if env_account and env_password:
        return notify_switch, [{"account": env_account, "password": env_password}]
        
    if users:
        return notify_switch, users
        
    raise Exception(f"未找到可用的账号信息，请检查环境变量或 {config_file}")

if __name__ == "__main__":
    LOGIN_URL = "https://www.jiyoushe.cn"
    GAME_URL = "https://www.jiyoushe.cn/detail/879"
    headless = True  
    
    message = []
    notify_switch = True  
    
    try:
        # 解析配置，接收缩短后的 notify 变量名
        notify_switch, user_list = load_config()
        print(f"成功加载 {len(user_list)} 个账号")
        print(f"全局推送开关(notify): {notify_switch}\n" + "="*40)
        
        for index, user in enumerate(user_list):
            account = user.get("account")
            password = user.get("password")
            
            if not account or not password:
                message.append(f"账号 [{index+1}]: 配置错误，已跳过")
                continue
                
            print(f"\n[任务开始] 正在执行第 {index+1}/{len(user_list)} 个账号: {account}")
            
            try:
                task = CloudGameAutoTask(LOGIN_URL, GAME_URL, account, password, headless)
                success = task.run()
                
                if success:
                    print(f"[任务成功] 账号 {account} 执行完毕")
                    message.append(f"账号 [{account}]: 执行成功 ✅")
                else:
                    print(f"[任务失败] 账号 {account} 执行未完全成功")
                    message.append(f"账号 [{account}]: 执行失败 ❌ (步骤未完成)")
                    
            except Exception as task_err:
                print(f"[任务异常] 账号 {account} 运行期间抛出异常: {task_err}")
                message.append(f"账号 [{account}]: 运行异常 ⚠️ ({str(task_err)[:20]})")
                
            print("="*40)
            time.sleep(3)
            
        # 汇总消息并发送通知
        push_title = "🎮 崩铁登录任务报告"
        push_content = "\n".join(message)
        
        # 根据缩短后的开关控制发送
        if notify_switch:
            print("\n正在发送通知...")
            send(push_title, push_content)
        else:
            print("\n[提示] 消息推送已在 config.json 中关闭，跳过发送。")
        
    except Exception as e:
        print(f"程序运行失败: {e}")
        if notify_switch:
            send("🎮 集游社挂机程序异常中断", f"错误原因: {e}")