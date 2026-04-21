import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from decimal import Decimal

class POSWindow:
    def __init__(self, parent, current_user, current_shift, theme_manager, db):
        self.parent = parent
        self.current_user = current_user
        self.current_shift = current_shift
        self.theme_manager = theme_manager
        self.theme = theme_manager.get_theme()
        self.db = db
        
        self.cart = []
        self.total_amount = 0.0
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.parent, bg=self.theme["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(main_frame, bg=self.theme["bg"])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        search_frame = tk.Frame(left_frame, bg=self.theme["bg"])
        search_frame.pack(fill=tk.X, pady=5)
        
        search_label = tk.Label(
            search_frame,
            text="搜索商品（条码/名称）：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        search_label.pack(side=tk.LEFT, padx=5)
        
        self.search_entry = tk.Entry(
            search_frame,
            font=("Microsoft YaHei UI", 12),
            width=30
        )
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.theme_manager.apply_to_widget(self.search_entry)
        self.search_entry.bind("<Return>", lambda e: self.add_to_cart_by_search())
        
        search_button = tk.Button(
            search_frame,
            text="搜索",
            font=("Microsoft YaHei UI", 10),
            command=self.search_products
        )
        search_button.pack(side=tk.LEFT, padx=5)
        self.theme_manager.apply_to_widget(search_button)
        
        category_frame = tk.Frame(left_frame, bg=self.theme["bg"])
        category_frame.pack(fill=tk.X, pady=5)
        
        category_label = tk.Label(
            category_frame,
            text="商品分类：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        category_label.pack(side=tk.LEFT, padx=5)
        
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(
            category_frame,
            textvariable=self.category_var,
            font=("Microsoft YaHei UI", 10),
            state="readonly",
            width=20
        )
        self.category_combo.pack(side=tk.LEFT, padx=5)
        self.category_combo.bind("<<ComboboxSelected>>", lambda e: self.filter_by_category())
        
        products_frame = tk.Frame(left_frame, bg=self.theme["bg"])
        products_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        columns = ("id", "name", "barcode", "category", "price", "stock")
        self.products_tree = ttk.Treeview(
            products_frame,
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
        
        self.products_tree.column("id", width=50, anchor=tk.CENTER)
        self.products_tree.column("name", width=200, anchor=tk.W)
        self.products_tree.column("barcode", width=120, anchor=tk.CENTER)
        self.products_tree.column("category", width=100, anchor=tk.CENTER)
        self.products_tree.column("price", width=80, anchor=tk.E)
        self.products_tree.column("stock", width=60, anchor=tk.CENTER)
        
        scrollbar_y = ttk.Scrollbar(products_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.products_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.theme_manager.apply_to_widget(self.products_tree)
        self.products_tree.bind("<Double-1>", lambda e: self.add_to_cart())
        
        add_button = tk.Button(
            left_frame,
            text="添加选中商品到购物车",
            font=("Microsoft YaHei UI", 11, "bold"),
            command=self.add_to_cart
        )
        add_button.pack(fill=tk.X, pady=5)
        self.theme_manager.apply_to_widget(add_button)
        
        right_frame = tk.Frame(main_frame, bg=self.theme["bg"], width=400)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=5)
        right_frame.pack_propagate(False)
        
        cart_label = tk.Label(
            right_frame,
            text="🛒 购物车",
            font=("Microsoft YaHei UI", 16, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["accent"]
        )
        cart_label.pack(pady=10)
        
        cart_frame = tk.Frame(right_frame, bg=self.theme["bg"])
        cart_frame.pack(fill=tk.BOTH, expand=True)
        
        cart_columns = ("name", "quantity", "price", "subtotal")
        self.cart_tree = ttk.Treeview(
            cart_frame,
            columns=cart_columns,
            show="headings",
            selectmode="browse",
            height=10
        )
        
        self.cart_tree.heading("name", text="商品名称")
        self.cart_tree.heading("quantity", text="数量")
        self.cart_tree.heading("price", text="单价")
        self.cart_tree.heading("subtotal", text="小计")
        
        self.cart_tree.column("name", width=150, anchor=tk.W)
        self.cart_tree.column("quantity", width=50, anchor=tk.CENTER)
        self.cart_tree.column("price", width=70, anchor=tk.E)
        self.cart_tree.column("subtotal", width=80, anchor=tk.E)
        
        cart_scroll = ttk.Scrollbar(cart_frame, orient=tk.VERTICAL, command=self.cart_tree.yview)
        self.cart_tree.configure(yscrollcommand=cart_scroll.set)
        
        self.cart_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cart_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.theme_manager.apply_to_widget(self.cart_tree)
        self.cart_tree.bind("<Double-1>", lambda e: self.remove_from_cart())
        
        total_frame = tk.Frame(right_frame, bg=self.theme["frame_bg"], relief="solid", bd=1)
        total_frame.pack(fill=tk.X, pady=10)
        
        self.total_label = tk.Label(
            total_frame,
            text="总计：¥0.00",
            font=("Microsoft YaHei UI", 20, "bold"),
            bg=self.theme["frame_bg"],
            fg=self.theme["accent"]
        )
        self.total_label.pack(pady=15)
        
        action_frame = tk.Frame(right_frame, bg=self.theme["bg"])
        action_frame.pack(fill=tk.X, pady=5)
        
        remove_button = tk.Button(
            action_frame,
            text="移除选中",
            font=("Microsoft YaHei UI", 10),
            command=self.remove_from_cart
        )
        remove_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        self.theme_manager.apply_to_widget(remove_button)
        
        clear_button = tk.Button(
            action_frame,
            text="清空购物车",
            font=("Microsoft YaHei UI", 10),
            command=self.clear_cart
        )
        clear_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        self.theme_manager.apply_to_widget(clear_button)
        
        payment_frame = tk.Frame(right_frame, bg=self.theme["bg"])
        payment_frame.pack(fill=tk.X, pady=10)
        
        payment_label = tk.Label(
            payment_frame,
            text="支付方式：",
            font=("Microsoft YaHei UI", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        payment_label.pack(side=tk.LEFT, padx=5)
        
        self.payment_var = tk.StringVar(value="cash")
        payment_combo = ttk.Combobox(
            payment_frame,
            textvariable=self.payment_var,
            font=("Microsoft YaHei UI", 10),
            state="readonly",
            values=["cash", "wechat", "alipay", "card"],
            width=15
        )
        payment_combo.pack(side=tk.LEFT, padx=5)
        
        checkout_button = tk.Button(
            right_frame,
            text="💳 结算",
            font=("Microsoft YaHei UI", 16, "bold"),
            height=2,
            command=self.checkout
        )
        checkout_button.pack(fill=tk.X, pady=10)
        self.theme_manager.apply_to_widget(checkout_button)
        
        self.load_categories()
        self.load_products()
    
    def load_categories(self):
        categories = self.db.get_all_categories()
        category_names = ["全部商品"] + [cat["name"] for cat in categories]
        self.category_combo["values"] = category_names
        self.category_combo.current(0)
    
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
            stock = product["stock"] if product["stock"] >= 0 else 0
            stock_text = str(stock) if stock > 0 else "无货"
            
            self.products_tree.insert("", tk.END, values=(
                product["id"],
                product["name"],
                product["barcode"] or "",
                category_name,
                f"¥{product['price']:.2f}",
                stock_text
            ))
    
    def filter_by_category(self):
        selected = self.category_var.get()
        if selected == "全部商品":
            self.load_products()
        else:
            categories = self.db.get_all_categories()
            for cat in categories:
                if cat["name"] == selected:
                    self.load_products(cat["id"])
                    break
    
    def search_products(self):
        search_text = self.search_entry.get().strip()
        if search_text:
            self.load_products(search_text=search_text)
        else:
            self.filter_by_category()
    
    def add_to_cart_by_search(self):
        search_text = self.search_entry.get().strip()
        if not search_text:
            return
        
        product = self.db.get_product_by_barcode(search_text)
        if product:
            self.add_product_to_cart(product)
            self.search_entry.delete(0, tk.END)
        else:
            self.search_products()
    
    def add_to_cart(self):
        selected = self.products_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一个商品！", parent=self.parent)
            return
        
        item = self.products_tree.item(selected[0])
        product_id = item["values"][0]
        
        products = self.db.get_all_products()
        product = None
        for p in products:
            if p["id"] == product_id:
                product = p
                break
        
        if product:
            self.add_product_to_cart(product)
    
    def add_product_to_cart(self, product):
        if product["stock"] <= 0:
            messagebox.showwarning("库存不足", f"商品 '{product['name']}' 库存不足！", parent=self.parent)
            return
        
        for idx, item in enumerate(self.cart):
            if item["product_id"] == product["id"]:
                if item["quantity"] + 1 > product["stock"]:
                    messagebox.showwarning("库存不足", f"商品 '{product['name']}' 最多只能购买 {product['stock']} 件！", parent=self.parent)
                    return
                
                self.cart[idx]["quantity"] += 1
                self.cart[idx]["subtotal"] = self.cart[idx]["quantity"] * self.cart[idx]["price"]
                self.update_cart_display()
                return
        
        self.cart.append({
            "product_id": product["id"],
            "name": product["name"],
            "quantity": 1,
            "price": product["price"],
            "subtotal": product["price"]
        })
        
        self.update_cart_display()
    
    def remove_from_cart(self):
        selected = self.cart_tree.selection()
        if not selected:
            return
        
        item = self.cart_tree.item(selected[0])
        product_name = item["values"][0]
        
        for idx, cart_item in enumerate(self.cart):
            if cart_item["name"] == product_name:
                if cart_item["quantity"] > 1:
                    self.cart[idx]["quantity"] -= 1
                    self.cart[idx]["subtotal"] = self.cart[idx]["quantity"] * self.cart[idx]["price"]
                else:
                    del self.cart[idx]
                break
        
        self.update_cart_display()
    
    def clear_cart(self):
        if not self.cart:
            return
        
        result = messagebox.askyesno("确认清空", "确定要清空购物车吗？", parent=self.parent)
        if result:
            self.cart = []
            self.update_cart_display()
    
    def update_cart_display(self):
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        self.total_amount = 0.0
        
        for item in self.cart:
            self.cart_tree.insert("", tk.END, values=(
                item["name"],
                item["quantity"],
                f"¥{item['price']:.2f}",
                f"¥{item['subtotal']:.2f}"
            ))
            self.total_amount += item["subtotal"]
        
        self.total_label.config(text=f"总计：¥{self.total_amount:.2f}")
    
    def checkout(self):
        if not self.cart:
            messagebox.showwarning("提示", "购物车为空！", parent=self.parent)
            return
        
        if self.total_amount <= 0:
            messagebox.showwarning("提示", "金额无效！", parent=self.parent)
            return
        
        shift_id = self.current_shift["id"] if self.current_shift else None
        payment_method = self.payment_var.get()
        
        payment_names = {
            "cash": "现金",
            "wechat": "微信支付",
            "alipay": "支付宝",
            "card": "银行卡"
        }
        payment_name = payment_names.get(payment_method, payment_method)
        
        receipt_text = f"""
==============================
        {Config.APP_NAME}
==============================
时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
收银员：{self.current_user['name']}
支付方式：{payment_name}

------------------------------
"""
        
        for item in self.cart:
            receipt_text += f"{item['name']} x{item['quantity']}  ¥{item['subtotal']:.2f}\n"
        
        receipt_text += f"""
------------------------------
总计：¥{self.total_amount:.2f}
==============================
    感谢惠顾，欢迎下次光临！
==============================
"""
        
        result = messagebox.askyesno(
            "确认结算",
            f"本次消费金额：¥{self.total_amount:.2f}\n\n支付方式：{payment_name}\n\n确认结算？",
            parent=self.parent
        )
        
        if result:
            sale_id = self.db.create_sale(
                employee_id=self.current_user["id"],
                items=self.cart,
                payment_method=payment_method,
                shift_id=shift_id
            )
            
            if sale_id:
                messagebox.showinfo(
                    "结算成功",
                    f"交易成功！\n\n小票单号：{sale_id}\n\n{receipt_text}",
                    parent=self.parent
                )
                
                self.cart = []
                self.update_cart_display()
                self.load_products()
                
                if self.current_shift:
                    self.current_shift = self.db.get_shift_by_id(self.current_shift["id"])
            else:
                messagebox.showerror("错误", "结算失败，请重试！", parent=self.parent)

from config import Config
