import pymysql
from pymysql import Error
import pandas as pd

class MysqlConnection:
    def connect_to_mysql(self):
        try:
            # 建立数据库连接
            connection = pymysql.connect(
                host='localhost',
                port=3306,
                user='root',
                password='meng0208',
                database='test1'
            )
            
            if connection:
                print("成功连接到MySQL数据库！")
                
                # 创建游标对象
                cursor = connection.cursor()
                
                # 查看表结构
                cursor.execute("DESCRIBE sales_data")
                columns = cursor.fetchall()
                
                print("\n表结构：")
                for column in columns:
                    print(column)
                
                # 查看表中的数据
                cursor.execute("SELECT * FROM sales_data LIMIT 5")
                rows = cursor.fetchall()
                
                print("\n表中的前5条数据：")
                for row in rows:
                    print(row)
                    
                return connection, cursor
                
        except Error as e:
            print(f"连接数据库时出错: {e}")
            return None, None

    def close_connection(self, connection, cursor):
        if cursor:
            cursor.close()
        if connection:
            connection.close()
            print("\n数据库连接已关闭")

if __name__ == "__main__":
    db = MysqlConnection()
    connection, cursor = db.connect_to_mysql()
    if connection:
        db.close_connection(connection, cursor) 