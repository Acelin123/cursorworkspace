#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页内容结构化抓取工具 - 图形界面版本（无需管理员权限）
支持多URL输入和批量处理，通过手动Cookie输入绕过权限限制
"""

import os
import sys
import json
import time
import re
import hashlib
import io
import threading
from pathlib import Path
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Optional, Tuple
import logging

# 第三方库导入
try:
    import requests
    from bs4 import BeautifulSoup
    import pandas as pd
    from PIL import Image
    import markdown
    import tkinter as tk
    from tkinter import ttk, scrolledtext, messagebox, filedialog, simpledialog
except ImportError as e:
    print(f"缺少必要的依赖库: {e}")
    print("请运行: pip install -r requirements.txt")
    sys.exit(1)


class WebKnowledgeCrawler:
    """网页知识库抓取器（无需管理员权限版本）"""
    
    def __init__(self, config_path: str = "config.json"):
        """初始化抓取器"""
        self.config = self._load_config(config_path)
        self.session = requests.Session()
        self.setup_logging()
        self.setup_session()
        
    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            return config
        except FileNotFoundError:
            # 如果配置文件不存在，创建默认配置
            default_config = {
                "browser_type": "chrome",
                "save_path": "./output",
                "exclude_selectors": [
                    ".ad", ".advertisement", ".popup", ".modal", ".sidebar",
                    ".footer", ".header", ".navigation", ".nav", ".menu",
                    ".cookie-notice", ".privacy-policy", ".contact-us",
                    ".social-media", ".share-buttons", ".comments",
                    ".related-posts", ".recommendations"
                ]
            }
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=2, ensure_ascii=False)
            return default_config
        except json.JSONDecodeError as e:
            print(f"配置文件格式错误: {e}")
            sys.exit(1)
    
    def setup_logging(self):
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('crawler.log', encoding='utf-8')
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_session(self):
        """设置请求会话，使用手动Cookie或默认User-Agent"""
        self.logger.info("正在设置请求会话...")
        
        # 设置默认User-Agent
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
        self.logger.info("请求会话设置完成")
    
    def add_cookies_manually(self, cookies_text: str, domain: str):
        """手动添加Cookies"""
        try:
            # 解析Cookies文本
            for line in cookies_text.split('\n'):
                line = line.strip()
                if not line or '=' not in line:
                    continue
                
                # 解析Cookie格式: name=value; domain=.example.com; path=/
                parts = line.split(';')
                if len(parts) < 1:
                    continue
                
                name_value = parts[0].strip()
                if '=' not in name_value:
                    continue
                
                name, value = name_value.split('=', 1)
                name = name.strip()
                value = value.strip()
                
                # 设置Cookie
                self.session.cookies.set(name, value, domain=domain)
            
            self.logger.info(f"成功添加 {len(self.session.cookies)} 个cookies")
            return True
            
        except Exception as e:
            self.logger.error(f"添加Cookies失败: {e}")
            return False
    
    def fetch_page_content(self, url: str) -> Optional[BeautifulSoup]:
        """获取网页内容"""
        self.logger.info(f"正在抓取页面: {url}")
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                
                # 检查是否成功获取内容
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    self.logger.info("页面内容获取成功")
                    return soup
                else:
                    self.logger.warning(f"HTTP状态码: {response.status_code}")
                    
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"网络请求失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                else:
                    self.logger.error("网络请求失败，请检查网络连接")
                    return None
        
        return None
    
    def clean_text_content(self, text: str) -> str:
        """清理文本内容"""
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        # 移除HTML标签残留
        text = re.sub(r'<[^>]+>', '', text)
        return text.strip()
    
    def extract_text_content(self, soup: BeautifulSoup) -> List[Dict]:
        """提取文本内容"""
        self.logger.info("正在提取文本内容...")
        
        # 获取需要排除的元素
        exclude_selectors = self.config.get('exclude_selectors', [])
        
        # 移除不需要的元素
        for selector in exclude_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        text_elements = []
        
        # 提取标题
        for i in range(1, 7):
            for heading in soup.find_all(f'h{i}'):
                text = self.clean_text_content(heading.get_text())
                if text:
                    text_elements.append({
                        'type': f'heading_{i}',
                        'content': text,
                        'level': i
                    })
        
        # 提取段落
        for p in soup.find_all('p'):
            text = self.clean_text_content(p.get_text())
            if text and len(text) > 10:  # 过滤太短的段落
                text_elements.append({
                    'type': 'paragraph',
                    'content': text
                })
        
        # 提取列表
        for ul in soup.find_all(['ul', 'ol']):
            list_items = []
            for li in ul.find_all('li'):
                item_text = self.clean_text_content(li.get_text())
                if item_text:
                    list_items.append(item_text)
            
            if list_items:
                text_elements.append({
                    'type': 'list',
                    'content': list_items,
                    'ordered': ul.name == 'ol'
                })
        
        self.logger.info(f"提取到 {len(text_elements)} 个文本元素")
        return text_elements
    
    def extract_tables(self, soup: BeautifulSoup) -> List[Dict]:
        """提取表格内容"""
        self.logger.info("正在提取表格内容...")
        
        tables = []
        for i, table in enumerate(soup.find_all('table')):
            try:
                # 解析表格
                df = pd.read_html(str(table))[0]
                
                # 处理合并单元格（简化处理）
                table_data = df.fillna('').to_dict('records')
                
                table_info = {
                    'index': i + 1,
                    'data': table_data,
                    'columns': list(df.columns),
                    'rows': len(df),
                    'markdown': df.to_markdown(index=False)
                }
                
                tables.append(table_info)
                self.logger.info(f"提取表格 {i + 1}: {len(df)} 行 x {len(df.columns)} 列")
                
            except Exception as e:
                self.logger.warning(f"表格 {i + 1} 解析失败: {e}")
                continue
        
        self.logger.info(f"共提取到 {len(tables)} 个表格")
        return tables
    
    def extract_images(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """提取图片信息"""
        self.logger.info("正在提取图片信息...")
        
        images = []
        img_tags = soup.find_all('img')
        
        for i, img in enumerate(img_tags):
            # 获取图片URL
            img_url = img.get('src') or img.get('data-src') or img.get('data-original')
            
            if not img_url:
                continue
            
            # 处理相对URL
            if img_url.startswith('//'):
                img_url = 'https:' + img_url
            elif img_url.startswith('/'):
                img_url = urljoin(base_url, img_url)
            elif not img_url.startswith('http'):
                img_url = urljoin(base_url, img_url)
            
            # 获取图片信息
            alt_text = img.get('alt', '')
            title = img.get('title', '')
            
            images.append({
                'index': i + 1,
                'url': img_url,
                'alt': alt_text,
                'title': title,
                'filename': f"image_{i + 1:02d}_{os.path.basename(urlparse(img_url).path)}"
            })
        
        self.logger.info(f"找到 {len(images)} 张图片")
        return images
    
    def download_image(self, img_info: Dict, save_dir: Path) -> bool:
        """下载单张图片"""
        try:
            response = self.session.get(img_info['url'], timeout=30)
            response.raise_for_status()
            
            # 验证图片完整性
            try:
                img = Image.open(io.BytesIO(response.content))
                img.verify()
            except Exception:
                self.logger.warning(f"图片 {img_info['url']} 格式无效，跳过")
                return False
            
            # 保存图片
            img_path = save_dir / img_info['filename']
            with open(img_path, 'wb') as f:
                f.write(response.content)
            
            self.logger.info(f"图片下载成功: {img_info['filename']}")
            return True
            
        except Exception as e:
            self.logger.warning(f"图片下载失败 {img_info['url']}: {e}")
            return False
    
    def download_images(self, images: List[Dict], save_dir: Path) -> List[Dict]:
        """批量下载图片"""
        if not images:
            return []
        
        self.logger.info(f"开始下载 {len(images)} 张图片...")
        
        # 创建图片保存目录
        images_dir = save_dir / 'images'
        images_dir.mkdir(exist_ok=True)
        
        downloaded_images = []
        for img_info in images:
            if self.download_image(img_info, images_dir):
                downloaded_images.append(img_info)
        
        self.logger.info(f"图片下载完成: {len(downloaded_images)}/{len(images)} 张成功")
        return downloaded_images
    
    def generate_markdown(self, soup: BeautifulSoup, text_elements: List[Dict], 
                         tables: List[Dict], images: List[Dict], 
                         url: str, save_dir: Path) -> str:
        """生成Markdown文档"""
        self.logger.info("正在生成Markdown文档...")
        
        # 获取页面标题
        title = soup.find('title')
        page_title = title.get_text().strip() if title else "网页内容"
        
        # 生成文档头部
        markdown_content = f"""# {page_title}

