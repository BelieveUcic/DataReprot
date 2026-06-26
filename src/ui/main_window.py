import sys
import os
import json
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QListWidget, QListWidgetItem, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QFormLayout, QLineEdit, QDateEdit,
    QComboBox, QMessageBox, QDialog, QDialogButtonBox, QTextEdit,
    QGroupBox, QFileDialog
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.database import DatabaseManager
from models.report_config import ReportConfigManager
from utils.exporter import ReportExporter


class ConnectDialog(QDialog):
    def __init__(self, parent=None, config=None):
        super().__init__(parent)
        self.setWindowTitle("🔌 数据库连接")
        self.config = config or {}
        self.setup_ui()
        
    def setup_ui(self):
        self.resize(450, 350)
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QLineEdit {
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 8px 12px;
                background-color: #ffffff;
                color: #212529;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #86b7fe;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)
        
        title = QLabel("🔌 数据库连接")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #212529; padding-bottom: 10px;")
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self.host_input = QLineEdit(self.config.get('host', 'localhost'))
        self.host_input.setPlaceholderText("例如: localhost")
        self.port_input = QLineEdit(self.config.get('port', '5432'))
        self.port_input.setPlaceholderText("例如: 5432")
        self.database_input = QLineEdit(self.config.get('database', ''))
        self.database_input.setPlaceholderText("请输入数据库名")
        self.user_input = QLineEdit(self.config.get('user', ''))
        self.user_input.setPlaceholderText("请输入用户名")
        self.password_input = QLineEdit(self.config.get('password', ''))
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请输入密码")
        
        form_layout.addRow("🌐 主机:", self.host_input)
        form_layout.addRow("🔢 端口:", self.port_input)
        form_layout.addRow("🗄️ 数据库:", self.database_input)
        form_layout.addRow("👤 用户:", self.user_input)
        form_layout.addRow("🔐 密码:", self.password_input)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        connect_btn = QPushButton("🔌 连接")
        connect_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("✖ 取消")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(connect_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        
    def get_config(self):
        return {
            'host': self.host_input.text(),
            'port': self.port_input.text(),
            'database': self.database_input.text(),
            'user': self.user_input.text(),
            'password': self.password_input.text()
        }


class ReportManageDialog(QDialog):
    def __init__(self, parent=None, report_data=None):
        super().__init__(parent)
        self.setWindowTitle("✏️ 编辑报表" if report_data else "➕ 添加报表")
        self.report_data = report_data or {}
        self.setup_ui()
        
    def setup_ui(self):
        self.resize(700, 600)
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QGroupBox {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 12px;
                font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
            }
            QLineEdit, QTextEdit {
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 8px 12px;
                background-color: #ffffff;
                color: #212529;
                font-size: 14px;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 1px solid #86b7fe;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel("✏️ 编辑报表" if self.report_data else "➕ 添加报表")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #212529;")
        layout.addWidget(title)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self.name_input = QLineEdit(self.report_data.get('name', ''))
        self.name_input.setPlaceholderText("请输入报表名称")
        self.desc_input = QLineEdit(self.report_data.get('description', ''))
        self.desc_input.setPlaceholderText("请输入报表描述")
        self.query_input = QTextEdit(self.report_data.get('query', 'SELECT * FROM table_name WHERE 1=1'))
        self.query_input.setMinimumHeight(120)
        self.query_input.setPlaceholderText("请输入SQL查询语句")
        
        form_layout.addRow("📝 报表名称:", self.name_input)
        form_layout.addRow("📄 报表描述:", self.desc_input)
        form_layout.addRow("🔍 SQL查询:", self.query_input)
        
        layout.addLayout(form_layout)
        
        filters_group = QGroupBox("⚙️ 筛选条件配置 (JSON格式)")
        self.filters_input = QTextEdit()
        self.filters_input.setMinimumHeight(120)
        default_filters = '''[
    {"name": "start_date", "label": "开始日期", "type": "date", "placeholder": "开始日期"},
    {"name": "end_date", "label": "结束日期", "type": "date", "placeholder": "结束日期"},
    {"name": "status", "label": "状态", "type": "select", "options": [
        {"label": "全部", "value": "全部"},
        {"label": "待支付", "value": 0},
        {"label": "已支付", "value": 1},
        {"label": "已完成", "value": 3}
    ]}
]'''
        try:
            filters = self.report_data.get('filters', [])
            if filters:
                self.filters_input.setText(json.dumps(filters, ensure_ascii=False, indent=2))
            else:
                self.filters_input.setText(default_filters)
        except Exception:
            self.filters_input.setText(default_filters)
        
        filter_layout = QVBoxLayout()
        filter_layout.setContentsMargins(20, 20, 20, 20)
        filter_layout.addWidget(self.filters_input)
        filters_group.setLayout(filter_layout)
        layout.addWidget(filters_group)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        save_btn = QPushButton("💾 保存")
        save_btn.clicked.connect(self.validate_and_accept)
        cancel_btn = QPushButton("✖ 取消")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def validate_and_accept(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "警告", "报表名称不能为空")
            return
        
        try:
            filters_text = self.filters_input.toPlainText()
            if filters_text.strip():
                json.loads(filters_text)
        except json.JSONDecodeError as e:
            QMessageBox.warning(self, "警告", f"筛选条件JSON格式错误: {str(e)}")
            return
        
        self.accept()
        
    def get_report_data(self):
        try:
            filters = json.loads(self.filters_input.toPlainText())
        except Exception:
            filters = []
        return {
            'name': self.name_input.text().strip(),
            'description': self.desc_input.text(),
            'query': self.query_input.toPlainText(),
            'filters': filters
        }


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.report_config = ReportConfigManager()
        self.current_report = None
        self.filter_widgets = {}
        self.debug_mode = False  # 调试模式
        self.last_query = None
        self.last_result = None
        
        # 分页相关
        self.all_data = []  # 保存全部查询结果
        self.current_page = 1
        self.page_size = 50
        self.total_pages = 0
        
        self.setup_ui()
        self.load_reports()
        
    def setup_ui(self):
        self.setWindowTitle("PSQL 数据报表工具")
        self.setGeometry(100, 100, 1400, 900)
        
        # Bootstrap 风格的样式表
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            
            /* 顶部导航栏 */
            QWidget#header {
                background-color: #ffffff;
                border-bottom: 1px solid #dee2e6;
                padding: 10px;
            }
            
            /* 按钮样式 */
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 500;
            }
            
            QPushButton:hover {
                background-color: #0b5ed7;
            }
            
            QPushButton:pressed {
                background-color: #0a58ca;
            }
            
            QPushButton:disabled {
                background-color: #6c757d;
            }
            
            QPushButton#secondaryBtn {
                background-color: #6c757d;
            }
            
            QPushButton#secondaryBtn:hover {
                background-color: #5c636a;
            }
            
            QPushButton#successBtn {
                background-color: #198754;
            }
            
            QPushButton#successBtn:hover {
                background-color: #157347;
            }
            
            /* 侧边栏列表 */
            QListWidget {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 4px;
                outline: none;
            }
            
            QListWidget::item {
                padding: 12px 16px;
                border-radius: 6px;
                margin: 2px 4px;
                color: #212529;
            }
            
            QListWidget::item:hover {
                background-color: #e9ecef;
            }
            
            QListWidget::item:selected {
                background-color: #0d6efd;
                color: white;
            }
            
            /* 卡片样式 */
            QGroupBox {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 12px;
                font-weight: 600;
                color: #212529;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
            }
            
            /* 输入框 */
            QLineEdit, QComboBox, QDateEdit {
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 8px 12px;
                background-color: #ffffff;
                color: #212529;
                font-size: 14px;
            }
            
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 1px solid #86b7fe;
                background-color: #ffffff;
            }
            
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #6c757d;
            }
            
            /* 表格 */
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                gridline-color: #dee2e6;
                outline: none;
            }
            
            QTableWidget::item {
                padding: 8px;
            }
            
            QTableWidget::item:selected {
                background-color: #cfe2ff;
                color: #052c65;
            }
            
            QHeaderView::section {
                background-color: #f8f9fa;
                color: #495057;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #dee2e6;
                font-weight: 600;
            }
            
            /* 标签 */
            QLabel {
                color: #212529;
            }
            
            /* 分隔线 */
            QSplitter::handle {
                background-color: #dee2e6;
                width: 1px;
            }
        """)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 顶部导航栏
        header = QWidget()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 15, 20, 15)
        
        app_title = QLabel("📊 PSQL 数据报表工具")
        app_title.setFont(QFont("Arial", 18, QFont.Bold))
        header_layout.addWidget(app_title)
        header_layout.addStretch()
        
        self.connect_btn = QPushButton("🔌 连接数据库")
        self.connect_btn.clicked.connect(self.connect_database)
        self.disconnect_btn = QPushButton("✖ 断开连接")
        self.disconnect_btn.setObjectName("secondaryBtn")
        self.disconnect_btn.setEnabled(False)
        self.disconnect_btn.clicked.connect(self.disconnect_database)
        self.manage_reports_btn = QPushButton("⚙️ 管理报表")
        self.manage_reports_btn.setObjectName("secondaryBtn")
        self.manage_reports_btn.clicked.connect(self.manage_reports)
        self.debug_btn = QPushButton("🔍 调试信息")
        self.debug_btn.setObjectName("secondaryBtn")
        self.debug_btn.clicked.connect(self.show_debug_info)
        
        self.status_label = QLabel("状态: 未连接")
        self.status_label.setStyleSheet("color: #6c757d; padding: 0 20px;")
        
        header_layout.addWidget(self.status_label)
        header_layout.addWidget(self.connect_btn)
        header_layout.addWidget(self.disconnect_btn)
        header_layout.addWidget(self.manage_reports_btn)
        header_layout.addWidget(self.debug_btn)
        
        main_layout.addWidget(header)
        
        # 主内容区域
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        # 左侧侧边栏
        left_widget = QWidget()
        left_widget.setFixedWidth(280)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        sidebar_title = QLabel("报表分类")
        sidebar_title.setFont(QFont("Arial", 14, QFont.Bold))
        sidebar_title.setStyleSheet("padding: 8px 4px; color: #495057;")
        left_layout.addWidget(sidebar_title)
        
        self.report_list = QListWidget()
        self.report_list.itemClicked.connect(self.select_report)
        left_layout.addWidget(self.report_list)
        
        content_layout.addWidget(left_widget)
        
        # 右侧主内容区
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(15)
        
        # 报表标题区域
        self.report_title = QLabel("👆 请从左侧选择一个报表")
        self.report_title.setFont(QFont("Arial", 20, QFont.Bold))
        self.report_title.setStyleSheet("color: #212529; padding: 5px 0;")
        right_layout.addWidget(self.report_title)
        
        # 搜索条件卡片
        self.filter_group = QGroupBox("🔍 搜索条件")
        self.filter_layout = QFormLayout()
        self.filter_layout.setContentsMargins(20, 20, 20, 20)
        self.filter_layout.setSpacing(15)
        self.filter_group.setLayout(self.filter_layout)
        right_layout.addWidget(self.filter_group)
        
        # 操作按钮区域
        search_btn_layout = QHBoxLayout()
        search_btn_layout.setSpacing(10)
        
        self.search_btn = QPushButton("📊 查询数据")
        self.search_btn.setObjectName("successBtn")
        self.search_btn.clicked.connect(self.execute_query)
        self.search_btn.setEnabled(False)
        
        self.export_excel_btn = QPushButton("📥 导出Excel")
        self.export_excel_btn.clicked.connect(lambda: self.export_excel())
        self.export_excel_btn.setEnabled(False)
        
        self.export_pdf_btn = QPushButton("📄 导出PDF")
        self.export_pdf_btn.clicked.connect(lambda: self.export_pdf())
        self.export_pdf_btn.setEnabled(False)
        
        search_btn_layout.addWidget(self.search_btn)
        search_btn_layout.addStretch()
        search_btn_layout.addWidget(self.export_excel_btn)
        search_btn_layout.addWidget(self.export_pdf_btn)
        right_layout.addLayout(search_btn_layout)
        
        # 结果表格
        self.result_table = QTableWidget()
        self.result_table.setAlternatingRowColors(True)
        self.result_table.setStyleSheet("alternate-background-color: #f8f9fa;")
        right_layout.addWidget(self.result_table)
        
        # 分页控件
        pagination_layout = QHBoxLayout()
        pagination_layout.setContentsMargins(0, 10, 0, 0)
        
        self.pagination_label = QLabel("暂无数据")
        self.pagination_label.setStyleSheet("color: #495057;")
        
        self.prev_btn = QPushButton("◀ 上一页")
        self.prev_btn.setObjectName("secondaryBtn")
        self.prev_btn.setEnabled(False)
        self.prev_btn.clicked.connect(self.prev_page)
        
        self.page_label = QLabel("第 1 页 / 共 1 页")
        self.page_label.setStyleSheet("color: #495057; padding: 0 10px;")
        
        self.next_btn = QPushButton("下一页 ▶")
        self.next_btn.setObjectName("secondaryBtn")
        self.next_btn.setEnabled(False)
        self.next_btn.clicked.connect(self.next_page)
        
        pagination_layout.addWidget(self.pagination_label)
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.prev_btn)
        pagination_layout.addWidget(self.page_label)
        pagination_layout.addWidget(self.next_btn)
        
        right_layout.addLayout(pagination_layout)
        
        content_layout.addWidget(right_widget, 1)
        
        main_layout.addWidget(content_widget, 1)
        
    def load_reports(self):
        self.report_list.clear()
        reports = self.report_config.load_reports()
        for name in reports:
            item = QListWidgetItem(name)
            item.setData(Qt.UserRole, reports[name])
            self.report_list.addItem(item)
            
    def select_report(self, item):
        self.current_report = item.data(Qt.UserRole)
        self.report_title.setText(self.current_report['name'])
        self.setup_filters()
        self.search_btn.setEnabled(self.db_manager.is_connected())
        self.export_excel_btn.setEnabled(False)
        self.export_pdf_btn.setEnabled(False)
        self.result_table.setRowCount(0)
        self.result_table.setColumnCount(0)
        
    def setup_filters(self):
        for i in reversed(range(self.filter_layout.count())):
            self.filter_layout.itemAt(i).widget().setParent(None)
        self.filter_widgets = {}
        
        if not self.current_report:
            return
            
        filters = self.current_report.get('filters', [])
        
        for f in filters:
            if f['type'] == 'daterange':
            # 日期范围选择器
                # 创建操作符选择
                operator_widget = QComboBox()
                operator_widget.addItem("等于", "=")
                operator_widget.addItem("大于", ">")
                operator_widget.addItem("小于", "<")
                operator_widget.addItem("大于等于", ">=")
                operator_widget.addItem("小于等于", "<=")
                operator_widget.addItem("范围（开始于...结束于）", "between")
                
                # 创建开始日期选择
                start_date_widget = QDateEdit()
                start_date_widget.setCalendarPopup(True)
                start_date_widget.setDate(QDate.currentDate().addMonths(-1))
                start_date_widget.setDisplayFormat("yyyy-MM-dd")
                
                # 创建结束日期选择（用于范围模式）
                end_date_widget = QDateEdit()
                end_date_widget.setCalendarPopup(True)
                end_date_widget.setDate(QDate.currentDate())
                end_date_widget.setDisplayFormat("yyyy-MM-dd")
                end_date_widget.setEnabled(False)
                
                # 操作符改变时，更新日期选择控件
                def on_operator_changed(index, start_w=start_date_widget, end_w=end_date_widget):
                    operator_text = operator_widget.itemText(index)
                    if operator_text == "范围（开始于...结束于）":
                        start_w.setEnabled(True)
                        start_w.setPlaceholderText("开始日期")
                        end_w.setEnabled(True)
                        end_w.setPlaceholderText("结束日期")
                    else:
                        start_w.setEnabled(True)
                        start_w.setPlaceholderText("日期")
                        end_w.setEnabled(False)
                        
                operator_widget.currentIndexChanged.connect(on_operator_changed)
                
                # 布局
                row_layout = QHBoxLayout()
                row_layout.addWidget(operator_widget)
                row_layout.addWidget(start_date_widget)
                row_layout.addWidget(QLabel("~"))
                row_layout.addWidget(end_date_widget)
                
                # 保存
                self.filter_widgets[f['name']] = {
                    'type': 'daterange',
                    'operator_widget': operator_widget,
                    'start_date_widget': start_date_widget,
                    'end_date_widget': end_date_widget,
                    'field': f.get('field', f['name'])
                }
                
                self.filter_layout.addRow(f['label'] + ":", row_layout)
                
            elif f['type'] == 'date':
                widget = QDateEdit()
                widget.setCalendarPopup(True)
                widget.setDate(QDate.currentDate().addMonths(-1) if f['name'] == 'start_date' else QDate.currentDate())
                widget.setDisplayFormat("yyyy-MM-dd")
                
                self.filter_layout.addRow(f['label'] + ":", widget)
                self.filter_widgets[f['name']] = {'type': f['type'], 'widget': widget}
                
            elif f['type'] == 'select':
                widget = QComboBox()
                options = f.get('options', [])
                value_map = {}
                
                for opt in options:
                    if isinstance(opt, dict) and 'label' in opt and 'value' in opt:
                        widget.addItem(opt['label'])
                        value_map[opt['label']] = opt['value']
                    else:
                        widget.addItem(str(opt))
                        value_map[str(opt)] = opt
                
                self.filter_widgets[f['name']] = {'type': f['type'], 'widget': widget, 'value_map': value_map}
                
                self.filter_layout.addRow(f['label'] + ":", widget)
                
            else:
                widget = QLineEdit()
                widget.setPlaceholderText(f.get('placeholder', ''))
                
                self.filter_layout.addRow(f['label'] + ":", widget)
                self.filter_widgets[f['name']] = {'type': f['type'], 'widget': widget}
            
    def get_filter_values(self):
        values = {}
        for name, info in self.filter_widgets.items():
            if info['type'] == 'daterange':
                # 获取操作符
                operator = info['operator_widget'].currentData()
                # 获取日期
                start_date = info['start_date_widget'].date().toString("yyyy-MM-dd")
                end_date = info['end_date_widget'].date().toString("yyyy-MM-dd") if info['end_date_widget'].isEnabled() else None
                
                values[name] = {
                    'type': 'daterange',
                    'field': info['field'],
                    'operator': operator,
                    'start_date': start_date,
                    'end_date': end_date
                }
            elif info['type'] == 'date':
                widget = info['widget']
                values[name] = widget.date().toString("yyyy-MM-dd")
            elif info['type'] == 'select':
                widget = info['widget']
                display_text = widget.currentText()
                value_map = info.get('value_map', {})
                values[name] = value_map.get(display_text, display_text)
            else:
                widget = info['widget']
                values[name] = widget.text()
        return values
        
    def execute_query(self):
        if not self.current_report or not self.db_manager.is_connected():
            return
            
        query = self.current_report['query']
        filter_values = self.get_filter_values()
        
        def format_value(value):
            if isinstance(value, (int, float)):
                return str(value)
            elif value is None:
                return 'NULL'
            else:
                return f"'{value}'"
        
        try:
            # 保存 filter_values 用于调试
            self.last_filter_values = filter_values.copy()
            
            # 应用条件 - 更智能和灵活的方式
            applied_conditions = []
            
            for filter_name, filter_value in filter_values.items():
                # 检查是否是日期范围类型
                if isinstance(filter_value, dict) and filter_value.get('type') == 'daterange':
                    field = filter_value['field']
                    operator = filter_value['operator']
                    start_date = filter_value['start_date']
                    end_date = filter_value['end_date']
                    
                    if operator == 'between':
                        if start_date and end_date:
                            applied_conditions.append(f"{field} BETWEEN '{start_date}' AND '{end_date}'")
                    elif start_date:
                        applied_conditions.append(f"{field} {operator} '{start_date}'")
                
                elif filter_name == 'status':
                    if filter_value != '全部':
                        applied_conditions.append(f"status = {format_value(filter_value)}")
                elif filter_name == 'user':
                    if filter_value and filter_value.strip():
                        applied_conditions.append(f"user LIKE '%{filter_value}%'")
                else:
                    # 对于其他可能添加的筛选条件，也进行处理
                    if filter_value and str(filter_value).strip() and str(filter_value).strip() != '全部':
                        if isinstance(filter_value, (int, float)):
                            applied_conditions.append(f"{filter_name} = {filter_value}")
                        else:
                            applied_conditions.append(f"{filter_name} = '{filter_value}'")
            
            # 把条件添加到查询中
            if applied_conditions:
                query += " AND " + " AND ".join(applied_conditions)
                
            # 保存执行的SQL
            self.last_query = query
            self.last_result = None
            
            result, error = self.db_manager.execute_query(query)
            if error:
                QMessageBox.critical(self, "错误", error)
                return
                
            if result is None:
                QMessageBox.critical(self, "错误", "查询返回了空结果")
                return
                
            (columns, data) = result
            self.last_result = (columns, data)
            
            # 保存全部数据用于导出
            self.all_data = data
            self.current_columns = columns
            
            # 初始化分页
            self.current_page = 1
            self.total_pages = (len(data) + self.page_size - 1) // self.page_size
            
            # 显示第一页
            self.update_pagination_display()
            self.show_current_page()
            
            self.export_excel_btn.setEnabled(True)
            self.export_pdf_btn.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"查询执行失败: {str(e)}")
            
    def populate_table(self, table, columns, data):
        table.setRowCount(len(data))
        table.setColumnCount(len(columns))
        table.setHorizontalHeaderLabels(columns)
        
        for row_idx, row_data in enumerate(data):
            for col_idx, col_data in enumerate(row_data):
                item = QTableWidgetItem(str(col_data) if col_data is not None else "")
                table.setItem(row_idx, col_idx, item)
                
    def update_pagination_display(self):
        """更新分页显示"""
        total_rows = len(self.all_data)
        
        if total_rows == 0:
            self.pagination_label.setText("暂无数据")
            self.page_label.setText("第 1 页 / 共 1 页")
            self.prev_btn.setEnabled(False)
            self.next_btn.setEnabled(False)
            return
        
        # 计算显示的行号
        start_row = (self.current_page - 1) * self.page_size + 1
        end_row = min(self.current_page * self.page_size, total_rows)
        
        self.pagination_label.setText(f"显示 {start_row}-{end_row} 条，共 {total_rows} 条")
        self.page_label.setText(f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        
        # 更新按钮状态
        self.prev_btn.setEnabled(self.current_page > 1)
        self.next_btn.setEnabled(self.current_page < self.total_pages)
        
    def show_current_page(self):
        """显示当前页的数据"""
        if not self.current_columns or not self.all_data:
            return
        
        # 计算当前页的起始和结束位置
        start_idx = (self.current_page - 1) * self.page_size
        end_idx = min(start_idx + self.page_size, len(self.all_data))
        
        # 提取当前页的数据
        page_data = self.all_data[start_idx:end_idx]
        
        # 显示
        self.populate_table(self.result_table, self.current_columns, page_data)
        
    def prev_page(self):
        """上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self.update_pagination_display()
            self.show_current_page()
            
    def next_page(self):
        """下一页"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.update_pagination_display()
            self.show_current_page()
                
    def connect_database(self):
        config = self.db_manager.load_config()
        dialog = ConnectDialog(self, config)
        if dialog.exec_() == QDialog.Accepted:
            config = dialog.get_config()
            success, message = self.db_manager.connect(**config)
            if success:
                self.status_label.setText(f"状态: 已连接 - {config['database']}")
                self.connect_btn.setEnabled(False)
                self.disconnect_btn.setEnabled(True)
                self.db_manager.save_config(config)
                self.search_btn.setEnabled(self.current_report is not None)
            else:
                QMessageBox.critical(self, "错误", message)
                
    def disconnect_database(self):
        self.db_manager.disconnect()
        self.status_label.setText("状态: 未连接")
        self.connect_btn.setEnabled(True)
        self.disconnect_btn.setEnabled(False)
        self.search_btn.setEnabled(False)
        self.export_excel_btn.setEnabled(False)
        self.export_pdf_btn.setEnabled(False)
        
    def manage_reports(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("📋 报表管理")
        dialog.resize(750, 550)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QListWidget {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 4px;
            }
            QListWidget::item {
                padding: 12px 16px;
                border-radius: 6px;
                margin: 2px 4px;
            }
            QListWidget::item:hover {
                background-color: #e9ecef;
            }
            QListWidget::item:selected {
                background-color: #0d6efd;
                color: white;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel("📋 报表管理")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #212529;")
        layout.addWidget(title)
        
        list_widget = QListWidget()
        
        def refresh_list():
            list_widget.clear()
            reports = self.report_config.load_reports()
            for name in reports:
                list_widget.addItem(name)
        
        refresh_list()
        layout.addWidget(list_widget)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        add_btn = QPushButton("➕ 添加报表")
        edit_btn = QPushButton("✏️ 编辑报表")
        delete_btn = QPushButton("🗑️ 删除报表")
        close_btn = QPushButton("✖ 关闭")
        close_btn.setObjectName("secondaryBtn")
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
        
        def add_report():
            try:
                dlg = ReportManageDialog(dialog)
                if dlg.exec_() == QDialog.Accepted:
                    data = dlg.get_report_data()
                    if data['name']:
                        self.report_config.add_report(data['name'], data['query'], data['filters'], data['description'])
                        refresh_list()
                        self.load_reports()
            except Exception as e:
                QMessageBox.critical(dialog, "错误", f"添加报表失败: {str(e)}")
                
        def edit_report():
            try:
                current_item = list_widget.currentItem()
                if not current_item:
                    QMessageBox.warning(dialog, "提示", "请选择要编辑的报表")
                    return
                name = current_item.text()
                reports = self.report_config.load_reports()
                report = reports.get(name)
                if not report:
                    QMessageBox.warning(dialog, "提示", "未找到报表数据")
                    return
                dlg = ReportManageDialog(dialog, report)
                if dlg.exec_() == QDialog.Accepted:
                    data = dlg.get_report_data()
                    if data['name']:
                        self.report_config.update_report(name, data['name'], data['query'], data['filters'], data['description'])
                        refresh_list()
                        self.load_reports()
            except Exception as e:
                QMessageBox.critical(dialog, "错误", f"编辑报表失败: {str(e)}")
                
        def delete_report():
            try:
                current_item = list_widget.currentItem()
                if not current_item:
                    QMessageBox.warning(dialog, "提示", "请选择要删除的报表")
                    return
                name = current_item.text()
                reply = QMessageBox.question(dialog, "确认", f"确定要删除报表 '{name}' 吗?", QMessageBox.Yes | QMessageBox.No)
                if reply == QMessageBox.Yes:
                    self.report_config.delete_report(name)
                    refresh_list()
                    self.load_reports()
            except Exception as e:
                QMessageBox.critical(dialog, "错误", f"删除报表失败: {str(e)}")
                
        add_btn.clicked.connect(add_report)
        edit_btn.clicked.connect(edit_report)
        delete_btn.clicked.connect(delete_report)
        close_btn.clicked.connect(dialog.accept)
        
        dialog.setLayout(layout)
        dialog.exec_()
        
    def show_debug_info(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("🔍 调试信息")
        dialog.resize(800, 600)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QTextEdit {
                border: 1px solid #dee2e6;
                border-radius: 6px;
                background-color: #ffffff;
                font-family: 'Courier New', monospace;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel("🔍 调试信息")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setStyleSheet("color: #212529;")
        layout.addWidget(title)
        
        debug_text = QTextEdit()
        debug_text.setReadOnly(True)
        
        content = ""
        
        # 显示筛选条件值
        if hasattr(self, 'last_filter_values') and self.last_filter_values:
            content += "🎛️ 筛选条件值:\n"
            content += "=" * 60 + "\n"
            for name, val in self.last_filter_values.items():
                if isinstance(val, dict) and val.get('type') == 'daterange':
                    # 日期范围类型，格式化显示
                    operator = val['operator']
                    start_date = val['start_date']
                    end_date = val.get('end_date')
                    
                    if operator == 'between':
                        content += f"  {name}: {start_date} ~ {end_date}\n"
                    else:
                        op_text = {'=': '等于', '>': '大于', '<': '小于', '>=': '大于等于', '<=': '小于等于'}.get(operator, operator)
                        content += f"  {name}: {op_text} {start_date}\n"
                else:
                    content += f"  {name}: {val}\n"
            content += "\n"
        else:
            content += "🎛️ 筛选条件值:\n"
            content += "=" * 60 + "\n"
            content += "(无)\n\n"
        
        # 显示执行的SQL
        if self.last_query:
            content += "📝 执行的 SQL 语句:\n"
            content += "=" * 60 + "\n"
            content += self.last_query
            content += "\n\n"
        else:
            content += "📝 执行的 SQL 语句:\n"
            content += "=" * 60 + "\n"
            content += "(尚未执行查询)\n\n"
        
        # 显示返回结果
        if self.last_result:
            columns, data = self.last_result
            content += "📊 查询结果:\n"
            content += "=" * 60 + "\n"
            content += f"列名: {', '.join(columns)}\n"
            content += f"行数: {len(data)}\n\n"
            content += "前 10 行数据:\n"
            content += "-" * 60 + "\n"
            for i, row in enumerate(data[:10]):
                content += f"行 {i+1}: {row}\n"
            if len(data) > 10:
                content += f"\n... (还有 {len(data)-10} 行)\n"
        else:
            content += "📊 查询结果:\n"
            content += "=" * 60 + "\n"
            content += "(暂无结果)\n"
        
        debug_text.setText(content)
        layout.addWidget(debug_text)
        
        btn_layout = QHBoxLayout()
        copy_btn = QPushButton("📋 复制SQL")
        copy_btn.clicked.connect(lambda: self._copy_to_clipboard(self.last_query or ""))
        close_btn = QPushButton("✖ 关闭")
        close_btn.setObjectName("secondaryBtn")
        close_btn.clicked.connect(dialog.accept)
        
        btn_layout.addWidget(copy_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
        
        dialog.setLayout(layout)
        dialog.exec_()
        
    def _copy_to_clipboard(self, text):
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        QMessageBox.information(self, "成功", "SQL已复制到剪贴板")
        
    def export_excel(self, table=None, title="报表"):
        # 优先使用完整数据，如果没有才用当前页
        if hasattr(self, 'all_data') and self.all_data and hasattr(self, 'current_columns'):
            columns = self.current_columns
            data = self.all_data
        else:
            # 回退到从表格获取
            table = table or self.result_table
            if table.rowCount() == 0:
                QMessageBox.warning(self, "警告", "没有数据可导出")
                return
                
            columns = [table.horizontalHeaderItem(i).text() for i in range(table.columnCount())]
            data = []
            for row in range(table.rowCount()):
                row_data = [table.item(row, col).text() if table.item(row, col) else "" for col in range(table.columnCount())]
                data.append(row_data)
            
        file_path, _ = QFileDialog.getSaveFileName(self, "导出Excel", "", "Excel文件 (*.xlsx)")
        if file_path:
            success, message = ReportExporter.export_to_excel(columns, data, file_path)
            if success:
                QMessageBox.information(self, "成功", message)
            else:
                QMessageBox.critical(self, "错误", message)
                
    def export_pdf(self, table=None, title="报表"):
        report_title = self.current_report['name'] if self.current_report else title
        
        # 优先使用完整数据，如果没有才用当前页
        if hasattr(self, 'all_data') and self.all_data and hasattr(self, 'current_columns'):
            columns = self.current_columns
            data = self.all_data
        else:
            # 回退到从表格获取
            table = table or self.result_table
            if table.rowCount() == 0:
                QMessageBox.warning(self, "警告", "没有数据可导出")
                return
                
            columns = [table.horizontalHeaderItem(i).text() for i in range(table.columnCount())]
            data = []
            for row in range(table.rowCount()):
                row_data = [table.item(row, col).text() if table.item(row, col) else "" for col in range(table.columnCount())]
                data.append(row_data)
            
        file_path, _ = QFileDialog.getSaveFileName(self, "导出PDF", "", "PDF文件 (*.pdf)")
        if file_path:
            report_title = self.current_report['name'] if self.current_report else title
            success, message = ReportExporter.export_to_pdf(columns, data, file_path, report_title)
            if success:
                QMessageBox.information(self, "成功", message)
            else:
                QMessageBox.critical(self, "错误", message)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
