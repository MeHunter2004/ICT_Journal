import customtkinter as ctk
from .dashboard import DashboardFrame
from .trade_form import TradeFormFrame
from .journal_list import JournalListFrame

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ICT Trading Journal - Hunter Edition")
        self.geometry("1400x900")
        
        # پیش‌فرض دارک
        self.theme_dark = True
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # تقسیم‌بندی اصلی پنجره
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # سایدبار سمت چپ
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1)

        # المان‌های سایدبار
        title_lbl = ctk.CTkLabel(self.sidebar, text="Hunter Journal", font=ctk.CTkFont(size=22, weight="bold"))
        title_lbl.grid(row=0, column=0, padx=20, pady=(20, 20))

        btn_dashboard = ctk.CTkButton(self.sidebar, text="Dashboard", command=self.show_dashboard)
        btn_dashboard.grid(row=1, column=0, padx=20, pady=8, sticky="ew")

        btn_new_trade = ctk.CTkButton(self.sidebar, text="New Trade", command=self.show_trade_form)
        btn_new_trade.grid(row=2, column=0, padx=20, pady=8, sticky="ew")

        btn_list = ctk.CTkButton(self.sidebar, text="Journal List", command=self.show_journal_list)
        btn_list.grid(row=3, column=0, padx=20, pady=8, sticky="ew")

        btn_theme = ctk.CTkButton(self.sidebar, text="Toggle Theme", command=self.toggle_theme)
        btn_theme.grid(row=4, column=0, padx=20, pady=8, sticky="ew")

        # فریم اصلی محتوا
        self.content = ctk.CTkFrame(self, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.current = None

        # بارگذاری مستقیم داشبورد
        self.show_dashboard()

    def clear(self):
        if self.current is not None:
            self.current.destroy()
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear()
        self.current = DashboardFrame(self.content)
        self.current.pack(fill="both", expand=True)

    def show_trade_form(self):
        self.clear()
        self.current = TradeFormFrame(self.content, on_saved=self.show_journal_list)
        self.current.pack(fill="both", expand=True)

    def show_journal_list(self):
        self.clear()
        self.current = JournalListFrame(self.content)
        self.current.pack(fill="both", expand=True)

    def toggle_theme(self):
        self.theme_dark = not self.theme_dark
        ctk.set_appearance_mode("Dark" if self.theme_dark else "Light")