**抓取时间**: {time.strftime('%Y-%m-%d %H:%M:%S')}  
**原始URL**: {url}  
**抓取状态**: 成功

## 目录

"""
        
        # 生成目录
        toc_items = []
        for element in text_elements:
            if element['type'].startswith('heading_'):
                level = element['level']
                anchor = re.sub(r'[^\w\s-]', '', element['content']).strip()
                anchor = re.sub(r'[-\s]+', '-', anchor).lower()
                toc_items.append(f"{'  ' * (level - 1)}- [{element['content']}](#{anchor})")
        
        if tables:
            toc_items.append("- [表格内容](#表格内容)")
        if images:
            toc_items.append("- [图片内容](#图片内容)")
        
        markdown_content += '\n'.join(toc_items) + '\n\n'
        
        # 生成正文内容
        markdown_content += "## 正文内容\n\n"
        
        for element in text_elements:
            if element['type'].startswith('heading_'):
                level = element['level']
                markdown_content += f"{'#' * level} {element['content']}\n\n"
            elif element['type'] == 'paragraph':
                markdown_content += f"{element['content']}\n\n"
            elif element['type'] == 'list':
                for item in element['content']:
                    prefix = "1. " if element['ordered'] else "- "
                    markdown_content += f"{prefix}{item}\n"
                markdown_content += "\n"
        
        # 生成表格内容
        if tables:
            markdown_content += "## 表格内容\n\n"
            
            for table in tables:
                markdown_content += f"### 表格 {table['index']}\n\n"
                markdown_content += table['markdown'] + "\n\n"
                
                # 如果表格行数超过10，生成Excel文件
                if table['rows'] > 10:
                    excel_filename = f"{page_title}_表格{table['index']}.xlsx"
                    excel_path = save_dir / excel_filename
                    
                    try:
                        df = pd.DataFrame(table['data'])
                        df.to_excel(excel_path, index=False)
                        markdown_content += f"*注：此表格数据量较大，已单独导出为Excel文件: [{excel_filename}](./{excel_filename})*\n\n"
                        self.logger.info(f"表格导出为Excel: {excel_filename}")
                    except Exception as e:
                        self.logger.warning(f"Excel导出失败: {e}")
        
        # 生成图片内容
        if images:
            markdown_content += "## 图片内容\n\n"
            
            for img in images:
                img_path = f"./images/{img['filename']}"
                alt_text = img['alt'] or f"图片 {img['index']}"
                markdown_content += f"![{alt_text}]({img_path})\n\n"
                if img['title']:
                    markdown_content += f"*{img['title']}*\n\n"
        
        return markdown_content
    
    def save_content(self, markdown_content: str, save_dir: Path, page_title: str):
        """保存内容到文件"""
        # 清理文件名
        safe_title = re.sub(r'[^\w\s-]', '', page_title).strip()
        safe_title = re.sub(r'[-\s]+', '_', safe_title)
        
        # 保存Markdown文件
        md_file = save_dir / f"{safe_title}.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        self.logger.info(f"Markdown文档已保存: {md_file}")
    
    def crawl_url(self, url: str, progress_callback=None) -> bool:
        """抓取单个URL"""
        try:
            save_path = Path(self.config['save_path'])
            
            # 创建保存目录
            save_path.mkdir(parents=True, exist_ok=True)
            
            if progress_callback:
                progress_callback(f"开始抓取: {url}")
            
            # 获取页面内容
            soup = self.fetch_page_content(url)
            if not soup:
                if progress_callback:
                    progress_callback(f"❌ 无法获取页面内容: {url}")
                return False
            
            # 提取各种内容
            text_elements = self.extract_text_content(soup)
            tables = self.extract_tables(soup)
            images = self.extract_images(soup, url)
            
            # 下载图片
            downloaded_images = self.download_images(images, save_path)
            
            # 生成Markdown文档
            markdown_content = self.generate_markdown(
                soup, text_elements, tables, downloaded_images, url, save_path
            )
            
            # 保存内容
            page_title = soup.find('title')
            title_text = page_title.get_text().strip() if page_title else "网页内容"
            self.save_content(markdown_content, save_path, title_text)
            
            if progress_callback:
                progress_callback(f"✅ 抓取完成: {title_text}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"抓取过程中发生错误: {e}")
            if progress_callback:
                progress_callback(f"❌ 抓取失败: {url} - {str(e)}")
            return False


class WebCrawlerGUI:
    """网页抓取工具图形界面（无需管理员权限版本）"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("网页内容结构化抓取工具 - 无需管理员权限")
        self.root.geometry("900x700")
        
        # 初始化抓取器
        self.crawler = None
        self.is_crawling = False
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置标题
        title_label = ttk.Label(main_frame, text="网页内容结构化抓取工具", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # 说明文本
        info_label = ttk.Label(main_frame, text="无需管理员权限版本 - 支持手动Cookie输入", 
                              font=("Arial", 10), foreground="blue")
        info_label.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        # URL输入区域
        url_frame = ttk.LabelFrame(main_frame, text="网页地址输入", padding="10")
        url_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # URL输入说明
        url_help = ttk.Label(url_frame, text="请输入要抓取的网页地址，每行一个地址：")
        url_help.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # URL输入文本框
        self.url_text = scrolledtext.ScrolledText(url_frame, height=6, width=80)
        self.url_text.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 示例URL
        example_urls = """https://book.douban.com/subject/37388858/
https://www.douban.com/people/178226687/
https://movie.douban.com/subject/1292052/"""
        self.url_text.insert(tk.END, example_urls)
        
        # Cookie输入区域
        cookie_frame = ttk.LabelFrame(main_frame, text="Cookie设置（可选）", padding="10")
        cookie_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Cookie说明
        cookie_help = ttk.Label(cookie_frame, text="如果需要登录状态，可以手动输入Cookie（从浏览器开发者工具复制）:")
        cookie_help.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # Cookie输入文本框
        self.cookie_text = scrolledtext.ScrolledText(cookie_frame, height=4, width=80)
        self.cookie_text.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Cookie帮助按钮
        cookie_help_btn = ttk.Button(cookie_frame, text="如何获取Cookie？", command=self.show_cookie_help)
        cookie_help_btn.grid(row=2, column=0, sticky=tk.W)
        
        # 配置区域
        config_frame = ttk.LabelFrame(main_frame, text="配置选项", padding="10")
        config_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 保存路径
        ttk.Label(config_frame, text="保存路径:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.save_path_var = tk.StringVar(value="./output")
        save_path_entry = ttk.Entry(config_frame, textvariable=self.save_path_var, width=40)
        save_path_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # 浏览按钮
        browse_btn = ttk.Button(config_frame, text="浏览", command=self.browse_save_path)
        browse_btn.grid(row=0, column=2, padx=(5, 0))
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=(0, 10))
        
        # 开始抓取按钮
        self.start_btn = ttk.Button(button_frame, text="开始抓取", command=self.start_crawling)
        self.start_btn.grid(row=0, column=0, padx=(0, 10))
        
        # 停止按钮
        self.stop_btn = ttk.Button(button_frame, text="停止", command=self.stop_crawling, state="disabled")
        self.stop_btn.grid(row=0, column=1, padx=(0, 10))
        
        # 清空按钮
        clear_btn = ttk.Button(button_frame, text="清空", command=self.clear_urls)
        clear_btn.grid(row=0, column=2, padx=(0, 10))
        
        # 进度区域
        progress_frame = ttk.LabelFrame(main_frame, text="抓取进度", padding="10")
        progress_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 进度文本
        self.progress_text = scrolledtext.ScrolledText(progress_frame, height=8, width=80)
        self.progress_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(6, weight=1)
        url_frame.columnconfigure(0, weight=1)
        cookie_frame.columnconfigure(0, weight=1)
        config_frame.columnconfigure(1, weight=1)
        progress_frame.columnconfigure(0, weight=1)
        progress_frame.rowconfigure(1, weight=1)
        
    def show_cookie_help(self):
        """显示Cookie帮助信息"""
        help_text = """如何获取Cookie：

1. 在浏览器中打开目标网站并登录
2. 按F12打开开发者工具
3. 切换到"Network"（网络）标签
4. 刷新页面或访问需要抓取的页面
5. 在请求列表中找到目标页面的请求
6. 点击该请求，在右侧找到"Request Headers"
7. 复制"Cookie"字段的值
8. 粘贴到上面的文本框中

注意：
- Cookie格式：name1=value1; name2=value2; name3=value3
- 不要包含"Cookie:"前缀
- 确保Cookie是有效的（未过期）"""
        
        messagebox.showinfo("Cookie获取帮助", help_text)
    
    def browse_save_path(self):
        """浏览保存路径"""
        path = filedialog.askdirectory()
        if path:
            self.save_path_var.set(path)
    
    def clear_urls(self):
        """清空URL输入"""
        self.url_text.delete(1.0, tk.END)
    
    def parse_urls(self) -> List[str]:
        """解析输入的URL"""
        urls_text = self.url_text.get(1.0, tk.END).strip()
        if not urls_text:
            return []
        
        # 按行分割URL
        urls = []
        for line in urls_text.split('\n'):
            line = line.strip()
            if line and line.startswith('http'):
                urls.append(line)
        
        return urls
    
    def update_progress(self, message: str):
        """更新进度显示"""
        self.progress_text.insert(tk.END, f"{time.strftime('%H:%M:%S')} - {message}\n")
        self.progress_text.see(tk.END)
        self.root.update_idletasks()
    
    def start_crawling(self):
        """开始抓取"""
        if self.is_crawling:
            return
        
        # 解析URL
        urls = self.parse_urls()
        if not urls:
            messagebox.showerror("错误", "请输入至少一个有效的网页地址")
            return
        
        # 更新配置
        config = {
            "browser_type": "chrome",
            "save_path": self.save_path_var.get(),
            "exclude_selectors": [
                ".ad", ".advertisement", ".popup", ".modal", ".sidebar",
                ".footer", ".header", ".navigation", ".nav", ".menu",
                ".cookie-notice", ".privacy-policy", ".contact-us",
                ".social-media", ".share-buttons", ".comments",
                ".related-posts", ".recommendations"
            ]
        }
        
        # 保存配置
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        # 清空进度显示
        self.progress_text.delete(1.0, tk.END)
        
        # 更新UI状态
        self.is_crawling = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        
        # 在新线程中执行抓取
        self.crawling_thread = threading.Thread(target=self.crawl_urls, args=(urls,))
        self.crawling_thread.daemon = True
        self.crawling_thread.start()
    
    def stop_crawling(self):
        """停止抓取"""
        self.is_crawling = False
        self.update_progress("正在停止抓取...")
    
    def crawl_urls(self, urls: List[str]):
        """抓取多个URL"""
        try:
            # 初始化抓取器
            self.update_progress("正在初始化抓取器...")
            self.crawler = WebKnowledgeCrawler()
            
            # 添加手动Cookie
            cookie_text = self.cookie_text.get(1.0, tk.END).strip()
            if cookie_text:
                self.update_progress("正在添加手动Cookie...")
                domain = urlparse(urls[0]).netloc
                if self.crawler.add_cookies_manually(cookie_text, domain):
                    self.update_progress("✅ Cookie添加成功")
                else:
                    self.update_progress("⚠️ Cookie添加失败，继续使用默认设置")
            
            total_urls = len(urls)
            success_count = 0
            
            for i, url in enumerate(urls):
                if not self.is_crawling:
                    self.update_progress("抓取已停止")
                    break
                
                # 更新进度条
                progress = (i / total_urls) * 100
                self.progress_var.set(progress)
                
                # 抓取单个URL
                self.update_progress(f"正在抓取 ({i+1}/{total_urls}): {url}")
                
                def progress_callback(message):
                    self.update_progress(f"  {message}")
                
                if self.crawler.crawl_url(url, progress_callback):
                    success_count += 1
                
                # 短暂延迟
                time.sleep(1)
            
            # 完成
            self.progress_var.set(100)
            self.update_progress(f"抓取完成！成功: {success_count}/{total_urls}")
            
            if success_count > 0:
                messagebox.showinfo("完成", f"抓取完成！\n成功: {success_count}/{total_urls}\n保存路径: {self.save_path_var.get()}")
            
        except Exception as e:
            self.update_progress(f"❌ 抓取过程中发生错误: {str(e)}")
            messagebox.showerror("错误", f"抓取过程中发生错误:\n{str(e)}")
        
        finally:
            # 恢复UI状态
            self.is_crawling = False
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.progress_var.set(0)
    
    def run(self):
        """运行GUI"""
        self.root.mainloop()


def main():
    """主函数"""
    try:
        app = WebCrawlerGUI()
        app.run()
    except Exception as e:
        print(f"程序运行错误: {e}")
        messagebox.showerror("错误", f"程序运行错误:\n{str(e)}")


if __name__ == "__main__":
    main()
