import json
import os
import sys

class ReportConfigManager:
    def __init__(self):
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
        self.config_path = os.path.join(user_data_path, 'config', 'reports.json')
        self.default_config_path = os.path.join(base_path, 'config', 'reports.json')
        
        # 确保用户配置目录存在
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        
    def load_reports(self):
        # 首先尝试加载用户配置
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        # 如果没有用户配置，尝试加载默认配置
        elif os.path.exists(self.default_config_path):
            with open(self.default_config_path, 'r', encoding='utf-8') as f:
                default_config = json.load(f)
                # 保存一份到用户目录
                self.save_reports(default_config)
                return default_config
        return self._get_default_reports()
    
    def save_reports(self, reports):
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(reports, f, ensure_ascii=False, indent=2)
        return True
    
    def add_report(self, name, query, filters=None, description=""):
        reports = self.load_reports()
        reports[name] = {
            'name': name,
            'query': query,
            'filters': filters or [],
            'description': description
        }
        self.save_reports(reports)
        return True
    
    def delete_report(self, name):
        reports = self.load_reports()
        if name in reports:
            del reports[name]
            self.save_reports(reports)
            return True
        return False
    
    def update_report(self, old_name, new_name, query, filters=None, description=""):
        reports = self.load_reports()
        if old_name in reports:
            if old_name != new_name:
                del reports[old_name]
            reports[new_name] = {
                'name': new_name,
                'query': query,
                'filters': filters or [],
                'description': description
            }
            self.save_reports(reports)
            return True
        return False
    
    def _get_default_reports(self):
        default_reports = {
            "订单统计": {
                "name": "订单统计",
                "description": "查看订单相关数据统计",
                "query": "SELECT * FROM orders WHERE 1=1",
                "date_field": "created_at",
                "filters": [
                    {"name": "start_date", "label": "开始日期", "type": "date", "placeholder": "开始日期"},
                    {"name": "end_date", "label": "结束日期", "type": "date", "placeholder": "结束日期"},
                    {"name": "status", "label": "订单状态", "type": "select", "options": [
                        {"label": "全部", "value": "全部"},
                        {"label": "待支付", "value": 0},
                        {"label": "已支付", "value": 1},
                        {"label": "已发货", "value": 2},
                        {"label": "已完成", "value": 3},
                        {"label": "已取消", "value": 4}
                    ]}
                ]
            },
            "工作量统计": {
                "name": "工作量统计",
                "description": "查看工作量相关数据",
                "query": "SELECT * FROM workload WHERE 1=1",
                "date_field": "created_at",
                "filters": [
                    {"name": "start_date", "label": "开始日期", "type": "date", "placeholder": "开始日期"},
                    {"name": "end_date", "label": "结束日期", "type": "date", "placeholder": "结束日期"},
                    {"name": "user", "label": "操作人", "type": "text", "placeholder": "请输入操作人"}
                ]
            }
        }
        self.save_reports(default_reports)
        return default_reports
