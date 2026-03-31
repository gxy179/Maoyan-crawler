# 🎬 猫眼电影 Top100 爬虫采集器

一款带有图形界面的猫眼电影 Top100 数据采集工具，自动抓取高分电影的详细信息并导出到 Excel 文件。

## 功能特性

- **图形化操作界面** — 基于 Tkinter，无需命令行，开箱即用
- **智能反检测** — 隐藏 Selenium 自动化特征，模拟真实浏览器访问
- **验证码提示** — 遇到滑块验证时弹窗暂停，手动通过后自动继续
- **高分筛选** — 仅采集评分 > 9.0 的优质电影
- **详情页深度抓取** — 获取电影简介、类型、制片地区、上映时间、热门影评
- **Excel 导出** — 采集结果自动写入指定 Excel 文件
- **随时中断** — 支持中途停止并保存已采集的数据

## 采集字段

| 字段 | 说明 |
|------|------|
| 电影名 | 电影名称 |
| 制片地区 | 电影产地 |
| 上映时间 | 首次上映日期 |
| 电影简介 | 剧情概要 |
| 电影类型 | 类型标签（剧情/喜剧/动作等） |
| 影评 | 热门用户评论 |

## 环境要求

- Python 3.8+
- Google Chrome 浏览器（ChromeDriver 由程序自动下载管理）

## 安装

```bash
git clone https://github.com/gxy179/Maoyan-crawler.git
cd Maoyan-crawler
pip install -r requirements.txt
```

## 使用方法

```bash
python maoyan_spider.py
```

1. 运行程序后弹出图形界面
2. 点击「浏览」选择一个 `.xlsx` 文件作为数据保存目标
3. 点击「开始采集」启动爬虫
4. 如遇到验证码，在浏览器中手动完成滑块验证后点击弹窗中的「确定」
5. 采集完成后数据自动写入 Excel 文件的「二、电影影评表」工作表

## 技术栈

- **Selenium** — 浏览器自动化，模拟用户访问页面
- **webdriver-manager** — 自动下载并管理 ChromeDriver
- **pandas + openpyxl** — 数据处理与 Excel 读写
- **Tkinter** — Python 内置 GUI 框架

## 项目结构

```
Maoyan-crawler/
├── maoyan_spider.py    # 主程序（爬虫逻辑 + GUI）
├── requirements.txt    # Python 依赖
├── .gitignore
└── README.md
```

## 免责声明

本项目仅供学习和研究使用，请勿用于商业用途。使用者应遵守猫眼网站的服务条款及相关法律法规，因使用本工具产生的一切后果由使用者自行承担。

## License

MIT
