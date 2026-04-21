import tkinter as tk
from tkinter import ttk, messagebox

class EmployeesWindow:
    def __init__(self, parent, theme_manager, db):
        self.parent = parent
        self.theme_manager = theme_manager
        self.theme = theme_manager.get_theme()
        self.db = db
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.parent, bg=self.theme["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        header_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        header_frame.pack(fill=tk.X, pady=10)
        
        title_label = tk.Label(
            header_frame,
            text="👥 员工管理",
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        
        add_button = tk.Button(
            header_frame,
            text="➕ 添加员工",
            font=("Microsoft YaHei UI", 11, "bold"),
            command=self.show_add_dialog
        )
        add_button.pack(side=tk.RIGHT, padx=5)
        self.theme_manager.apply_to_widget(add_button)
        
        edit_button = tk.Button(
            header_frame,
            text="✏️ 编辑员工",
            font=("Microsoft YaHei UI", 11),
            command=self.show_edit_dialog
        )
        edit_button.pack(side=tk.RIGHT, padx=5)
        self.theme_manager.apply_to_widget(edit_button)
        
        delete_button = tk.Button(
            header_frame,
            text="🗑️ 删除员工",
            font=("Microsoft YaHei UI", 11),
            command=self.delete_employee
        )
        delete_button.pack(side=tk.RIGHT, padx=5)
        self.theme_manager.apply_to_widget(delete_button)
        
        table_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("id", "username", "name", "role", "created_at")
        self.employees_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        self.employees_tree.heading("id", text="ID")
        self.employees_tree.heading("username", text="用户名")
        self.employees_tree.heading("name", text="姓名")
        self.employees_tree.heading("role", text="角色")
        self.employees_tree.heading("created_at", text="创建时间")
        
        self.employees_tree.column("id", width=80, anchor=tk.CENTER)
        self.employees_tree.column("username", width=150, anchor=tk.W)
        self.employees_tree.column("name", width=150, anchor=tk.W)
        self.employees_tree.column("role", width=100, anchor=tk.CENTER)
        self.employees_tree.column("created_at", width=200, anchor=tk.CENTER)
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.employees_tree.yview)
        self.employees_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.employees_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.theme_manager.apply_to_widget(self.employees_tree)
        
        stats_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="共 0 名员工",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        self.stats_label.pack(side=tk.LEFT, padx=10)
        
        refresh_button = tk.Button(
            stats_frame,
            text="刷新",
            font=("Microsoft YaHei UI", 10),
            command=self.load_employees
        )
        refresh_button.pack(side=tk.RIGHT, padx=10)
        self.theme_manager.apply_to_widget(refresh_button)
        
        self.load_employees()
    
    def load_employees(self):
        for item in self.employees_tree.get_children():
            self.employees_tree.delete(item)
        
        employees = self.db.get_all_employees()
        
        role_names = {
            "cashier": "收银员",
            "admin": "管理员"
        }
        
        for emp in employees:
            role_text = role_names.get(emp["role"], emp["role"])
            
            self.employees_tree.insert("", tk.END, values=(
                emp["id"],
                emp["username"],
                emp["name"],
                role_text,
                emp["created_at"]
            ))
        
        self.stats_label.config(text=f"共 {len(employees)} 名员工")
    
    def get_selected_employee(self):
        selected = self.employees_tree.selection()
        if not selected:
            return None
        
        item = self.employees_tree.item(selected[0])
        employee_id = item["values"][0]
        
        employees = self.db.get_all_employees()
        for emp in employees:
            if emp["id"] == employee_id:
                return emp
        
        return None
    
    def show_add_dialog(self):
        dialog = tk.Toplevel(self.parent)
        dialog.title("添加员工")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.parent)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, bg=self.theme["bg"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        fields = [
            ("用户名 *", "username"),
            ("姓名 *", "name"),
            ("密码 *", "password"),
            ("角色 *", "role")
        ]
        
        entries = {}
        
        for label_text, field_name in fields:
            field_frame = tk.Frame(form_frame, bg=self.theme["bg"])
            field_frame.pack(fill=tk.X, pady=8)
            
            label = tk.Label(
                field_frame,
                text=label_text,
                font=("Microsoft YaHei UI", 10),
                bg=self.theme["bg"],
                fg=self.theme["fg"]
            )
            label.pack(anchor=tk.W)
            
            if field_name == "role":
                role_options = ["收银员", "管理员"]
                role_map = {"收银员": "cashier", "管理员": "admin"}
                
                var = tk.StringVar(value="收银员")
                entry = ttk.Combobox(
                    field_frame,
                    textvariable=var,
                    font=("Microsoft YaHei UI", 11),
                    state="readonly",
                    values=role_options,
                    width=28
                )
                entry.pack(fill=tk.X)
                
                entries[field_name] = {"widget": entry, "var": var, "map": role_map}
            else:
                show = "●" if field_name == "password" else None
                entry = tk.Entry(
                    field_frame,
                    font=("Microsoft YaHei UI", 11),
                    width=30,
                    show=show
                )
                entry.pack(fill=tk.X)
                self.theme_manager.apply_to_widget(entry)
                entries[field_name] = {"widget": entry}
        
        button_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        button_frame.pack(pady=15)
        
        def do_add():
            username = entries["username"]["widget"].get().strip()
            name = entries["name"]["widget"].get().strip()
            password = entries["password"]["widget"].get().strip()
            role_display = entries["role"]["var"].get()
            role = entries["role"]["map"].get(role_display, "cashier")
            
            if not username:
                messagebox.showerror("输入错误", "用户名不能为空！", parent=dialog)
                entries["username"]["widget"].focus_set()
                return
            
            if len(username) < 2 or len(username) > 20:
                messagebox.showerror("输入错误", "用户名长度必须在2-20个字符之间！", parent=dialog)
                entries["username"]["widget"].focus_set()
                return
            
            if not name:
                messagebox.showerror("输入错误", "姓名不能为空！", parent=dialog)
                entries["name"]["widget"].focus_set()
                return
            
            if len(name) < 1 or len(name) > 20:
                messagebox.showerror("输入错误", "姓名长度必须在1-20个字符之间！", parent=dialog)
                entries["name"]["widget"].focus_set()
                return
            
            if not password:
                messagebox.showerror("输入错误", "密码不能为空！", parent=dialog)
                entries["password"]["widget"].focus_set()
                return
            
            if len(password) < 4 or len(password) > 20:
                messagebox.showerror("输入错误", "密码长度必须在4-20个字符之间！", parent=dialog)
                entries["password"]["widget"].focus_set()
                return
            
            confirm = messagebox.askyesno(
                "确认添加",
                f"确定添加以下员工？\n\n用户名：{username}\n姓名：{name}\n角色：{role_display}",
                parent=dialog
            )
            if not confirm:
                return
            
            employee_id = self.db.add_employee(
                username=username,
                password=password,
                name=name,
                role=role
            )
            
            if employee_id:
                messagebox.showinfo("成功", f"员工添加成功！\n\n员工ID：{employee_id}", parent=dialog)
                dialog.destroy()
                self.load_employees()
            else:
                messagebox.showerror("添加失败", "用户名已存在！", parent=dialog)
                entries["username"]["widget"].focus_set()
        
        save_button = tk.Button(
            button_frame,
            text="保 存",
            font=("Microsoft YaHei UI", 13, "bold"),
            width=15,
            height=2,
            command=do_add
        )
        save_button.pack(side=tk.LEFT, padx=15)
        self.theme_manager.apply_to_widget(save_button)
        
        cancel_button = tk.Button(
            button_frame,
            text="取 消",
            font=("Microsoft YaHei UI", 12),
            width=15,
            height=2,
            command=dialog.destroy
        )
        cancel_button.pack(side=tk.LEFT, padx=15)
        self.theme_manager.apply_to_widget(cancel_button)
        
        entries["username"]["widget"].focus_set()
    
    def show_edit_dialog(self):
        employee = self.get_selected_employee()
        if not employee:
            messagebox.showwarning("提示", "请先选择一个员工！", parent=self.parent)
            return
        
        dialog = tk.Toplevel(self.parent)
        dialog.title("编辑员工")
        dialog.geometry("450x420")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.parent)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, bg=self.theme["bg"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        info_label = tk.Label(
            form_frame,
            text=f"编辑员工 - ID: {employee['id']}",
            font=("Microsoft YaHei UI", 14, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        info_label.pack(pady=(0, 10))
        
        fields = [
            ("用户名", "username", True),
            ("姓名", "name", False),
            ("新密码（留空则不修改）", "password", False),
            ("角色", "role", False)
        ]
        
        entries = {}
        
        for label_text, field_name, is_readonly in fields:
            field_frame = tk.Frame(form_frame, bg=self.theme["bg"])
            field_frame.pack(fill=tk.X, pady=6)
            
            label = tk.Label(
                field_frame,
                text=label_text,
                font=("Microsoft YaHei UI", 10, "bold"),
                bg=self.theme["bg"],
                fg=self.theme["fg"]
            )
            label.pack(anchor=tk.W)
            
            if field_name == "role":
                role_options = ["收银员", "管理员"]
                role_map = {"收银员": "cashier", "管理员": "admin"}
                reverse_map = {"cashier": "收银员", "admin": "管理员"}
                
                var = tk.StringVar(value=reverse_map.get(employee["role"], "收银员"))
                entry = ttk.Combobox(
                    field_frame,
                    textvariable=var,
                    font=("Microsoft YaHei UI", 11),
                    state="readonly",
                    values=role_options,
                    width=30
                )
                entry.pack(fill=tk.X)
                
                entries[field_name] = {"widget": entry, "var": var, "map": role_map}
            else:
                show = "●" if field_name == "password" else None
                entry = tk.Entry(
                    field_frame,
                    font=("Microsoft YaHei UI", 11),
                    width=32,
                    show=show
                )
                entry.pack(fill=tk.X)
                self.theme_manager.apply_to_widget(entry)
                
                if field_name != "password" and employee.get(field_name):
                    entry.insert(0, employee[field_name])
                
                if is_readonly:
                    entry.config(state="readonly")
                
                entries[field_name] = {"widget": entry}
        
        button_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        button_frame.pack(pady=15)
        
        def do_edit():
            name = entries["name"]["widget"].get().strip()
            password = entries["password"]["widget"].get().strip()
            role_display = entries["role"]["var"].get()
            role = entries["role"]["map"].get(role_display, "cashier")
            
            if not name:
                messagebox.showerror("输入错误", "姓名不能为空！", parent=dialog)
                entries["name"]["widget"].focus_set()
                return
            
            if len(name) < 1 or len(name) > 20:
                messagebox.showerror("输入错误", "姓名长度必须在1-20个字符之间！", parent=dialog)
                entries["name"]["widget"].focus_set()
                return
            
            if password and (len(password) < 4 or len(password) > 20):
                messagebox.showerror("输入错误", "密码长度必须在4-20个字符之间！", parent=dialog)
                entries["password"]["widget"].focus_set()
                return
            
            confirm = messagebox.askyesno(
                "确认更新",
                f"确定更新以下员工信息？\n\n姓名：{name}\n角色：{role_display}\n{'密码：已修改' if password else '密码：未修改'}",
                parent=dialog
            )
            if not confirm:
                return
            
            self.db.update_employee(
                employee_id=employee["id"],
                name=name,
                password=password if password else None,
                role=role
            )
            
            messagebox.showinfo("成功", "员工信息更新成功！", parent=dialog)
            dialog.destroy()
            self.load_employees()
        
        save_button = tk.Button(
            button_frame,
            text="保 存",
            font=("Microsoft YaHei UI", 13, "bold"),
            width=15,
            height=2,
            command=do_edit
        )
        save_button.pack(side=tk.LEFT, padx=15)
        self.theme_manager.apply_to_widget(save_button)
        
        cancel_button = tk.Button(
            button_frame,
            text="取 消",
            font=("Microsoft YaHei UI", 12),
            width=15,
            height=2,
            command=dialog.destroy
        )
        cancel_button.pack(side=tk.LEFT, padx=15)
        self.theme_manager.apply_to_widget(cancel_button)
        
        entries["name"]["widget"].focus_set()
    
    def delete_employee(self):
        employee = self.get_selected_employee()
        if not employee:
            messagebox.showwarning("提示", "请先选择一个员工！", parent=self.parent)
            return
        
        if employee["role"] == "admin":
            admins = [e for e in self.db.get_all_employees() if e["role"] == "admin"]
            if len(admins) <= 1:
                messagebox.showerror(
                    "错误",
                    "无法删除最后一个管理员账号！\n请先添加另一个管理员后再删除此账号。",
                    parent=self.parent
                )
                return
        
        result = messagebox.askyesno(
            "确认删除",
            f"确定要删除员工 '{employee['name']}' 吗？\n\n注意：如果该员工已有销售记录，将无法删除。",
            parent=self.parent
        )
        
        if result:
            success = self.db.delete_employee(employee["id"])
            if success:
                messagebox.showinfo("成功", "员工已删除！", parent=self.parent)
                self.load_employees()
            else:
                messagebox.showerror(
                    "错误",
                    "删除失败！该员工可能已有销售记录。",
                    parent=self.parent
                )
