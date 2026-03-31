import time
import random
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

class MaoyanScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("猫眼电影Top100 采集器 by辜")
        self.root.geometry("480x280")

        self.is_running = False
        self.stop_requested = False
        self.file_path = tk.StringVar()
        self.collected_data = []

        self.create_widgets()

    def create_widgets(self):
        tk.Label(self.root, text="第一步：选择目标Excel文件", font=("微软雅黑", 12, "bold")).pack(pady=10)
        
        frame_file = tk.Frame(self.root)
        frame_file.pack(pady=5)
        
        tk.Entry(frame_file, textvariable=self.file_path, width=35).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_file, text="浏览", command=self.select_file).pack(side=tk.LEFT)

        frame_btns = tk.Frame(self.root)
        frame_btns.pack(pady=20)

        self.btn_start = tk.Button(frame_btns, text="开始采集", command=self.start_thread, 
                  bg="#4CAF50", fg="white", font=("微软雅黑", 10), width=15)
        self.btn_start.pack(side=tk.LEFT, padx=10)

        self.btn_stop = tk.Button(frame_btns, text="停止并保存", command=self.request_stop, 
                  bg="#f44336", fg="white", font=("微软雅黑", 10), width=15, state=tk.DISABLED)
        self.btn_stop.pack(side=tk.LEFT, padx=10)

        self.status_label = tk.Label(self.root, text="准备就绪", fg="gray")
        self.status_label.pack(side=tk.BOTTOM, pady=10)

    def select_file(self):
        filename = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        if filename:
            self.file_path.set(filename)

    def request_stop(self):
        if self.is_running:
            self.stop_requested = True
            self.status_label.config(text="正在停止... 完成当前操作后保存")
            self.btn_stop.config(text="正在保存...", state=tk.DISABLED)

    def start_thread(self):
        excel_path = self.file_path.get()
        if not excel_path:
            messagebox.showwarning("警告", "请先选择一个Excel文件！")
            return

        self.is_running = True
        self.stop_requested = False
        self.collected_data = []
        
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL, text="停止并保存")
        self.status_label.config(text="正在启动浏览器...")

        t = threading.Thread(target=self.run_scraper_logic, args=(excel_path,))
        t.daemon = True
        t.start()

    def run_scraper_logic(self, excel_path):
        driver = None
        try:
            options = Options()
            # === 关键修改1：增强伪装，移除自动化特征 ===
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            
            # 注入JS进一步隐藏
            driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    window.navigator.chrome = { runtime: {} };
                """
            })

            base_url = "https://www.maoyan.com/board/4?offset={}"

            try:
                for page in range(5):
                    if self.stop_requested: break

                    offset = page * 10
                    url = base_url.format(offset)
                    
                    self.update_status(f"正在处理第 {page+1} 页...")
                    driver.get(url)
                    time.sleep(random.uniform(2, 3))

                    # === 关键修改2：智能等待验证码 ===
                    # 尝试获取列表，如果获取不到，说明可能遇到验证码了
                    items = driver.find_elements(By.CSS_SELECTOR, "dl.board-wrapper dd")
                    
                    if len(items) == 0:
                        self.update_status(f"⚠️ 第 {page+1} 页似乎遇到验证码或加载失败")
                        # 弹窗会阻塞当前线程，起到“暂停”的作用
                        tk.messagebox.showwarning(
                            "检测到拦截", 
                            "猫眼可能弹出了验证码！\n\n1. 请在浏览器中【手动完成】滑块验证。\n2. 确保页面显示出电影列表。\n3. 点击下方的【确定】继续。"
                        )
                        # 用户点确定后，再试一次获取
                        items = driver.find_elements(By.CSS_SELECTOR, "dl.board-wrapper dd")
                        if len(items) == 0:
                            print("依然无法获取数据，跳过本页")
                            continue

                    detail_urls = []
                    for item in items:
                        if self.stop_requested: break
                        try:
                            score_int = item.find_element(By.CSS_SELECTOR, ".integer").text
                            score_frac = item.find_element(By.CSS_SELECTOR, ".fraction").text
                            score = float(f"{score_int}{score_frac}")

                            if score > 9.0:
                                link_tag = item.find_element(By.CSS_SELECTOR, "a.image-link")
                                detail_urls.append({
                                    "url": link_tag.get_attribute("href"),
                                    "name": link_tag.get_attribute("title"),
                                    "release_time": item.find_element(By.CSS_SELECTOR, ".releasetime").text.replace("上映时间：", "")
                                })
                        except:
                            continue
                    
                    # 进入详情页
                    for movie_info in detail_urls:
                        if self.stop_requested: break
                        
                        self.update_status(f"正在抓取: {movie_info['name']}")
                        driver.execute_script(f"window.open('{movie_info['url']}');")
                        driver.switch_to.window(driver.window_handles[-1])
                        
                        # 随机等待
                        time.sleep(random.uniform(1.5, 3))

                        # === 详情页也有可能遇到验证码 ===
                        if "验证" in driver.title or "verify" in driver.current_url:
                            tk.messagebox.showwarning(
                                "详情页验证", 
                                f"抓取《{movie_info['name']}》时遇到验证！\n\n请手动处理后点击【确定】继续。"
                            )

                        try:
                            # 1. 简介
                            try:
                                summary = driver.find_element(By.CSS_SELECTOR, ".dra").text
                            except:
                                summary = "暂无简介"

                            # 2. 类型和地区
                            movie_type = ""
                            movie_region = ""
                            try:
                                info_lis = driver.find_elements(By.CSS_SELECTOR, ".movie-brief-container ul li")
                                if len(info_lis) >= 1: movie_type = info_lis[0].text
                                if len(info_lis) >= 2:
                                    region_text = info_lis[1].text
                                    movie_region = region_text.split('/')[0].strip() if '/' in region_text else region_text.strip()
                            except: pass

                            # 3. 影评
                            comment = "暂无热评"
                            try:
                                WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".comment-content")))
                                comment = driver.find_element(By.CSS_SELECTOR, ".comment-content").text
                            except: pass

                            row = {
                                "电影名": movie_info['name'],
                                "制片地区": movie_region,
                                "上映时间": movie_info['release_time'],
                                "电影简介": summary,
                                "电影类型": movie_type,
                                "影评": comment
                            }
                            self.collected_data.append(row)

                        except Exception as e:
                            print(f"解析出错: {e}")

                        driver.close()
                        driver.switch_to.window(driver.window_handles[0])

            finally:
                if driver:
                    driver.quit()
                self.save_data_to_excel(excel_path)
                self.finish_task()

        except Exception as e:
            self.finish_task(error=str(e))

    def save_data_to_excel(self, file_path):
        if not self.collected_data: return
        self.update_status(f"正在写入Excel ({len(self.collected_data)}条)...")
        df = pd.DataFrame(self.collected_data)
        columns = ["电影名", "制片地区", "上映时间", "电影简介", "电影类型", "影评"]
        for col in columns:
            if col not in df.columns: df[col] = ""
        df = df[columns]
        sheet_name = '二、电影影评表'
        try:
            with pd.ExcelWriter(file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        except FileNotFoundError:
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name=sheet_name, index=False)

    def update_status(self, text):
        self.status_label.config(text=text)

    def finish_task(self, error=None):
        self.is_running = False
        self.btn_start.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED, text="停止并保存")
        if error:
            messagebox.showerror("出错", f"发生错误: {error}")
            self.status_label.config(text="任务出错")
        else:
            messagebox.showinfo("完成", f"采集结束！\n共保存 {len(self.collected_data)} 条数据。")
            self.status_label.config(text="采集完成")

if __name__ == "__main__":
    root = tk.Tk()
    app = MaoyanScraperApp(root)
    root.mainloop()