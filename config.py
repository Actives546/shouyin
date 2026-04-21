import os

class Config:
    APP_NAME = "收银小工具"
    APP_VERSION = "1.0.0"
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(BASE_DIR, "pos.db")
    EXPORT_DIR = os.path.join(BASE_DIR, "exports")
    
    DEFAULT_THEME = "dark"
    
    PERMISSIONS = {
        "cashier": [
            "view_products",
            "make_sale",
            "view_own_sales",
            "change_password"
        ],
        "admin": [
            "view_products",
            "manage_products",
            "manage_categories",
            "manage_employees",
            "make_sale",
            "view_all_sales",
            "export_sales",
            "shift_management",
            "change_password"
        ]
    }
    
    DEFAULT_ADMIN = {
        "username": "admin",
        "password": "admin123",
        "name": "系统管理员",
        "role": "admin"
    }
    
    @classmethod
    def ensure_export_dir(cls):
        if not os.path.exists(cls.EXPORT_DIR):
            os.makedirs(cls.EXPORT_DIR)
