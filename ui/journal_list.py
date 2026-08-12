import customtkinter as ctk
from sqlalchemy.orm import selectinload

from core.database import SessionLocal
from core.models import Trade
from core.export import export_trades
from .trade_detail import TradeDetailWindow
from tkinter import messagebox


class JournalListFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # عنوان
        ctk.CTkLabel(
            self, text="Journal List",
            font=ctk.CTkFont(size=24, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        # نوار فیلتر
        toolbar = ctk.CTkFrame(self)
        toolbar.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")

        self.search_entry = ctk.CTkEntry(toolbar, placeholder_text="Search symbol / notes / tags...", width=200)
        self.search_entry.pack(side="left", padx=10, pady=10)

        self.dir_filter = ctk.CTkComboBox(toolbar, values=["All", "Buy", "Sell"], width=100)
        self.dir_filter.set("All")
        self.dir_filter.pack(side="left", padx=8)

        self.bias_filter = ctk.CTkComboBox(toolbar, values=["All", "Bullish", "Bearish", "Range", "No Bias"], width=120)
        self.bias_filter.set("All")
        self.bias_filter.pack(side="left", padx=8)

        self.result_filter = ctk.CTkComboBox(toolbar, values=["All", "Win", "Loss", "Breakeven"], width=110)
        self.result_filter.set("All")
        self.result_filter.pack(side="left", padx=8)

        ctk.CTkButton(toolbar, text="Search", command=self.do_search).pack(side="left", padx=8)

        # دکمه‌های Export در سمت راست
        ctk.CTkButton(toolbar, text="Export CSV", fg_color="#147A2F", command=lambda: self.do_export("csv")).pack(side="right", padx=8)
        ctk.CTkButton(toolbar, text="Export Excel", fg_color="#147A2F", command=lambda: self.do_export("excel")).pack(side="right", padx=8)

        # هدر جدول
        header = ctk.CTkFrame(self)
        header.grid(row=2, column=0, padx=20, sticky="ew")

        columns = ["ID", "Date", "Symbol", "Dir", "Bias", "R", "PnL", "Tags"]
        for i, col in enumerate(columns):
            ctk.CTkLabel(header, text=col, font=ctk.CTkFont(weight="bold"), width=90).grid(
                row=0, column=i, padx=4, pady=6
            )

        # بدنه جدول (اسکرول‌پذیر)
        self.body = ctk.CTkScrollableFrame(self)
        self.body.grid(row=3, column=0, padx=20, pady=(0, 10), sticky="nsew")
        self.body.grid_columnconfigure(tuple(range(len(columns))), weight=1)

        # نوار وضعیت
        status = ctk.CTkFrame(self)
        status.grid(row=4, column=0, padx=20, pady=(0, 15), sticky="ew")
        self.status_label = ctk.CTkLabel(status, text="")
        self.status_label.pack(side="left", padx=10)
        ctk.CTkButton(status, text="Refresh", command=self.load).pack(side="right", padx=10)

        self.load()

    # ---- فیلترها ----
    def do_search(self):
        self.load()

    # ---- دریافت داده‌های فیلترشده ----
    def get_filtered_trades(self):
        session = SessionLocal()
        trades = (session.query(Trade).options(selectinload(Trade.tags)).order_by(Trade.id.desc()).all())
        session.close()

        direction = self.dir_filter.get()
        bias = self.bias_filter.get()
        result = self.result_filter.get()
        term = self.search_entry.get().strip().lower()

        filtered = []
        for t in trades:
            if direction != "All" and t.direction != direction:
                continue
            if bias != "All" and t.bias_htf != bias:
                continue
            if result == "Win" and t.result_r <= 0:
                continue
            if result == "Loss" and t.result_r >= 0:
                continue
            if result == "Breakeven" and abs(t.result_r) > 0.05:
                continue

            if term:
                text = (
                    f"{t.symbol} {t.reason_entered} {t.reason_not_entered} "
                    f"{t.notes} {' '.join(tag.name for tag in t.tags)}"
                ).lower()
                if term not in text:
                    continue

            filtered.append(t)

        session.close()
        return filtered

    # ---- بارگذاری جدول ----
    def load(self):
        for child in self.body.winfo_children():
            child.destroy()

        filtered = self.get_filtered_trades()

        for t in filtered:
            tags = ", ".join(tag.name for tag in t.tags)
            row = ctk.CTkFrame(self.body, fg_color="transparent")
            row.pack(fill="x", pady=2)

            values = [
                str(t.id),
                t.traded_at.strftime("%Y-%m-%d") if t.traded_at else "-",
                t.symbol or "-",
                t.direction or "-",
                t.bias_htf or "-",
                f"{t.result_r:.2f}",
                f"{t.result_pnl:.2f}",
                tags or "-",
            ]

            for i, val in enumerate(values):
                lbl = ctk.CTkLabel(row, text=val, width=90, cursor="hand2")
                lbl.grid(row=0, column=i, padx=4, pady=4)
                # کلیک برای باز کردن جزئیات
                lbl.bind("<Button-1>", lambda e, tid=t.id: self.open_detail(tid))

            # کلیک روی خود ردیف
            row.bind("<Button-1>", lambda e, tid=t.id: self.open_detail(tid))

        self.status_label.configure(text=f"{len(filtered)} trade(s) shown")

    # ---- باز کردن جزئیات ----
    def open_detail(self, trade_id):
        TradeDetailWindow(self, trade_id)

    # ---- خروجی گرفتن ----
    def do_export(self, fmt):
        try:
            trades = self.get_filtered_trades()
            data = [
                {
                    "ID": t.id,
                    "Created": t.traded_at.strftime("%Y-%m-%d %H:%M") if t.traded_at else "",
                    "Symbol": t.symbol,
                    "Direction": t.direction,
                    "Session": t.session,
                    "Bias HTF": t.bias_htf,
                    "Entry": t.entry_price,
                    "Stop Loss": t.sl_price,
                    "Take Profit": t.tp_price,
                    "Exit Price": t.exit_price,
                    "Risk Amount": t.risk_amount,
                    "Result R": t.result_r,
                    "PnL": t.result_pnl,
                    "Reason Entered": t.reason_entered,
                    "Reason Not Entered": t.reason_not_entered,
                    "Emotional State": t.emotional_state,
                    "Notes": t.notes,
                    "Tags": ", ".join(tag.name for tag in t.tags),
                }
                for t in trades
            ]
            path = export_trades(data, "./data/exports", fmt=fmt)
            messagebox.showinfo("Export Successful", f"Saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))
