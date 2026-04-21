import os
from datetime import datetime
from config import Config

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

class ExcelExporter:
    def __init__(self):
        self.available = HAS_OPENPYXL
    
    def export_sales(self, sales, filename=None):
        if not self.available:
            raise ImportError("请先安装 openpyxl 库：pip install openpyxl")
        
        Config.ensure_export_dir()
        
        if not filename:
            filename = f"销售记录_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = os.path.join(Config.EXPORT_DIR, filename)
        
        wb = Workbook()
        ws = wb.active
        ws.title = "销售记录"
        
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font_white = Font(bold=True, size=12, color="FFFFFF")
        center_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        ws.merge_cells('A1:H1')
        title_cell = ws['A1']
        title_cell.value = f"{Config.APP_NAME} - 销售记录报表"
        title_cell.font = Font(bold=True, size=16)
        title_cell.alignment = center_alignment
        
        ws.merge_cells('A2:H2')
        ws['A2'].value = f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A2'].alignment = center_alignment
        
        headers = ["ID", "商品名称", "数量", "单价", "小计", "支付方式", "收银员", "时间"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = header_font_white
            cell.fill = header_fill
            cell.alignment = center_alignment
            cell.border = thin_border
        
        row = 5
        total_amount = 0.0
        
        for sale in sales:
            ws.cell(row=row, column=1, value=sale.get("id", "")).border = thin_border
            ws.cell(row=row, column=2, value=sale.get("product_name", "")).border = thin_border
            ws.cell(row=row, column=3, value=sale.get("quantity", 0)).border = thin_border
            ws.cell(row=row, column=4, value=sale.get("price", 0.0)).border = thin_border
            ws.cell(row=row, column=5, value=sale.get("subtotal", 0.0)).border = thin_border
            
            payment_method = sale.get("payment_method", "")
            payment_names = {
                "cash": "现金",
                "wechat": "微信支付",
                "alipay": "支付宝",
                "card": "银行卡"
            }
            ws.cell(row=row, column=6, value=payment_names.get(payment_method, payment_method)).border = thin_border
            
            ws.cell(row=row, column=7, value=sale.get("employee_name", "")).border = thin_border
            ws.cell(row=row, column=8, value=sale.get("created_at", "")).border = thin_border
            
            total_amount += sale.get("subtotal", 0.0)
            row += 1
        
        total_row = row
        ws.merge_cells(f'A{total_row}:D{total_row}')
        ws.cell(row=total_row, column=1, value="总计：").font = Font(bold=True)
        ws.cell(row=total_row, column=5, value=total_amount).font = Font(bold=True)
        
        column_widths = [8, 25, 8, 12, 12, 12, 12, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width
        
        wb.save(filepath)
        return filepath
    
    def export_sales_summary(self, sales, filename=None):
        if not self.available:
            raise ImportError("请先安装 openpyxl 库：pip install openpyxl")
        
        Config.ensure_export_dir()
        
        if not filename:
            filename = f"销售汇总_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = os.path.join(Config.EXPORT_DIR, filename)
        
        wb = Workbook()
        ws = wb.active
        ws.title = "销售汇总"
        
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font_white = Font(bold=True, size=12, color="FFFFFF")
        center_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        ws.merge_cells('A1:F1')
        title_cell = ws['A1']
        title_cell.value = f"{Config.APP_NAME} - 销售汇总报表"
        title_cell.font = Font(bold=True, size=16)
        title_cell.alignment = center_alignment
        
        ws.merge_cells('A2:F2')
        ws['A2'].value = f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A2'].alignment = center_alignment
        
        headers = ["销售ID", "总金额", "支付方式", "收银员", "商品数量", "销售时间"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = header_font_white
            cell.fill = header_fill
            cell.alignment = center_alignment
            cell.border = thin_border
        
        row = 5
        total_amount = 0.0
        
        for sale in sales:
            ws.cell(row=row, column=1, value=sale.get("id", "")).border = thin_border
            ws.cell(row=row, column=2, value=sale.get("total_amount", 0.0)).border = thin_border
            
            payment_method = sale.get("payment_method", "")
            payment_names = {
                "cash": "现金",
                "wechat": "微信支付",
                "alipay": "支付宝",
                "card": "银行卡"
            }
            ws.cell(row=row, column=3, value=payment_names.get(payment_method, payment_method)).border = thin_border
            
            ws.cell(row=row, column=4, value=sale.get("employee_name", "")).border = thin_border
            ws.cell(row=row, column=6, value=sale.get("created_at", "")).border = thin_border
            
            total_amount += sale.get("total_amount", 0.0)
            row += 1
        
        total_row = row
        ws.merge_cells(f'A{total_row}:D{total_row}')
        ws.cell(row=total_row, column=1, value="总计：").font = Font(bold=True)
        ws.cell(row=total_row, column=2, value=total_amount).font = Font(bold=True)
        
        column_widths = [12, 15, 12, 12, 12, 20]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width
        
        wb.save(filepath)
        return filepath
    
    def export_shifts(self, shifts, filename=None):
        if not self.available:
            raise ImportError("请先安装 openpyxl 库：pip install openpyxl")
        
        Config.ensure_export_dir()
        
        if not filename:
            filename = f"交班记录_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = os.path.join(Config.EXPORT_DIR, filename)
        
        wb = Workbook()
        ws = wb.active
        ws.title = "交班记录"
        
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font_white = Font(bold=True, size=12, color="FFFFFF")
        center_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        ws.merge_cells('A1:I1')
        title_cell = ws['A1']
        title_cell.value = f"{Config.APP_NAME} - 交班记录报表"
        title_cell.font = Font(bold=True, size=16)
        title_cell.alignment = center_alignment
        
        ws.merge_cells('A2:I2')
        ws['A2'].value = f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A2'].alignment = center_alignment
        
        headers = ["交班ID", "收银员", "状态", "起始备用金", "结束备用金", "销售额", "开始时间", "结束时间", "差额"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = header_font_white
            cell.fill = header_fill
            cell.alignment = center_alignment
            cell.border = thin_border
        
        row = 5
        
        for shift in shifts:
            status = shift.get("status", "")
            status_text = "进行中" if status == "active" else "已结算"
            
            end_cash = shift.get("end_cash")
            start_cash = shift.get("start_cash", 0)
            total_sales = shift.get("total_sales", 0)
            
            if end_cash is not None:
                expected = start_cash + total_sales
                difference = end_cash - expected
            else:
                difference = 0
            
            ws.cell(row=row, column=1, value=shift.get("id", "")).border = thin_border
            ws.cell(row=row, column=2, value=shift.get("employee_name", "")).border = thin_border
            ws.cell(row=row, column=3, value=status_text).border = thin_border
            ws.cell(row=row, column=4, value=start_cash).border = thin_border
            ws.cell(row=row, column=5, value=end_cash if end_cash is not None else "-").border = thin_border
            ws.cell(row=row, column=6, value=total_sales).border = thin_border
            ws.cell(row=row, column=7, value=shift.get("start_time", "")).border = thin_border
            ws.cell(row=row, column=8, value=shift.get("end_time", "-")).border = thin_border
            ws.cell(row=row, column=9, value=difference if end_cash is not None else "-").border = thin_border
            
            row += 1
        
        column_widths = [10, 12, 10, 12, 12, 12, 20, 20, 10]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width
        
        wb.save(filepath)
        return filepath
