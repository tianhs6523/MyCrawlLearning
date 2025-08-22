import requests
from lxml import etree
import pandas as pd
import pymysql
from pymysql.cursors import DictCursor

def initRequest():
    print("初始化请求...")
    try:
        print("开始发送请求...")
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get('https://books.toscrape.com/', headers=headers)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)
        response.encoding = 'utf-8'  # 设置正确的编码
        print(f"请求成功！状态码: {response.status_code}")
        print(f"网页内容长度: {len(response.text)} 字符")
        return response
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP错误: {http_err}")
    except requests.exceptions.ConnectionError as conn_err:
        print(f"连接错误: {conn_err}")
    except requests.exceptions.Timeout as timeout_err:
        print(f"请求超时: {timeout_err}")
    except requests.exceptions.RequestException as req_err:
        print(f"请求错误: {req_err}")
    return None

class DatabaseManager:
    def __init__(self, host='localhost', user='root', password='Ths12345', charset='utf8mb4'):
        """初始化数据库管理器"""
        self.connection = None
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'charset': charset
        }

    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = pymysql.connect(**self.config)
            return True
        except Exception as e:                  
            print(f"数据库连接错误: {e}")
            return False

    def init_database(self):
        """初始化数据库并创建表"""
        try:
            if not self.connection and not self.connect():
                return False

            with self.connection.cursor() as cursor:
                # 创建数据库（如果不存在）
                cursor.execute("CREATE DATABASE IF NOT EXISTS learn_spider")
                cursor.execute("USE learn_spider")
                
                # 创建表（如果不存在）
                create_table_sql = """
                CREATE TABLE IF NOT EXISTS books (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    rating INT,
                    price DECIMAL(10, 2),
                    stock INT,
                    url VARCHAR(512),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                """
                cursor.execute(create_table_sql)
                
                # 如果需要清空表数据
                cursor.execute("TRUNCATE TABLE books")
                
            self.connection.commit()
            return True
        except Exception as e:
            print(f"数据库初始化错误: {e}")
            self.close()
            return False

    def insert_book(self, book_info):
        """将书籍信息插入数据库"""
        try:
            with self.connection.cursor() as cursor:
                sql = """
                INSERT INTO books (title, rating, price, stock, url)
                VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    book_info['标题'][0],
                    book_info['评分'][0],
                    float(book_info['价格'][0]),
                    book_info['库存'][0],
                    book_info['链接'][0]
                ))
            self.connection.commit()
            return True
        except Exception as e:
            print(f"插入数据错误: {e}")
            return False

    def export_top3_by_price(self, outfile="books_top3.csv"):
        """导出价格最高的三本书"""
        try:
            import csv
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT title, price, stock, rating, url 
                    FROM books 
                    ORDER BY price DESC 
                    LIMIT 3
                """)
                rows = cursor.fetchall()

            if not rows:
                print("Top3 查询为空，未生成文件。")
                return False

            headers = ["title", "price", "stock", "rating", "url"]
            with open(outfile, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(headers)
                for r in rows:
                    if isinstance(r, dict):
                        w.writerow([r.get(h) for h in headers])
                    else:
                        w.writerow(list(r))
            print(f"已导出价格 Top3 → {outfile}")
            return True
        except Exception as e:
            print(f"导出 Top3 出错: {e}")
            return False

    def get_record_count(self):
        """获取记录数量"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as count FROM books")
                result = cursor.fetchone()
                return result[0] if result else 0
        except Exception as e:
            print(f"获取记录数量出错: {e}")
            return 0

    def close(self):
        """关闭数据库连接"""
        try:
            if self.connection:
                self.connection.close()
                self.connection = None
        except Exception as e:
            print(f"关闭数据库连接出错: {e}")

    def __enter__(self):
        """支持 with 语句"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """支持 with 语句"""
        self.close()

def insert_book_to_db(connection, book_info):
    """将书籍信息插入数据库"""
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO books (title, rating, price, stock, url)
            VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (
                book_info['标题'][0],
                book_info['评分'][0],
                float(book_info['价格'][0]),
                book_info['库存'][0],
                book_info['链接'][0]
            ))
        connection.commit()
        return True
    except Exception as e:
        print(f"插入数据错误: {e}")
        return False
def export_top3_by_price(connection, outfile="books_top3.csv"):
    try:
        import csv
        with connection.cursor() as cursor:
            cursor.execute("SELECT title, price, stock, rating, url FROM books ORDER BY price DESC LIMIT 3")
            rows = cursor.fetchall()
        # rows 在默认 cursor 下是 tuple，在 DictCursor 下是 dict。这里做个兼容：
        if not rows:
            print("Top3 查询为空，未生成文件。")
            return False
        headers = ["title", "price", "stock", "rating", "url"]
        with open(outfile, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(headers)
            for r in rows:
                if isinstance(r, dict):
                    w.writerow([r.get(h) for h in headers])
                else:
                    # tuple 顺序与 SELECT 字段一致
                    w.writerow(list(r))
        print(f"已导出价格 Top3 → {outfile}")
        return True
    except Exception as e:
        print(f"导出 Top3 出错: {e}")
        return False
def convert_rating_to_number(rating_text):
    """
    将英文星级转换为数字
    例如：'One' -> 1, 'Two' -> 2, etc.
    """
    rating_map = {
        'One': 1,
        'Two': 2,
        'Three': 3,
        'Four': 4,
        'Five': 5
    }
    return rating_map.get(rating_text, 0)  # 如果找不到对应的值，返回0

def get_book_stock(url, headers):
    """获取书籍的库存数量"""
    try:
        import time
        time.sleep(0.5)  # 添加延时，避免请求太快
        
        response = requests.get(url, headers=headers)
        response.encoding = 'utf-8'
        if response.status_code == 200:
            html = etree.HTML(response.text)
            # 使用修改后的XPath获取库存信息
            stock_info = html.xpath('//p[contains(@class, "availability")]//text()')
            if stock_info:
                stock_text = ''.join(stock_info).strip()
                import re
                # 从文本中提取数字
                stock_number = re.search(r'(\d+)', stock_text)
                if stock_number:
                    return int(stock_number.group(1))
                else:
                    print(f"库存文本: {stock_text}")  # 调试用
    except Exception as e:
        print(f"获取库存信息时出错: {e}")
    return 0

def analyzeResponse(response):
    if not response:
        print("没有响应内容可分析")
        return
    
    print("分析响应内容...")
    
    # 使用 with 语句确保数据库连接正确关闭
    with DatabaseManager() as db:
        if not db.init_database():
            print("数据库初始化失败，程序退出")
            return
        
        # 使用lxml解析HTML
        html = etree.HTML(response.text)
        
        # 使用xpath查找所有书籍列表项
        books = html.xpath('//*[@id="default"]/div/div/div/div/section/div[2]/ol/li')
        
        base_url = 'https://books.toscrape.com/'
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        csv_file = 'books_data.csv'
        print("\n找到的书籍信息：")
        
        # 遍历每本书并逐个保存
        for i, book in enumerate(books, 1):
            try:
                # 获取标题
                title = book.xpath('.//article/h3/a/@title')[0]
                # 获取链接
                book_url = book.xpath('.//article/h3/a/@href')[0]
                # 获取评星class
                star_class = book.xpath('.//article/p[contains(@class, "star-rating")]/@class')[0]
                # 从class中提取星级文本
                rating_text = star_class.split()[-1]
                # 转换为数字
                rating_number = convert_rating_to_number(rating_text)
                # 获取价格
                price = book.xpath('.//article/div[2]/p[1]/text()')[0]
                
                # 构建完整的URL并获取库存信息
                full_url = base_url + 'catalogue/' + book_url.split('/')[-2] + '/index.html'
                stock = get_book_stock(full_url, headers)
                
                # 将书籍信息保存为DataFrame并追加到CSV
                book_info = {
                    '标题': [title],
                    '评分': [rating_number],
                    '价格': [price.replace('£', '')],  # 移除英镑符号以便后续数据分析
                    '库存': [stock],
                    '链接': [full_url]
                }
                df = pd.DataFrame(book_info)
                
                # 保存到CSV文件
                if i == 1:
                    df.to_csv(csv_file, mode='w', index=False, encoding='utf-8-sig')
                else:
                    df.to_csv(csv_file, mode='a', header=False, index=False, encoding='utf-8-sig')
                
                # 保存到数据库
                if db.insert_book(book_info):
                    db_status = "已保存到数据库"
                else:
                    db_status = "保存到数据库失败"
                
                print(f"- {title}")
                print(f"  评分: {rating_number} 星{'⭐' * rating_number}")
                print(f"  价格: {price}")
                print(f"  库存: {stock} 本")
                print(f"  链接: {full_url}")
                print(f"  已保存到 {csv_file}")
                print(f"  {db_status}")
                print()
            
            except Exception as e:
                print(f"处理第 {i} 本书时出错: {e}")
                continue
        
        # 所有书籍处理完成后，导出Top3
        db.export_top3_by_price(outfile="books_top3.csv")
        
        # 读取完整的CSV文件来显示统计信息
        try:
            final_df = pd.read_csv(csv_file)
            print("\n数据统计：")
            print(f"总计书籍数量: {len(final_df)}")
            print(f"平均评分: {final_df['评分'].mean():.2f}")
            print(f"平均价格: £{final_df['价格'].astype(float).mean():.2f}")
            print(f"平均库存: {final_df['库存'].mean():.2f}")
            print(f"最高评分书籍: {final_df.loc[final_df['评分'].idxmax(), '标题']}")
            print(f"最低评分书籍: {final_df.loc[final_df['评分'].idxmin(), '标题']}")
        except Exception as e:
            print(f"生成统计信息时出错: {e}")
        
        # 显示数据库中的记录数
        record_count = db.get_record_count()
        print(f"\n数据库中的记录数: {record_count}")
        
        print("\n分析完成。")



if __name__ == '__main__':
    response = initRequest()
    if response:
        analyzeResponse(response)





