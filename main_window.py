import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from config import Config
from pos_window import POSWindow
from products_window import ProductsWindow
from categories_window import CategoriesWindow
from sales_window import SalesWindow
from employees_window import EmployeesWindow
from shift_window import ShiftWindow

class MainWindow:
    def __init__(self, root, current_user, current_shift, theme_manager, db):
        self.root = root
        self.current_user = current_user
        self.current_shift = current_shift
        self.theme_manager = theme_manager
        self.theme = theme_manager.get_theme()
        self.db = db
        
        self.main_window = tk.Toplevel(root)
        self.main_window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.pos_frame = None
        self.products_frame = None
        self.categories_frame = None
        self.sales_frame = None
        self.employees_frame = None
        self.shift_frame = None
        
        self.current_frame = None
        
        self.setup_window()
        self.create_widgets()
    
    def setup_window(self):
        self.main_window.title(f"{Config.APP_NAME} - 欢迎 {self.current_user['name']}")
        self.main_window.geometry("1200x800")
        self.main_window.minsize(1000, 700)
        self.main_window.configure(bg=self.theme["bg"])
        
        screen_width = self.main_window.winfo_screenwidth()
        screen_height = self.main_window.winfo_screenheight()
        x = (screen_width - 1200) // 2
        y = (screen_height - 800) // 2
        self.main_window.geometry(f"1200x800+{x}+{y}")
    
    def create_widgets(self):
        self.header_frame = tk.Frame(
            self.main_window,
            bg=self.theme["header_bg"],
            height=60
        )
        self.header_frame.pack(fill=tk.X)
        self.header_frame.pack_propagate(False)
        
        self.create_header()
        
        self.main_content = tk.Frame(self.main_window, bg=self.theme["bg"])
        self.main_content.pack(fill=tk.BOTH, expand=True)
        
        self.sidebar = tk.Frame(
            self.main_content,
            bg=self.theme["sidebar_bg"],
            width=180
        )
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        
        self.create_sidebar()
        
        self.content_area = tk.Frame(self.main_content, bg=self.theme["bg"])
        self.content_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.show_pos()
    
    def create_header(self):
        left_frame = tk.Frame(self.header_frame, bg=self.theme["header_bg"])
        left_frame.pack(side=tk.LEFT, padx=20)
        
        title_label = tk.Label(
            left_frame,
            text=f"🏪 {Config.APP_NAME}",
            font=("Microsoft YaHei UI", 16, "bold"),
            bg=self.theme["header_bg"],
            fg=self.theme["header_fg"]
        )
        title_label.pack(anchor=tk.W)
        
        role_text = "管理员" if self.current_user['role'] == 'admin' else "收银员"
        role_label = tk.Label(
            left_frame,
            text=f"当前用户：{self.current_user['name']} ({role_text})",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["header_bg"],
            fg=self.theme["header_fg"]
        )
        role_label.pack(anchor=tk.W)
        
        right_frame = tk.Frame(self.header_frame, bg=self.theme["header_bg"])
        right_frame.pack(side=tk.RIGHT, padx=20)
        
        if self.current_shift:
            shift_info = f"交班ID: {self.current_shift['id']} | 起始备用金: ¥{self.current_shift['start_cash']:.2f}"
            shift_label = tk.Label(
                right_frame,
                text=shift_info,
                font=("Microsoft YaHei UI", 10),
                bg=self.theme["header_bg"],
                fg=self.theme["header_fg"]
            )
            shift_label.pack(anchor=tk.E)
        
        time_label = tk.Label(
            right_frame,
            text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["header_bg"],
            fg=self.theme["header_fg"]
        )
        time_label.pack(anchor=tk.E)
        
        def update_time():
            time_label.config(text=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            self.main_window.after(1000, update_time)
        update_time()
    
    def create_sidebar(self):
        nav_buttons = [
            ("收银台", self.show_pos, True),
            ("商品管理", self.show_products, True),
            ("分类管理", self.show_categories, self.current_user['role'] == 'admin'),
            ("销售记录", self.show_sales, True),
            ("员工管理", self.show_employees, self.current_user['role'] == 'admin'),
            ("交班结算", self.show_shift, True),
            ("退出登录", self.logout, True)
        ]
        
        for text, command, enabled in nav_buttons:
            btn = tk.Button(
                self.sidebar,
                text=text,
                font=("Microsoft YaHei UI", 12),
                width=14,
                height=2,
                relief="flat",
                cursor="hand2" if enabled else "arrow",
                state=tk.NORMAL if enabled else tk.DISABLED,
                command=command
            )
            btn.pack(pady=5)
            
            if enabled:
                btn.configure(
                    bg=self.theme["sidebar_bg"],
                    fg=self.theme["sidebar_fg"],
                    activebackground=self.theme["accent"],
                    activeforeground=self.theme["accent_fg"]
                )
                
                btn.bind("<Enter>", lambda e, b=btn: self.on_button_enter(b))
                btn.bind("<Leave>", lambda e, b=btn: self.on_button_leave(b))
            else:
                btn.configure(
                    bg=self.theme["sidebar_bg"],
                    fg=self.theme["border"]
                )
    
    def on_button_enter(self, button):
        button.configure(bg=self.theme["accent"], fg=self.theme["accent_fg"])
    
    def on_button_leave(self, button):
        button.configure(bg=self.theme["sidebar_bg"], fg=self.theme["sidebar_fg"])
    
    def clear_content_area(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()
        self.current_frame = None
    
    def show_pos(self):
        self.clear_content_area()
        self.pos_frame = POSWindow(
            self.content_area,
            self.current_user,
            self.current_shift,
            self.theme_manager,
            self.db
        )
        self.current_frame = self.pos_frame
    
    def show_products(self):
        self.clear_content_area()
        self.products_frame = ProductsWindow(
            self.content_area,
            self.current_user,
            self.theme_manager,
            self.db
        )
        self.current_frame = self.products_frame
    
    def show_categories(self):
        self.clear_content_area()
        self.categories_frame = CategoriesWindow(
            self.content_area,
            self.theme_manager,
            self.db
        )
        self.current_frame = self.categories_frame
    
    def show_sales(self):
        self.clear_content_area()
        self.sales_frame = SalesWindow(
            self.content_area,
            self.current_user,
            self.theme_manager,
            self.db
        )
        self.current_frame = self.sales_frame
    
    def show_employees(self):
        self.clear_content_area()
        self.employees_frame = EmployeesWindow(
            self.content_area,
            self.theme_manager,
            self.db
        )
        self.current_frame = self.employees_frame
    
    def show_shift(self):
        self.clear_content_area()
        self.shift_frame = ShiftWindow(
            self.content_area,
            self.current_user,
            self.current_shift,
            self.theme_manager,
            self.db
        )
        self.current_frame = self.shift_frame
    
    def logout(self):
        if self.current_shift and self.current_shift['status'] == 'active':
            result = messagebox.askyesno(
                "确认退出",
                "您当前有正在进行的交班。\n\n确定要退出登录吗？未结算的交班将继续保留。",
                parent=self.main_window
            )
            if not result:
                return
        
        self.main_window.destroy()
        self.root.deiconify()
    
    def on_close(self):
        if self.current_shift and self.current_shift['status'] == 'active':
            result = messagebox.askyesno(
                "确认退出",
                f"您当前有正在进行的交班 (ID: {self.current_shift['id']})。\n\n确定要关闭程序吗？未结算的交班将继续保留。",
                parent=self.main_window
            )
            if not result:
                return
        
        self.main_window.destroy()
        self.root.destroy()
    
    def run(self):
        self.main_window.mainloop()
