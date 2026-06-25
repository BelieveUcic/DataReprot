import psycopg2
from psycopg2 import Error
import json
import os
import sys

class DatabaseManager:
    def __init__(self):
        self.connection = None
        # 获取应用路径，支持打包后的运行
        if getattr(sys, 'frozen', False):
            # PyInstaller 打包后的路径
            base_path = sys._MEIPASS
            # 用户数据保存路径（可写路径）
            user_data_path = os.path.dirname(sys.executable)
        else:
            # 开发环境路径
            base_path = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            user_data_path = base_path
        
        # 配置文件路径：优先用户目录，其次程序目录
        self.config_path = os.path.join(user_data_path, 'config', 'db_config.json')
        self.default_config_path = os.path.join(base_path, 'config', 'db_config.json')
        
        # 确保用户配置目录存在
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
    
    def connect(self, host, port, database, user, password):
        try:
            self.connection = psycopg2.connect(
                host=host,
                port=port,
                database=database,
                user=user,
                password=password
            )
            return True, "连接成功"
        except Error as e:
            return False, f"连接失败: {str(e)}"
    
    def disconnect(self):
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def is_connected(self):
        return self.connection is not None and self.connection.closed == 0
    
    def execute_query(self, query, params=None):
        if not self.is_connected():
            return None, "未连接到数据库"
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            results = cursor.fetchall() if cursor.description else []
            cursor.close()
            return (columns, results), None
        except Error as e:
            return None, f"查询执行失败: {str(e)}"
    
    def execute_update(self, query, params=None):
        if not self.is_connected():
            return None, "未连接到数据库"
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            self.connection.commit()
            affected_rows = cursor.rowcount
            cursor.close()
            return affected_rows, None
        except Error as e:
            self.connection.rollback()
            return None, f"执行失败: {str(e)}"
    
    def get_views(self):
        query = """
            SELECT table_name, obj_description(table_name::regclass) as comment
            FROM information_schema.views
            WHERE table_schema = 'public'
            ORDER BY table_name
        """
        result, error = self.execute_query(query)
        if error:
            return [], error
        return result[1] if result else [], None
    
    def get_view_columns(self, view_name):
        query = """
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = %s
            ORDER BY ordinal_position
        """
        result, error = self.execute_query(query, (view_name,))
        if error:
            return [], error
        return result[1] if result else [], None
    
    def save_config(self, config):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    def load_config(self):
        # 首先尝试加载用户配置
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        # 如果没有用户配置，尝试加载默认配置
        elif os.path.exists(self.default_config_path):
            with open(self.default_config_path, 'r', encoding='utf-8') as f:
                default_config = json.load(f)
                # 保存一份到用户目录
                self.save_config(default_config)
                return default_config
        return None
