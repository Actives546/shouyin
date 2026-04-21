import tkinter as tk
from tkinter import ttk
import json
import os

class ThemeManager:
    THEMES = {
        "light": {
            "bg": "#f0f0f0",
            "fg": "#333333",
            "accent": "#4a90d9",
            "accent_fg": "#ffffff",
            "frame_bg": "#ffffff",
            "entry_bg": "#ffffff",
            "entry_fg": "#333333",
            "button_bg": "#4a90d9",
            "button_fg": "#ffffff",
            "button_active": "#357abd",
            "success": "#4caf50",
            "warning": "#ff9800",
            "danger": "#f44336",
            "border": "#cccccc",
            "sidebar_bg": "#e0e0e0",
            "sidebar_fg": "#333333",
            "header_bg": "#4a90d9",
            "header_fg": "#ffffff"
        },
        "dark": {
            "bg": "#1e1e1e",
            "fg": "#e0e0e0",
            "accent": "#569cd6",
            "accent_fg": "#ffffff",
            "frame_bg": "#252526",
            "entry_bg": "#3c3c3c",
            "entry_fg": "#e0e0e0",
            "button_bg": "#569cd6",
            "button_fg": "#ffffff",
            "button_active": "#4186c0",
            "success": "#4ec9b0",
            "warning": "#dcdcaa",
            "danger": "#f48771",
            "border": "#3c3c3c",
            "sidebar_bg": "#2d2d2d",
            "sidebar_fg": "#e0e0e0",
            "header_bg": "#0e639c",
            "header_fg": "#ffffff"
        }
    }
    
    def __init__(self):
        self.current_theme = self.load_theme()
        self.theme = self.THEMES[self.current_theme]
    
    def load_theme(self):
        config_file = "theme_config.json"
        if os.path.exists(config_file):
            try:
                with open(config_file, "r") as f:
                    data = json.load(f)
                    return data.get("theme", "dark")
            except:
                pass
        return "dark"
    
    def save_theme(self, theme_name):
        config_file = "theme_config.json"
        try:
            with open(config_file, "w") as f:
                json.dump({"theme": theme_name}, f)
        except:
            pass
    
    def get_theme(self):
        return self.theme
    
    def set_theme(self, theme_name):
        if theme_name in self.THEMES:
            self.current_theme = theme_name
            self.theme = self.THEMES[theme_name]
            self.save_theme(theme_name)
            return True
        return False
    
    def apply_to_widget(self, widget, widget_type=None):
        theme = self.theme
        
        if isinstance(widget, tk.Tk) or isinstance(widget, tk.Toplevel):
            widget.configure(bg=theme["bg"])
        elif isinstance(widget, tk.Frame):
            widget.configure(bg=theme["bg"])
        elif isinstance(widget, tk.LabelFrame):
            widget.configure(bg=theme["bg"], fg=theme["fg"])
        elif isinstance(widget, tk.Label):
            widget.configure(bg=theme["bg"], fg=theme["fg"])
        elif isinstance(widget, tk.Button):
            widget.configure(
                bg=theme["button_bg"],
                fg=theme["button_fg"],
                activebackground=theme["button_active"],
                activeforeground=theme["button_fg"],
                relief="flat",
                padx=10,
                pady=5
            )
        elif isinstance(widget, tk.Entry):
            widget.configure(
                bg=theme["entry_bg"],
                fg=theme["entry_fg"],
                insertbackground=theme["fg"],
                relief="flat",
                highlightbackground=theme["border"],
                highlightcolor=theme["accent"]
            )
        elif isinstance(widget, tk.Text):
            widget.configure(
                bg=theme["entry_bg"],
                fg=theme["entry_fg"],
                insertbackground=theme["fg"],
                relief="flat"
            )
        elif isinstance(widget, ttk.Treeview):
            style = ttk.Style()
            style.theme_use('clam')
            style.configure(
                "Treeview",
                background=theme["entry_bg"],
                foreground=theme["entry_fg"],
                fieldbackground=theme["entry_bg"],
                borderwidth=0
            )
            style.configure(
                "Treeview.Heading",
                background=theme["accent"],
                foreground=theme["accent_fg"],
                relief="flat"
            )
            style.map(
                "Treeview",
                background=[("selected", theme["accent"])],
                foreground=[("selected", theme["accent_fg"])]
            )
        elif isinstance(widget, tk.Listbox):
            widget.configure(
                bg=theme["entry_bg"],
                fg=theme["entry_fg"],
                selectbackground=theme["accent"],
                selectforeground=theme["accent_fg"],
                relief="flat"
            )
        elif isinstance(widget, tk.Combobox):
            style = ttk.Style()
            style.configure(
                "TCombobox",
                fieldbackground=theme["entry_bg"],
                background=theme["entry_bg"],
                foreground=theme["entry_fg"]
            )
    
    def create_style(self):
        theme = self.theme
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure(
            "TButton",
            background=theme["button_bg"],
            foreground=theme["button_fg"],
            padding=(10, 5),
            relief="flat"
        )
        style.map(
            "TButton",
            background=[("active", theme["button_active"])],
            foreground=[("active", theme["button_fg"])]
        )
        
        style.configure(
            "TLabel",
            background=theme["bg"],
            foreground=theme["fg"]
        )
        
        style.configure(
            "TFrame",
            background=theme["bg"]
        )
        
        style.configure(
            "TEntry",
            fieldbackground=theme["entry_bg"],
            foreground=theme["entry_fg"],
            borderwidth=0
        )
        
        return style
