import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from excel_export import ExcelExporter

class ShiftWindow:
    def __init__(self, parent, current_user, current_shift, theme_manager, db):
        self.parent = parent
        self.current_user = current_user
        self.current_shift = current_shift
        self.theme_manager = theme_manager
        self.theme = theme_manager.get_theme()
        self.db = db
        self.exporter = ExcelExporter()
        
        self.is_admin = current_user['role'] == 'admin'
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.parent, bg=self.theme["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        header_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        header_frame.pack(fill=tk.X, pady=10)
        
        title_label = tk.Label(
            header_frame,
            text="💰 交班结算",
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        
        if self.is_admin and self.exporter.available:
            export_button = tk.Button(
                header_frame,
                text="📥 导出交班记录",
                font=("Microsoft YaHei UI", 11),
                command=self.export_shifts
            )
            export_button.pack(side=tk.RIGHT, padx=5)
            self.theme_manager.apply_to_widget(export_button)
        
        if self.current_shift and self.current_shift['status'] == 'active':
            current_shift_frame = tk.LabelFrame(
                main_frame,
                text="当前进行中的交班",
                font=("Microsoft YaHei UI", 12, "bold"),
                bg=self.theme["bg"],
                fg=self.theme["fg"]
            )
            current_shift_frame.pack(fill=tk.X, pady=10, padx=10)
            
            self.show_current_shift(current_shift_frame)
        
        history_frame = tk.LabelFrame(
            main_frame,
            text="交班历史记录",
            font=("Microsoft YaHei UI", 12, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        history_frame.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)
        
        columns = ("id", "employee_name", "status", "start_cash", "end_cash", 
                   "total_sales", "start_time", "end_time", "difference")
        self.shifts_tree = ttk.Treeview(
            history_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        self.shifts_tree.heading("id", text="ID")
        self.shifts_tree.heading("employee_name", text="收银员")
        self.shifts_tree.heading("status", text="状态")
        self.shifts_tree.heading("start_cash", text="起始备用金")
        self.shifts_tree.heading("end_cash", text="结束备用金")
        self.shifts_tree.heading("total_sales", text="销售额")
        self.shifts_tree.heading("start_time", text="开始时间")
        self.shifts_tree.heading("end_time", text="结束时间")
        self.shifts_tree.heading("difference", text="差额")
        
        self.shifts_tree.column("id", width=60, anchor=tk.CENTER)
        self.shifts_tree.column("employee_name", width=100, anchor=tk.CENTER)
        self.shifts_tree.column("status", width=80, anchor=tk.CENTER)
        self.shifts_tree.column("start_cash", width=100, anchor=tk.E)
        self.shifts_tree.column("end_cash", width=100, anchor=tk.E)
        self.shifts_tree.column("total_sales", width=100, anchor=tk.E)
        self.shifts_tree.column("start_time", width=160, anchor=tk.CENTER)
        self.shifts_tree.column("end_time", width=160, anchor=tk.CENTER)
        self.shifts_tree.column("difference", width=80, anchor=tk.E)
        
        scrollbar_y = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.shifts_tree.yview)
        self.shifts_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.shifts_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.theme_manager.apply_to_widget(self.shifts_tree)
        
        stats_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="共 0 条交班记录",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        self.stats_label.pack(side=tk.LEFT, padx=10)
        
        refresh_button = tk.Button(
            stats_frame,
            text="刷新",
            font=("Microsoft YaHei UI", 10),
            command=self.load_shifts
        )
        refresh_button.pack(side=tk.RIGHT, padx=10)
        self.theme_manager.apply_to_widget(refresh_button)
        
        self.load_shifts()
    
    def show_current_shift(self, parent_frame):
        info_frame = tk.Frame(parent_frame, bg=self.theme["bg"])
        info_frame.pack(fill=tk.X, padx=15, pady=10)
        
        shift = self.current_shift
        
        left_info = tk.Frame(info_frame, bg=self.theme["bg"])
        left_info.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def format_date(datetime_str):
            if datetime_str and ' ' in datetime_str:
                return datetime_str.split(' ')[0]
            return datetime_str
        
        start_date = format_date(shift['start_time'])
        
        labels = [
            f"交班ID：{shift['id']}",
            f"开始时间：{start_date}",
            f"起始备用金：¥{shift['start_cash']:.2f}"
        ]
        
        for label_text in labels:
            lbl = tk.Label(
                left_info,
                text=label_text,
                font=("Microsoft YaHei UI", 11),
                bg=self.theme["bg"],
                fg=self.theme["fg"],
                anchor=tk.W
            )
            lbl.pack(fill=tk.X, pady=2)
        
        right_info = tk.Frame(info_frame, bg=self.theme["bg"])
        right_info.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        sales = self.db.get_sales(shift_id=shift['id'])
        total_sales = sum(s['total_amount'] for s in sales)
        
        current_time = datetime.now()
        start_time = datetime.strptime(shift['start_time'], "%Y-%m-%d %H:%M:%S")
        duration = current_time - start_time
        hours = duration.total_seconds() / 3600
        
        info_labels = [
            f"当前销售额：¥{total_sales:.2f}",
            f"预计应有现金：¥{shift['start_cash'] + total_sales:.2f}",
            f"已工作时长：{hours:.1f} 小时"
        ]
        
        for label_text in info_labels:
            lbl = tk.Label(
                right_info,
                text=label_text,
                font=("Microsoft YaHei UI", 11),
                bg=self.theme["bg"],
                fg=self.theme["fg"],
                anchor=tk.E
            )
            lbl.pack(fill=tk.X, pady=2)
        
        button_frame = tk.Frame(parent_frame, bg=self.theme["bg"])
        button_frame.pack(fill=tk.X, padx=15, pady=10)
        
        end_shift_button = tk.Button(
            button_frame,
            text="🔒 结束交班并结算",
            font=("Microsoft YaHei UI", 12, "bold"),
            height=2,
            command=self.show_end_shift_dialog
        )
        end_shift_button.pack(fill=tk.X)
        self.theme_manager.apply_to_widget(end_shift_button)
    
    def format_date(self, datetime_str):
        if datetime_str and datetime_str != "-" and ' ' in str(datetime_str):
            return str(datetime_str).split(' ')[0]
        return datetime_str if datetime_str else "-"
    
    def load_shifts(self):
        for item in self.shifts_tree.get_children():
            self.shifts_tree.delete(item)
        
        employee_id = None if self.is_admin else self.current_user['id']
        shifts = self.db.get_shifts(employee_id=employee_id)
        
        for shift in shifts:
            status_text = "进行中" if shift['status'] == 'active' else "已结算"
            
            end_cash = shift.get('end_cash')
            start_cash = shift.get('start_cash', 0)
            total_sales = shift.get('total_sales', 0)
            
            if end_cash is not None:
                expected = start_cash + total_sales
                difference = end_cash - expected
                difference_text = f"¥{difference:.2f}"
            else:
                difference_text = "-"
            
            start_date = self.format_date(shift["start_time"])
            end_date = self.format_date(shift.get("end_time"))
            
            self.shifts_tree.insert("", tk.END, values=(
                shift["id"],
                shift.get("employee_name", ""),
                status_text,
                f"¥{start_cash:.2f}",
                f"¥{end_cash:.2f}" if end_cash is not None else "-",
                f"¥{total_sales:.2f}",
                start_date,
                end_date,
                difference_text
            ))
        
        self.stats_label.config(text=f"共 {len(shifts)} 条交班记录")
    
    def show_end_shift_dialog(self):
        if not self.current_shift or self.current_shift['status'] != 'active':
            messagebox.showwarning("提示", "没有进行中的交班！", parent=self.parent)
            return
        
        shift = self.current_shift
        sales = self.db.get_sales(shift_id=shift['id'])
        total_sales = sum(s['total_amount'] for s in sales)
        expected_cash = shift['start_cash'] + total_sales
        
        dialog = tk.Toplevel(self.parent)
        dialog.title("结束交班 - 结算")
        dialog.geometry("450x400")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.parent)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, bg=self.theme["bg"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        title_label = tk.Label(
            form_frame,
            text="交班结算",
            font=("Microsoft YaHei UI", 16, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(pady=(0, 10))
        
        info_frame = tk.Frame(form_frame, bg=self.theme["frame_bg"], relief="solid", bd=1)
        info_frame.pack(fill=tk.X, pady=10)
        
        info_labels = [
            f"交班ID：{shift['id']}",
            f"起始备用金：¥{shift['start_cash']:.2f}",
            f"销售额：¥{total_sales:.2f}",
            f"理论应有现金：¥{expected_cash:.2f}"
        ]
        
        for text in info_labels:
            lbl = tk.Label(
                info_frame,
                text=text,
                font=("Microsoft YaHei UI", 11),
                bg=self.theme["frame_bg"],
                fg=self.theme["fg"]
            )
            lbl.pack(anchor=tk.W, padx=15, pady=3)
        
        cash_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        cash_frame.pack(fill=tk.X, pady=15)
        
        cash_label = tk.Label(
            cash_frame,
            text="实际清点现金（元）：",
            font=("Microsoft YaHei UI", 12, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        cash_label.pack(anchor=tk.W)
        
        self.end_cash_entry = tk.Entry(
            cash_frame,
            font=("Microsoft YaHei UI", 14),
            width=20
        )
        self.end_cash_entry.pack(fill=tk.X, pady=5)
        self.end_cash_entry.insert(0, f"{expected_cash:.2f}")
        self.theme_manager.apply_to_widget(self.end_cash_entry)
        
        button_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        button_frame.pack(pady=20)
        
        def do_end_shift():
            try:
                end_cash = float(self.end_cash_entry.get().strip())
            except ValueError:
                messagebox.showerror("错误", "请输入有效的现金金额！", parent=dialog)
                return
            
            difference = end_cash - expected_cash
            
            confirm_msg = f"""
确认结束交班？

交班ID：{shift['id']}
起始备用金：¥{shift['start_cash']:.2f}
销售额：¥{total_sales:.2f}
理论应有：¥{expected_cash:.2f}
实际现金：¥{end_cash:.2f}
差额：¥{difference:.2f}

差额说明：
- 正数：长款（现金比账面多）
- 负数：短款（现金比账面少）
"""
            
            result = messagebox.askyesno(
                "确认结算",
                confirm_msg,
                parent=dialog
            )
            
            if result:
                self.db.end_shift(shift['id'], end_cash)
                
                messagebox.showinfo(
                    "结算完成",
                    f"交班已结算！\n\n差额：¥{difference:.2f}",
                    parent=dialog
                )
                
                dialog.destroy()
                
                self.current_shift = None
                self.parent.winfo_toplevel().withdraw()
                
                from login_window import LoginWindow
                root = tk.Tk()
                app = LoginWindow(root)
                app.run()
        
        end_button = tk.Button(
            button_frame,
            text="确认结算",
            font=("Microsoft YaHei UI", 12, "bold"),
            width=12,
            command=do_end_shift
        )
        end_button.pack(side=tk.LEFT, padx=10)
        self.theme_manager.apply_to_widget(end_button)
        
        cancel_button = tk.Button(
            button_frame,
            text="取消",
            font=("Microsoft YaHei UI", 12),
            width=12,
            command=dialog.destroy
        )
        cancel_button.pack(side=tk.LEFT, padx=10)
        self.theme_manager.apply_to_widget(cancel_button)
    
    def export_shifts(self):
        if not self.exporter.available:
            messagebox.showwarning(
                "提示",
                "Excel导出功能需要安装 openpyxl 库。\n\n请在命令行中执行：\npip install openpyxl",
                parent=self.parent
            )
            return
        
        employee_id = None if self.is_admin else self.current_user['id']
        shifts = self.db.get_shifts(employee_id=employee_id)
        
        if not shifts:
            messagebox.showinfo("提示", "没有可导出的交班记录！", parent=self.parent)
            return
        
        from datetime import datetime
        default_filename = f"交班记录_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = filedialog.asksaveasfilename(
            parent=self.parent,
            title="保存文件",
            defaultextension=".xlsx",
            filetypes=[
                ("Excel文件", "*.xlsx"),
                ("所有文件", "*.*")
            ],
            initialfile=default_filename
        )
        
        if not filepath:
            return
        
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
            from openpyxl.utils import get_column_letter
            from config import Config
            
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
            
            def format_date(datetime_str):
                if datetime_str and datetime_str != "-" and ' ' in str(datetime_str):
                    return str(datetime_str).split(' ')[0]
                return datetime_str if datetime_str else "-"
            
            for shift in shifts:
                status_text = "进行中" if shift['status'] == 'active' else "已结算"
                
                end_cash = shift.get('end_cash')
                start_cash = shift.get('start_cash', 0)
                total_sales = shift.get('total_sales', 0)
                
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
                ws.cell(row=row, column=7, value=format_date(shift.get("start_time", ""))).border = thin_border
                ws.cell(row=row, column=8, value=format_date(shift.get("end_time", ""))).border = thin_border
                ws.cell(row=row, column=9, value=difference if end_cash is not None else "-").border = thin_border
                
                row += 1
            
            column_widths = [10, 12, 10, 12, 12, 12, 12, 12, 10]
            for i, width in enumerate(column_widths, 1):
                ws.column_dimensions[get_column_letter(i)].width = width
            
            wb.save(filepath)
            
            messagebox.showinfo(
                "导出成功",
                f"Excel文件已导出到：\n\n{filepath}",
                parent=self.parent
            )
        except Exception as e:
            messagebox.showerror(
                "导出失败",
                f"导出过程中发生错误：\n{str(e)}",
                parent=self.parent
            )
