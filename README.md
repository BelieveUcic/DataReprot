# PSQL 数据报表工具

一个基于 Python 和 PyQt5 的 PostgreSQL 数据库报表工具，支持 Windows 平台并可打包为 EXE。

## 功能特性

1. **数据库连接**
   - 连接 PostgreSQL 数据库
   - 保存连接配置

2. **SQL 查询**
   - 执行自定义 SQL 查询
   - 显示查询结果

3. **自定义报表**
   - 自动读取数据库视图
   - 使用视图注释作为报表名
   - 支持筛选条件（日期、状态、类型）

4. **常用查询**
   - 保存常用 SQL 查询
   - 快速执行已保存查询

5. **导出功能**
   - 导出 Excel 格式
   - 导出 PDF 格式

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行程序

```bash
python main.py
```

## 打包 EXE

在 Windows 系统上执行：

```bash
pip install pyinstaller
pyinstaller build.spec
```

打包后的 EXE 文件位于 `dist/` 目录下。

## 项目结构

```
psql_report_tool/
├── main.py              # 主入口文件
├── requirements.txt     # 依赖列表
├── build.spec           # PyInstaller 打包配置
├── config/              # 配置文件目录
├── data/                # 数据目录
├── reports/             # 报表导出目录
└── src/
    ├── ui/              # UI 模块
    ├── models/          # 数据模型
    └── utils/           # 工具模块
```
