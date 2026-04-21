import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from excel_export import ExcelExporter

class SalesWindow:
    def __init__(self, parent, current_user, theme_manager, db):
        self.parent = parent
        self.current_user = current_user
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
            text="📊 销售记录",
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        
        if self.is_admin or self.exporter.available:
            export_button = tk.Button(
                header_frame,
                text="📥 导出Excel",
                font=("Microsoft YaHei UI", 11, "bold"),
                command=self.export_to_excel
            )
            export_button.pack(side=tk.RIGHT, padx=5)
            self.theme_manager.apply_to_widget(export_button)
        
        filter_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        filter_frame.pack(fill=tk.X, pady=5)
        
        date_label = tk.Label(
            filter_frame,
            text="日期范围：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        date_label.pack(side=tk.LEFT, padx=10)
        
        start_date_label = tk.Label(
            filter_frame,
            text="开始：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        start_date_label.pack(side=tk.LEFT)
        
        self.start_date_entry = tk.Entry(
            filter_frame,
            font=("Microsoft YaHei UI", 10),
            width=12
        )
        self.start_date_entry.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(self.start_date_entry)
        self.start_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        end_date_label = tk.Label(
            filter_frame,
            text="结束：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        end_date_label.pack(side=tk.LEFT)
        
        self.end_date_entry = tk.Entry(
            filter_frame,
            font=("Microsoft YaHei UI", 10),
            width=12
        )
        self.end_date_entry.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(self.end_date_entry)
        self.end_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        quick_filter_frame = tk.Frame(filter_frame, bg=self.theme["bg"])
        quick_filter_frame.pack(side=tk.LEFT, padx=20)
        
        today_button = tk.Button(
            quick_filter_frame,
            text="今天",
            font=("Microsoft YaHei UI", 9),
            command=lambda: self.set_date_filter("today")
        )
        today_button.pack(side=tk.LEFT, padx=2)
        self.theme_manager.apply_to_widget(today_button)
        
        week_button = tk.Button(
            quick_filter_frame,
            text="本周",
            font=("Microsoft YaHei UI", 9),
            command=lambda: self.set_date_filter("week")
        )
        week_button.pack(side=tk.LEFT, padx=2)
        self.theme_manager.apply_to_widget(week_button)
        
        month_button = tk.Button(
            quick_filter_frame,
            text="本月",
            font=("Microsoft YaHei UI", 9),
            command=lambda: self.set_date_filter("month")
        )
        month_button.pack(side=tk.LEFT, padx=2)
        self.theme_manager.apply_to_widget(month_button)
        
        search_button = tk.Button(
            filter_frame,
            text="查询",
            font=("Microsoft YaHei UI", 10),
            command=self.load_sales
        )
        search_button.pack(side=tk.LEFT, padx=10)
        self.theme_manager.apply_to_widget(search_button)
        
        table_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("id", "employee_name", "total_amount", "payment_method", "item_count", "created_at")
        self.sales_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        self.sales_tree.heading("id", text="销售ID")
        self.sales_tree.heading("employee_name", text="收银员")
        self.sales_tree.heading("total_amount", text="总金额")
        self.sales_tree.heading("payment_method", text="支付方式")
        self.sales_tree.heading("item_count", text="商品数量")
        self.sales_tree.heading("created_at", text="销售时间")
        
        self.sales_tree.column("id", width=80, anchor=tk.CENTER)
        self.sales_tree.column("employee_name", width=100, anchor=tk.CENTER)
        self.sales_tree.column("total_amount", width=100, anchor=tk.E)
        self.sales_tree.column("payment_method", width=100, anchor=tk.CENTER)
        self.sales_tree.column("item_count", width=100, anchor=tk.CENTER)
        self.sales_tree.column("created_at", width=200, anchor=tk.CENTER)
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.sales_tree.yview)
        self.sales_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.sales_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.theme_manager.apply_to_widget(self.sales_tree)
        self.sales_tree.bind("<<TreeviewSelect>>", self.show_sale_details)
        
        details_frame = tk.LabelFrame(
            main_frame,
            text="销售详情",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        details_frame.pack(fill=tk.BOTH, pady=10, padx=10)
        
        details_columns = ("product_name", "quantity", "price", "subtotal")
        self.details_tree = ttk.Treeview(
            details_frame,
            columns=details_columns,
            show="headings",
            height=5
        )
        
        self.details_tree.heading("product_name", text="商品名称")
        self.details_tree.heading("quantity", text="数量")
        self.details_tree.heading("price", text="单价")
        self.details_tree.heading("subtotal", text="小计")
        
        self.details_tree.column("product_name", width=250, anchor=tk.W)
        self.details_tree.column("quantity", width=80, anchor=tk.CENTER)
        self.details_tree.column("price", width=100, anchor=tk.E)
        self.details_tree.column("subtotal", width=100, anchor=tk.E)
        
        self.details_tree.pack(fill=tk.BOTH, padx=10, pady=10)
        self.theme_manager.apply_to_widget(self.details_tree)
        
        stats_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="共 0 笔销售，总金额：¥0.00",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        self.stats_label.pack(side=tk.LEFT, padx=10)
        
        self.load_sales()
    
    def set_date_filter(self, period):
        today = datetime.now().date()
        
        if period == "today":
            start_date = end_date = today
        elif period == "week":
            start_date = today - timedelta(days=today.weekday())
            end_date = today
        elif period == "month":
            start_date = today.replace(day=1)
            end_date = today
        
        self.start_date_entry.delete(0, tk.END)
        self.start_date_entry.insert(0, start_date.strftime("%Y-%m-%d"))
        
        self.end_date_entry.delete(0, tk.END)
        self.end_date_entry.insert(0, end_date.strftime("%Y-%m-%d"))
        
        self.load_sales()
    
    def load_sales(self):
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)
        
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()
        
        if not start_date:
            start_date = None
        if not end_date:
            end_date = None
        
        employee_id = None if self.is_admin else self.current_user['id']
        
        sales = self.db.get_sales(
            employee_id=employee_id,
            start_date=start_date,
            end_date=end_date
        )
        
        payment_names = {
            "cash": "现金",
            "wechat": "微信支付",
            "alipay": "支付宝",
            "card": "银行卡"
        }
        
        total_count = len(sales)
        total_amount = 0.0
        
        for sale in sales:
            items = self.db.get_sale_items(sale['id'])
            item_count = len(items)
            
            self.sales_tree.insert("", tk.END, values=(
                sale["id"],
                sale.get("employee_name", ""),
                f"¥{sale['total_amount']:.2f}",
                payment_names.get(sale["payment_method"], sale["payment_method"]),
                item_count,
                sale["created_at"]
            ))
            
            total_amount += sale['total_amount']
        
        self.stats_label.config(
            text=f"共 {total_count} 笔销售，总金额：¥{total_amount:.2f}"
        )
    
    def show_sale_details(self, event):
        for item in self.details_tree.get_children():
            self.details_tree.delete(item)
        
        selected = self.sales_tree.selection()
        if not selected:
            return
        
        item = self.sales_tree.item(selected[0])
        sale_id = item["values"][0]
        
        items = self.db.get_sale_items(sale_id)
        
        for item in items:
            self.details_tree.insert("", tk.END, values=(
                item.get("product_name", ""),
                item["quantity"],
                f"¥{item['price']:.2f}",
                f"¥{item['subtotal']:.2f}"
            ))
    
    def export_to_excel(self):
        if not self.exporter.available:
            messagebox.showwarning(
                "提示",
                "Excel导出功能需要安装 openpyxl 库。\n\n请在命令行中执行：\npip install openpyxl",
                parent=self.parent
            )
            return
        
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()
        
        if not start_date:
            start_date = None
        if not end_date:
            end_date = None
        
        employee_id = None if self.is_admin else self.current_user['id']
        
        sales = self.db.get_sales(
            employee_id=employee_id,
            start_date=start_date,
            end_date=end_date
        )
        
        if not sales:
            messagebox.showinfo("提示", "没有可导出的销售记录！", parent=self.parent)
            return
        
        detailed_sales = []
        for sale in sales:
            items = self.db.get_sale_items(sale['id'])
            for item in items:
                detailed_sales.append({
                    "id": sale['id'],
                    "product_name": item.get("product_name", ""),
                    "quantity": item['quantity'],
                    "price": item['price'],
                    "subtotal": item['subtotal'],
                    "payment_method": sale['payment_method'],
                    "employee_name": sale.get("employee_name", ""),
                    "created_at": sale['created_at']
                })
        
        try:
            filepath = self.exporter.export_sales(detailed_sales)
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
