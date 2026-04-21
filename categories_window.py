import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class CategoriesWindow:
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
            text="🏷️ 商品分类管理",
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        
        add_button = tk.Button(
            header_frame,
            text="➕ 添加分类",
            font=("Microsoft YaHei UI", 11, "bold"),
            command=self.show_add_dialog
        )
        add_button.pack(side=tk.RIGHT, padx=5)
        self.theme_manager.apply_to_widget(add_button)
        
        edit_button = tk.Button(
            header_frame,
            text="✏️ 编辑分类",
            font=("Microsoft YaHei UI", 11),
            command=self.show_edit_dialog
        )
        edit_button.pack(side=tk.RIGHT, padx=5)
        self.theme_manager.apply_to_widget(edit_button)
        
        delete_button = tk.Button(
            header_frame,
            text="🗑️ 删除分类",
            font=("Microsoft YaHei UI", 11),
            command=self.delete_category
        )
        delete_button.pack(side=tk.RIGHT, padx=5)
        self.theme_manager.apply_to_widget(delete_button)
        
        table_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("id", "name", "description", "created_at")
        self.categories_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        self.categories_tree.heading("id", text="ID")
        self.categories_tree.heading("name", text="分类名称")
        self.categories_tree.heading("description", text="描述")
        self.categories_tree.heading("created_at", text="创建时间")
        
        self.categories_tree.column("id", width=80, anchor=tk.CENTER)
        self.categories_tree.column("name", width=200, anchor=tk.W)
        self.categories_tree.column("description", width=350, anchor=tk.W)
        self.categories_tree.column("created_at", width=200, anchor=tk.CENTER)
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.categories_tree.yview)
        self.categories_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.categories_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.theme_manager.apply_to_widget(self.categories_tree)
        
        stats_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        stats_frame.pack(fill=tk.X, pady=10)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="共 0 个分类",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        self.stats_label.pack(side=tk.LEFT, padx=10)
        
        refresh_button = tk.Button(
            stats_frame,
            text="刷新",
            font=("Microsoft YaHei UI", 10),
            command=self.load_categories
        )
        refresh_button.pack(side=tk.RIGHT, padx=10)
        self.theme_manager.apply_to_widget(refresh_button)
        
        self.load_categories()
    
    def load_categories(self):
        for item in self.categories_tree.get_children():
            self.categories_tree.delete(item)
        
        categories = self.db.get_all_categories()
        
        for cat in categories:
            self.categories_tree.insert("", tk.END, values=(
                cat["id"],
                cat["name"],
                cat["description"] or "",
                cat["created_at"]
            ))
        
        self.stats_label.config(text=f"共 {len(categories)} 个分类")
    
    def get_selected_category(self):
        selected = self.categories_tree.selection()
        if not selected:
            return None
        
        item = self.categories_tree.item(selected[0])
        category_id = item["values"][0]
        
        categories = self.db.get_all_categories()
        for cat in categories:
            if cat["id"] == category_id:
                return cat
        
        return None
    
    def show_add_dialog(self):
        dialog = tk.Toplevel(self.parent)
        dialog.title("添加分类")
        dialog.geometry("400x250")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.parent)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, bg=self.theme["bg"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        name_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        name_frame.pack(fill=tk.X, pady=10)
        
        name_label = tk.Label(
            name_frame,
            text="分类名称 *",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        name_label.pack(anchor=tk.W)
        
        self.new_name_entry = tk.Entry(
            name_frame,
            font=("Microsoft YaHei UI", 12),
            width=30
        )
        self.new_name_entry.pack(fill=tk.X, pady=5)
        self.theme_manager.apply_to_widget(self.new_name_entry)
        
        desc_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        desc_frame.pack(fill=tk.X, pady=10)
        
        desc_label = tk.Label(
            desc_frame,
            text="分类描述",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        desc_label.pack(anchor=tk.W)
        
        self.new_desc_entry = tk.Entry(
            desc_frame,
            font=("Microsoft YaHei UI", 12),
            width=30
        )
        self.new_desc_entry.pack(fill=tk.X, pady=5)
        self.theme_manager.apply_to_widget(self.new_desc_entry)
        
        button_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        button_frame.pack(pady=15)
        
        save_button = tk.Button(
            button_frame,
            text="保 存",
            font=("Microsoft YaHei UI", 13, "bold"),
            width=15,
            height=2,
            command=lambda: self.do_add_category(dialog)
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
        
        self.new_name_entry.focus_set()
    
    def do_add_category(self, dialog):
        name = self.new_name_entry.get().strip()
        if not name:
            messagebox.showerror("输入错误", "分类名称不能为空！", parent=dialog)
            self.new_name_entry.focus_set()
            return
        
        if len(name) < 1 or len(name) > 30:
            messagebox.showerror("输入错误", "分类名称长度必须在1-30个字符之间！", parent=dialog)
            self.new_name_entry.focus_set()
            return
        
        description = self.new_desc_entry.get().strip()
        if not description:
            description = None
        elif len(description) > 200:
            messagebox.showerror("输入错误", "分类描述不能超过200个字符！", parent=dialog)
            return
        
        confirm = messagebox.askyesno(
            "确认添加",
            f"确定添加以下分类？\n\n分类名称：{name}\n描述：{description or '无'}",
            parent=dialog
        )
        if not confirm:
            return
        
        category_id = self.db.add_category(name, description)
        
        if category_id:
            messagebox.showinfo("成功", f"分类添加成功！\n\n分类ID：{category_id}", parent=dialog)
            dialog.destroy()
            self.load_categories()
        else:
            messagebox.showerror("添加失败", "分类名称已存在！", parent=dialog)
            self.new_name_entry.focus_set()
    
    def show_edit_dialog(self):
        category = self.get_selected_category()
        if not category:
            messagebox.showwarning("提示", "请先选择一个分类！", parent=self.parent)
            return
        
        dialog = tk.Toplevel(self.parent)
        dialog.title("编辑分类")
        dialog.geometry("420x280")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.parent)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, bg=self.theme["bg"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        title_label = tk.Label(
            form_frame,
            text=f"编辑分类 - ID: {category['id']}",
            font=("Microsoft YaHei UI", 14, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(pady=(0, 10))
        
        name_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        name_frame.pack(fill=tk.X, pady=8)
        
        name_label = tk.Label(
            name_frame,
            text="分类名称 *",
            font=("Microsoft YaHei UI", 10, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        name_label.pack(anchor=tk.W)
        
        self.edit_name_entry = tk.Entry(
            name_frame,
            font=("Microsoft YaHei UI", 12),
            width=32
        )
        self.edit_name_entry.pack(fill=tk.X, pady=5)
        self.edit_name_entry.insert(0, category["name"])
        self.theme_manager.apply_to_widget(self.edit_name_entry)
        
        desc_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        desc_frame.pack(fill=tk.X, pady=8)
        
        desc_label = tk.Label(
            desc_frame,
            text="分类描述",
            font=("Microsoft YaHei UI", 10, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        desc_label.pack(anchor=tk.W)
        
        self.edit_desc_entry = tk.Entry(
            desc_frame,
            font=("Microsoft YaHei UI", 12),
            width=32
        )
        self.edit_desc_entry.pack(fill=tk.X, pady=5)
        if category["description"]:
            self.edit_desc_entry.insert(0, category["description"])
        self.theme_manager.apply_to_widget(self.edit_desc_entry)
        
        button_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        button_frame.pack(pady=15)
        
        def do_edit():
            name = self.edit_name_entry.get().strip()
            if not name:
                messagebox.showerror("输入错误", "分类名称不能为空！", parent=dialog)
                self.edit_name_entry.focus_set()
                return
            
            if len(name) < 1 or len(name) > 30:
                messagebox.showerror("输入错误", "分类名称长度必须在1-30个字符之间！", parent=dialog)
                self.edit_name_entry.focus_set()
                return
            
            description = self.edit_desc_entry.get().strip()
            if not description:
                description = None
            elif len(description) > 200:
                messagebox.showerror("输入错误", "分类描述不能超过200个字符！", parent=dialog)
                return
            
            confirm = messagebox.askyesno(
                "确认更新",
                f"确定更新以下分类？\n\n分类名称：{name}\n描述：{description or '无'}",
                parent=dialog
            )
            if not confirm:
                return
            
            self.db.update_category(category["id"], name, description)
            
            messagebox.showinfo("成功", "分类更新成功！", parent=dialog)
            dialog.destroy()
            self.load_categories()
        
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
        
        self.edit_name_entry.focus_set()
    
    def delete_category(self):
        category = self.get_selected_category()
        if not category:
            messagebox.showwarning("提示", "请先选择一个分类！", parent=self.parent)
            return
        
        result = messagebox.askyesno(
            "确认删除",
            f"确定要删除分类 '{category['name']}' 吗？\n\n注意：如果该分类下有商品，将无法删除。",
            parent=self.parent
        )
        
        if result:
            success = self.db.delete_category(category["id"])
            if success:
                messagebox.showinfo("成功", "分类已删除！", parent=self.parent)
                self.load_categories()
            else:
                messagebox.showerror(
                    "错误",
                    "删除失败！该分类下可能还有商品，请先删除或转移商品后再删除分类。",
                    parent=self.parent
                )
