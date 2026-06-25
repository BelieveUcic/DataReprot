import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime
import os

class ReportExporter:
    @staticmethod
    def export_to_excel(columns, data, file_path):
        try:
            df = pd.DataFrame(data, columns=columns)
            df.to_excel(file_path, index=False, engine='openpyxl')
            return True, "导出成功"
        except Exception as e:
            return False, f"Excel导出失败: {str(e)}"
    
    @staticmethod
    def export_to_pdf(columns, data, file_path, title="报表"):
        try:
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            
            title_para = Paragraph(title, styles['Title'])
            elements.append(title_para)
            elements.append(Spacer(1, 12))
            
            date_para = Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal'])
            elements.append(date_para)
            elements.append(Spacer(1, 12))
            
            table_data = [columns] + data
            table = Table(table_data)
            
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
            ])
            table.setStyle(style)
            
            elements.append(table)
            doc.build(elements)
            return True, "导出成功"
        except Exception as e:
            return False, f"PDF导出失败: {str(e)}"
