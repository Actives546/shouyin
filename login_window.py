import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from themes import ThemeManager
from main_window import MainWindow
from config import Config

class LoginWindow:
    def __init__(self, root=None):
        if root is None:
            self.root = tk.Tk()
        else:
            self.root = root
        
        self.theme_manager = ThemeManager()
        self.theme = self.theme_manager.get_theme()
        self.db = Database()
        
        self.current_user = None
        self.current_shift = None
        
        self.setup_window()
        self.create_widgets()
    
    def setup_window(self):
        self.root.title(f"{Config.APP_NAME} - 登录")
        self.root.geometry("400x380")
        self.root.resizable(False, False)
        self.root.configure(bg=self.theme["bg"])
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 380) // 2
        self.root.geometry(f"400x380+{x}+{y}")
    
    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg=self.theme["bg"])
        main_frame.pack(expand=True, fill=tk.BOTH, padx=40, pady=30)
        
        title_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        title_frame.pack(pady=(0, 30))
        
        title_label = tk.Label(
            title_frame,
            text=Config.APP_NAME,
            font=("Microsoft YaHei UI", 24, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack()
        
        version_label = tk.Label(
            title_frame,
            text=f"版本 {Config.APP_VERSION}",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        version_label.pack()
        
        form_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        form_frame.pack(pady=10)
        
        username_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        username_frame.pack(fill=tk.X, pady=5)
        
        username_label = tk.Label(
            username_frame,
            text="用户名：",
            font=("Microsoft YaHei UI", 11),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        username_label.pack(anchor=tk.W)
        
        self.username_entry = tk.Entry(
            username_frame,
            font=("Microsoft YaHei UI", 12),
            width=30
        )
        self.username_entry.pack(fill=tk.X, pady=5)
        self.theme_manager.apply_to_widget(self.username_entry)
        
        password_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        password_frame.pack(fill=tk.X, pady=5)
        
        password_label = tk.Label(
            password_frame,
            text="密码：",
            font=("Microsoft YaHei UI", 11),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        password_label.pack(anchor=tk.W)
        
        self.password_entry = tk.Entry(
            password_frame,
            font=("Microsoft YaHei UI", 12),
            width=30,
            show="●"
        )
        self.password_entry.pack(fill=tk.X, pady=5)
        self.theme_manager.apply_to_widget(self.password_entry)
        self.password_entry.bind("<Return>", lambda e: self.do_login())
        
        button_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        button_frame.pack(fill=tk.X, pady=20)
        
        self.login_button = tk.Button(
            button_frame,
            text="登 录",
            font=("Microsoft YaHei UI", 14, "bold"),
            width=28,
            height=2,
            command=self.do_login
        )
        self.login_button.pack()
        self.theme_manager.apply_to_widget(self.login_button)
        
        theme_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        theme_frame.pack(pady=10)
        
        theme_label = tk.Label(
            theme_frame,
            text="主题：",
            font=("Microsoft YaHei UI", 9),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        theme_label.pack(side=tk.LEFT)
        
        self.theme_var = tk.StringVar(value=self.theme_manager.current_theme)
        
        self.light_radio = tk.Radiobutton(
            theme_frame,
            text="浅色",
            variable=self.theme_var,
            value="light",
            font=("Microsoft YaHei UI", 9),
            bg=self.theme["bg"],
            fg=self.theme["fg"],
            selectcolor=self.theme["entry_bg"],
            command=self.change_theme
        )
        self.light_radio.pack(side=tk.LEFT, padx=10)
        
        self.dark_radio = tk.Radiobutton(
            theme_frame,
            text="深色",
            variable=self.theme_var,
            value="dark",
            font=("Microsoft YaHei UI", 9),
            bg=self.theme["bg"],
            fg=self.theme["fg"],
            selectcolor=self.theme["entry_bg"],
            command=self.change_theme
        )
        self.dark_radio.pack(side=tk.LEFT)
        
        tip_label = tk.Label(
            main_frame,
            text="默认管理员账号：admin / admin123",
            font=("Microsoft YaHei UI", 8),
            bg=self.theme["bg"],
            fg=self.theme["warning"]
        )
        tip_label.pack(pady=5)
    
    def change_theme(self):
        new_theme = self.theme_var.get()
        if self.theme_manager.set_theme(new_theme):
            self.theme = self.theme_manager.get_theme()
            self.refresh_ui()
    
    def refresh_ui(self):
        self.root.configure(bg=self.theme["bg"])
        self.theme_manager.apply_to_widget(self.root)
        
        for widget in self.root.winfo_children():
            self.apply_theme_to_widget(widget)
    
    def apply_theme_to_widget(self, widget):
        self.theme_manager.apply_to_widget(widget)
        for child in widget.winfo_children():
            self.apply_theme_to_widget(child)
    
    def do_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username:
            messagebox.showerror("输入错误", "用户名不能为空！", parent=self.root)
            self.username_entry.focus_set()
            return
        
        if len(username) < 2:
            messagebox.showerror("输入错误", "用户名长度不能少于2个字符！", parent=self.root)
            self.username_entry.focus_set()
            return
        
        if not password:
            messagebox.showerror("输入错误", "密码不能为空！", parent=self.root)
            self.password_entry.focus_set()
            return
        
        if len(password) < 4:
            messagebox.showerror("输入错误", "密码长度不能少于4个字符！", parent=self.root)
            self.password_entry.focus_set()
            return
        
        employee = self.db.authenticate(username, password)
        
        if employee:
            self.current_user = employee
            self.current_shift = self.db.get_active_shift(employee['id'])
            
            if self.current_shift:
                self.open_main_window()
            else:
                self.show_start_shift_dialog()
        else:
            messagebox.showerror("登录失败", "用户名或密码错误！", parent=self.root)
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus_set()
    
    def show_start_shift_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("开始交班")
        dialog.geometry("350x200")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - 350) // 2
        y = (screen_height - 200) // 2
        dialog.geometry(f"350x200+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.theme["bg"])
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        title_label = tk.Label(
            main_frame,
            text="开始新的交班",
            font=("Microsoft YaHei UI", 14, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(pady=(0, 15))
        
        cash_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        cash_frame.pack(fill=tk.X, pady=5)
        
        cash_label = tk.Label(
            cash_frame,
            text="起始备用金（元）：",
            font=("Microsoft YaHei UI", 11),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        cash_label.pack(anchor=tk.W)
        
        self.start_cash_entry = tk.Entry(
            cash_frame,
            font=("Microsoft YaHei UI", 12),
            width=20
        )
        self.start_cash_entry.pack(fill=tk.X, pady=5)
        self.start_cash_entry.insert(0, "0")
        self.theme_manager.apply_to_widget(self.start_cash_entry)
        
        button_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        button_frame.pack(pady=20)
        
        start_button = tk.Button(
            button_frame,
            text="开始交班",
            font=("Microsoft YaHei UI", 11, "bold"),
            width=12,
            command=lambda: self.start_shift_and_login(dialog)
        )
        start_button.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(start_button)
        
        cancel_button = tk.Button(
            button_frame,
            text="取消",
            font=("Microsoft YaHei UI", 11),
            width=12,
            command=dialog.destroy
        )
        cancel_button.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(cancel_button)
    
    def start_shift_and_login(self, dialog):
        try:
            start_cash = float(self.start_cash_entry.get().strip() or "0")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的金额！", parent=dialog)
            return
        
        shift_id = self.db.start_shift(self.current_user['id'], start_cash)
        self.current_shift = self.db.get_shift_by_id(shift_id)
        
        dialog.destroy()
        self.open_main_window()
    
    def open_main_window(self):
        self.root.withdraw()
        
        main_window = MainWindow(
            self.root,
            self.current_user,
            self.current_shift,
            self.theme_manager,
            self.db
        )
        main_window.run()
    
    def run(self):
        self.username_entry.focus_set()
        self.root.mainloop()

if __name__ == "__main__":
    app = LoginWindow()
    app.run()
