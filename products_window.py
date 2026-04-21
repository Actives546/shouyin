import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class ProductsWindow:
    def __init__(self, parent, current_user, theme_manager, db):
        self.parent = parent
        self.current_user = current_user
        self.theme_manager = theme_manager
        self.theme = theme_manager.get_theme()
        self.db = db
        
        self.is_admin = current_user['role'] == 'admin'
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.parent, bg=self.theme["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        header_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        header_frame.pack(fill=tk.X, pady=10)
        
        title_label = tk.Label(
            header_frame,
            text="📦 商品管理",
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(side=tk.LEFT, padx=10)
        
        if self.is_admin:
            add_button = tk.Button(
                header_frame,
                text="➕ 添加商品",
                font=("Microsoft YaHei UI", 11, "bold"),
                command=self.show_add_dialog
            )
            add_button.pack(side=tk.RIGHT, padx=5)
            self.theme_manager.apply_to_widget(add_button)
            
            edit_button = tk.Button(
                header_frame,
                text="✏️ 编辑商品",
                font=("Microsoft YaHei UI", 11),
                command=self.show_edit_dialog
            )
            edit_button.pack(side=tk.RIGHT, padx=5)
            self.theme_manager.apply_to_widget(edit_button)
            
            delete_button = tk.Button(
                header_frame,
                text="🗑️ 删除商品",
                font=("Microsoft YaHei UI", 11),
                command=self.delete_product
            )
            delete_button.pack(side=tk.RIGHT, padx=5)
            self.theme_manager.apply_to_widget(delete_button)
        
        search_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        search_frame.pack(fill=tk.X, pady=5)
        
        search_label = tk.Label(
            search_frame,
            text="搜索：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        search_label.pack(side=tk.LEFT, padx=10)
        
        self.search_entry = tk.Entry(
            search_frame,
            font=("Microsoft YaHei UI", 11),
            width=30
        )
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(self.search_entry)
        self.search_entry.bind("<Return>", lambda e: self.search_products())
        
        search_button = tk.Button(
            search_frame,
            text="搜索",
            font=("Microsoft YaHei UI", 10),
            command=self.search_products
        )
        search_button.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(search_button)
        
        refresh_button = tk.Button(
            search_frame,
            text="刷新",
            font=("Microsoft YaHei UI", 10),
            command=self.load_products
        )
        refresh_button.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(refresh_button)
        
        category_label = tk.Label(
            search_frame,
            text="分类：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        category_label.pack(side=tk.LEFT, padx=20)
        
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(
            search_frame,
            textvariable=self.category_var,
            font=("Microsoft YaHei UI", 10),
            state="readonly",
            width=15
        )
        self.category_combo.pack(side=tk.LEFT, padx=5)
        self.category_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_by_category())
        
        table_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("id", "name", "barcode", "category", "price", "stock", "description")
        self.products_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        self.products_tree.heading("id", text="ID")
        self.products_tree.heading("name", text="商品名称")
        self.products_tree.heading("barcode", text="条码")
        self.products_tree.heading("category", text="分类")
        self.products_tree.heading("price", text="单价")
        self.products_tree.heading("stock", text="库存")
        self.products_tree.heading("description", text="描述")
        
        self.products_tree.column("id", width=50, anchor=tk.CENTER)
        self.products_tree.column("name", width=180, anchor=tk.W)
        self.products_tree.column("barcode", width=120, anchor=tk.CENTER)
        self.products_tree.column("category", width=100, anchor=tk.CENTER)
        self.products_tree.column("price", width=80, anchor=tk.E)
        self.products_tree.column("stock", width=60, anchor=tk.CENTER)
        self.products_tree.column("description", width=200, anchor=tk.W)
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.products_tree.xview)
        self.products_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.products_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.theme_manager.apply_to_widget(self.products_tree)
        
        if self.is_admin:
            stock_frame = tk.Frame(main_frame, bg=self.theme["bg"])
            stock_frame.pack(fill=tk.X, pady=5)
            
            stock_label = tk.Label(
                stock_frame,
                text="库存管理：",
                font=("Microsoft YaHei UI", 10, "bold"),
                bg=self.theme["bg"],
                fg=self.theme["accent"]
            )
            stock_label.pack(side=tk.LEFT, padx=10)
            
            add_stock_button = tk.Button(
                stock_frame,
                text="📥 进货",
                font=("Microsoft YaHei UI", 10),
                command=self.add_stock
            )
            add_stock_button.pack(side=tk.LEFT, padx=5)
            self.theme_manager.apply_to_widget(add_stock_button)
        
        self.load_categories()
        self.load_products()
    
    def load_categories(self):
        categories = self.db.get_all_categories()
        category_names = ["全部分类"] + [cat["name"] for cat in categories]
        self.category_combo["values"] = category_names
        self.category_combo.current(0)
        
        self.categories_map = {cat["name"]: cat["id"] for cat in categories}
    
    def load_products(self, category_id=None, search_text=None):
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        if search_text:
            products = self.db.get_all_products()
            filtered = []
            for p in products:
                if search_text.lower() in p["name"].lower() or \
                   (p["barcode"] and search_text in p["barcode"]):
                    filtered.append(p)
            products = filtered
        elif category_id:
            products = self.db.get_products_by_category(category_id)
        else:
            products = self.db.get_all_products()
        
        for product in products:
            category_name = product.get("category_name", "未分类") or "未分类"
            description = product.get("description", "") or ""
            
            self.products_tree.insert("", tk.END, values=(
                product["id"],
                product["name"],
                product["barcode"] or "",
                category_name,
                f"¥{product['price']:.2f}",
                product["stock"],
                description[:30]
            ))
    
    def filter_by_category(self):
        selected = self.category_var.get()
        if selected == "全部分类":
            self.load_products()
        else:
            category_id = self.categories_map.get(selected)
            if category_id:
                self.load_products(category_id=category_id)
    
    def search_products(self):
        search_text = self.search_entry.get().strip()
        if search_text:
            self.load_products(search_text=search_text)
        else:
            self.filter_by_category()
    
    def get_selected_product(self):
        selected = self.products_tree.selection()
        if not selected:
            return None
        
        item = self.products_tree.item(selected[0])
        product_id = item["values"][0]
        
        products = self.db.get_all_products()
        for p in products:
            if p["id"] == product_id:
                return p
        
        return None
    
    def show_add_dialog(self):
        dialog = tk.Toplevel(self.parent)
        dialog.title("添加商品")
        dialog.geometry("500x560")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.parent)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, bg=self.theme["bg"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        fields = [
            ("商品名称 *", "name"),
            ("条码", "barcode"),
            ("分类", "category"),
            ("单价 *", "price"),
            ("库存", "stock"),
            ("商品描述", "description")
        ]
        
        entries = {}
        
        for label_text, field_name in fields:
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
            
            if field_name == "category":
                categories = self.db.get_all_categories()
                category_options = [cat["name"] for cat in categories]
                category_map = {cat["name"]: cat["id"] for cat in categories}
                
                var = tk.StringVar()
                entry = ttk.Combobox(
                    field_frame,
                    textvariable=var,
                    font=("Microsoft YaHei UI", 11),
                    state="readonly",
                    width=38
                )
                entry["values"] = category_options
                if category_options:
                    entry.current(0)
                entry.pack(fill=tk.X)
                
                entries[field_name] = {"widget": entry, "var": var, "map": category_map}
            elif field_name == "description":
                entry = tk.Text(
                    field_frame,
                    font=("Microsoft YaHei UI", 11),
                    height=5,
                    width=38
                )
                entry.pack(fill=tk.X)
                self.theme_manager.apply_to_widget(entry)
                entries[field_name] = {"widget": entry, "type": "text"}
            else:
                entry = tk.Entry(
                    field_frame,
                    font=("Microsoft YaHei UI", 11),
                    width=38
                )
                entry.pack(fill=tk.X)
                self.theme_manager.apply_to_widget(entry)
                entries[field_name] = {"widget": entry}
        
        button_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        button_frame.pack(pady=15)
        
        def do_add():
            try:
                name = entries["name"]["widget"].get().strip()
                if not name:
                    messagebox.showerror("输入错误", "商品名称不能为空！", parent=dialog)
                    entries["name"]["widget"].focus_set()
                    return
                
                if len(name) < 1 or len(name) > 50:
                    messagebox.showerror("输入错误", "商品名称长度必须在1-50个字符之间！", parent=dialog)
                    entries["name"]["widget"].focus_set()
                    return
                
                try:
                    price_text = entries["price"]["widget"].get().strip()
                    if not price_text:
                        messagebox.showerror("输入错误", "单价不能为空！", parent=dialog)
                        entries["price"]["widget"].focus_set()
                        return
                    price = float(price_text)
                    if price < 0:
                        messagebox.showerror("输入错误", "单价不能为负数！", parent=dialog)
                        entries["price"]["widget"].focus_set()
                        return
                    if price > 999999.99:
                        messagebox.showerror("输入错误", "单价超出最大限制！", parent=dialog)
                        entries["price"]["widget"].focus_set()
                        return
                except ValueError:
                    messagebox.showerror("输入错误", "请输入有效的单价（数字格式）！", parent=dialog)
                    entries["price"]["widget"].focus_set()
                    return
                
                barcode = entries["barcode"]["widget"].get().strip()
                if not barcode:
                    barcode = None
                elif len(barcode) > 50:
                    messagebox.showerror("输入错误", "条码长度不能超过50个字符！", parent=dialog)
                    entries["barcode"]["widget"].focus_set()
                    return
                
                category_name = entries["category"]["var"].get()
                category_id = entries["category"]["map"].get(category_name)
                
                try:
                    stock_text = entries["stock"]["widget"].get().strip()
                    if not stock_text:
                        stock = 0
                    else:
                        stock = int(stock_text)
                    if stock < 0:
                        messagebox.showerror("输入错误", "库存不能为负数！", parent=dialog)
                        entries["stock"]["widget"].focus_set()
                        return
                    if stock > 999999:
                        messagebox.showerror("输入错误", "库存数量超出最大限制！", parent=dialog)
                        entries["stock"]["widget"].focus_set()
                        return
                except ValueError:
                    messagebox.showerror("输入错误", "请输入有效的库存数量（整数格式）！", parent=dialog)
                    entries["stock"]["widget"].focus_set()
                    return
                
                description = entries["description"]["widget"].get("1.0", tk.END).strip()
                if not description:
                    description = None
                elif len(description) > 500:
                    messagebox.showerror("输入错误", "商品描述不能超过500个字符！", parent=dialog)
                    return
                
                confirm_msg = f"""
确认添加以下商品？

商品名称：{name}
条码：{barcode or "无"}
分类：{category_name}
单价：¥{price:.2f}
库存：{stock}
描述：{description or "无"}
"""
                
                confirm = messagebox.askyesno("确认添加", confirm_msg.strip(), parent=dialog)
                if not confirm:
                    return
                
                product_id = self.db.add_product(
                    name=name,
                    price=price,
                    barcode=barcode,
                    category_id=category_id,
                    stock=stock,
                    description=description
                )
                
                if product_id:
                    messagebox.showinfo("成功", f"商品添加成功！\n\n商品ID：{product_id}", parent=dialog)
                    dialog.destroy()
                    self.load_products()
                else:
                    messagebox.showerror("添加失败", "条码已存在，请使用其他条码！", parent=dialog)
                    entries["barcode"]["widget"].focus_set()
                    
            except Exception as e:
                messagebox.showerror("错误", f"添加失败：{str(e)}", parent=dialog)
        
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
        
        entries["name"]["widget"].focus_set()
    
    def show_edit_dialog(self):
        product = self.get_selected_product()
        if not product:
            messagebox.showwarning("提示", "请先选择一个商品！", parent=self.parent)
            return
        
        dialog = tk.Toplevel(self.parent)
        dialog.title("编辑商品")
        dialog.geometry("500x560")
        dialog.resizable(False, False)
        dialog.configure(bg=self.theme["bg"])
        dialog.transient(self.parent)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, bg=self.theme["bg"])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        title_label = tk.Label(
            form_frame,
            text=f"编辑商品 - ID: {product['id']}",
            font=("Microsoft YaHei UI", 14, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        title_label.pack(pady=(0, 10))
        
        fields = [
            ("商品名称 *", "name"),
            ("条码", "barcode"),
            ("分类", "category"),
            ("单价 *", "price"),
            ("库存", "stock"),
            ("商品描述", "description")
        ]
        
        entries = {}
        
        for label_text, field_name in fields:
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
            
            if field_name == "category":
                categories = self.db.get_all_categories()
                category_options = [cat["name"] for cat in categories]
                category_map = {cat["name"]: cat["id"] for cat in categories}
                
                var = tk.StringVar()
                entry = ttk.Combobox(
                    field_frame,
                    textvariable=var,
                    font=("Microsoft YaHei UI", 11),
                    state="readonly",
                    width=38
                )
                entry["values"] = category_options
                
                current_category = product.get("category_name")
                if current_category in category_options:
                    entry.current(category_options.index(current_category))
                elif category_options:
                    entry.current(0)
                    
                entry.pack(fill=tk.X)
                
                entries[field_name] = {"widget": entry, "var": var, "map": category_map}
            elif field_name == "description":
                entry = tk.Text(
                    field_frame,
                    font=("Microsoft YaHei UI", 11),
                    height=5,
                    width=38
                )
                entry.pack(fill=tk.X)
                self.theme_manager.apply_to_widget(entry)
                if product.get("description"):
                    entry.insert("1.0", product["description"])
                entries[field_name] = {"widget": entry, "type": "text"}
            else:
                entry = tk.Entry(
                    field_frame,
                    font=("Microsoft YaHei UI", 11),
                    width=38
                )
                entry.pack(fill=tk.X)
                self.theme_manager.apply_to_widget(entry)
                
                if field_name == "name" and product.get("name"):
                    entry.insert(0, product["name"])
                elif field_name == "barcode" and product.get("barcode"):
                    entry.insert(0, product["barcode"])
                elif field_name == "price":
                    entry.insert(0, str(product["price"]))
                elif field_name == "stock":
                    entry.insert(0, str(product["stock"]))
                    
                entries[field_name] = {"widget": entry}
        
        button_frame = tk.Frame(form_frame, bg=self.theme["bg"])
        button_frame.pack(pady=15)
        
        def do_edit():
            try:
                name = entries["name"]["widget"].get().strip()
                if not name:
                    messagebox.showerror("输入错误", "商品名称不能为空！", parent=dialog)
                    entries["name"]["widget"].focus_set()
                    return
                
                if len(name) < 1 or len(name) > 50:
                    messagebox.showerror("输入错误", "商品名称长度必须在1-50个字符之间！", parent=dialog)
                    entries["name"]["widget"].focus_set()
                    return
                
                try:
                    price_text = entries["price"]["widget"].get().strip()
                    if not price_text:
                        messagebox.showerror("输入错误", "单价不能为空！", parent=dialog)
                        entries["price"]["widget"].focus_set()
                        return
                    price = float(price_text)
                    if price < 0:
                        messagebox.showerror("输入错误", "单价不能为负数！", parent=dialog)
                        entries["price"]["widget"].focus_set()
                        return
                    if price > 999999.99:
                        messagebox.showerror("输入错误", "单价超出最大限制！", parent=dialog)
                        entries["price"]["widget"].focus_set()
                        return
                except ValueError:
                    messagebox.showerror("输入错误", "请输入有效的单价（数字格式）！", parent=dialog)
                    entries["price"]["widget"].focus_set()
                    return
                
                barcode = entries["barcode"]["widget"].get().strip()
                if not barcode:
                    barcode = None
                elif len(barcode) > 50:
                    messagebox.showerror("输入错误", "条码长度不能超过50个字符！", parent=dialog)
                    entries["barcode"]["widget"].focus_set()
                    return
                
                category_name = entries["category"]["var"].get()
                category_id = entries["category"]["map"].get(category_name)
                
                try:
                    stock_text = entries["stock"]["widget"].get().strip()
                    if not stock_text:
                        stock = 0
                    else:
                        stock = int(stock_text)
                    if stock < 0:
                        messagebox.showerror("输入错误", "库存不能为负数！", parent=dialog)
                        entries["stock"]["widget"].focus_set()
                        return
                    if stock > 999999:
                        messagebox.showerror("输入错误", "库存数量超出最大限制！", parent=dialog)
                        entries["stock"]["widget"].focus_set()
                        return
                except ValueError:
                    messagebox.showerror("输入错误", "请输入有效的库存数量（整数格式）！", parent=dialog)
                    entries["stock"]["widget"].focus_set()
                    return
                
                description = entries["description"]["widget"].get("1.0", tk.END).strip()
                if not description:
                    description = None
                elif len(description) > 500:
                    messagebox.showerror("输入错误", "商品描述不能超过500个字符！", parent=dialog)
                    return
                
                confirm_msg = f"""
确认更新以下商品？

商品ID：{product['id']}
商品名称：{name}
条码：{barcode or "无"}
分类：{category_name}
单价：¥{price:.2f}
库存：{stock}
描述：{description or "无"}
"""
                
                confirm = messagebox.askyesno("确认更新", confirm_msg.strip(), parent=dialog)
                if not confirm:
                    return
                
                self.db.update_product(
                    product_id=product["id"],
                    name=name,
                    price=price,
                    barcode=barcode,
                    category_id=category_id,
                    stock=stock,
                    description=description
                )
                
                messagebox.showinfo("成功", "商品更新成功！", parent=dialog)
                dialog.destroy()
                self.load_products()
                    
            except Exception as e:
                messagebox.showerror("错误", f"更新失败：{str(e)}", parent=dialog)
        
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
    
    def delete_product(self):
        product = self.get_selected_product()
        if not product:
            messagebox.showwarning("提示", "请先选择一个商品！", parent=self.parent)
            return
        
        result = messagebox.askyesno(
            "确认删除",
            f"确定要删除商品 '{product['name']}' 吗？\n\n注意：如果该商品已有销售记录，将无法删除。",
            parent=self.parent
        )
        
        if result:
            success = self.db.delete_product(product["id"])
            if success:
                messagebox.showinfo("成功", "商品已删除！", parent=self.parent)
                self.load_products()
            else:
                messagebox.showerror("错误", "删除失败！该商品可能已有销售记录，或者数据库错误。", parent=self.parent)
    
    def add_stock(self):
        product = self.get_selected_product()
        if not product:
            messagebox.showwarning("提示", "请先选择一个商品！", parent=self.parent)
            return
        
        quantity = simpledialog.askinteger(
            "进货",
            f"商品：{product['name']}\n当前库存：{product['stock']}\n\n请输入进货数量：",
            parent=self.parent,
            minvalue=1
        )
        
        if quantity:
            self.db.update_stock(product["id"], quantity)
            messagebox.showinfo("成功", f"进货成功！\n\n新增：{quantity} 件\n当前库存：{product['stock'] + quantity} 件", parent=self.parent)
            self.load_products()
