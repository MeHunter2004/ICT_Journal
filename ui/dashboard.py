import customtkinter as ctk

from core.database import SessionLocal
from core.models import Trade


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)

        ctk.CTkLabel(
            self,
            text="Dashboard",
            font=ctk.CTkFont(size=26, weight="bold")
        ).grid(row=0, column=0, columnspan=3, padx=20, pady=(20, 20), sticky="w")

        session = SessionLocal()
        trades = session.query(Trade).all()
        session.close()

        total = len(trades)
        wins = sum(1 for t in trades if t.result_r > 0)
        winrate = round((wins / total) * 100, 1) if total else 0
        net_r = round(sum(t.result_r for t in trades), 2)

        stats = {
            "Total Trades": total,
            "Win Rate": f"{winrate}%",
            "Net R": net_r,
        }

        for i, (label, value) in enumerate(stats.items()):
            card = ctk.CTkFrame(self, corner_radius=12)
            card.grid(row=1, column=i, padx=10, pady=10, sticky="nsew")

            ctk.CTkLabel(
                card,
                text=label,
                font=ctk.CTkFont(size=14)
            ).pack(pady=(12, 2))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=ctk.CTkFont(size=26, weight="bold")
            ).pack(pady=(0, 12))

        self.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            self,
            text="Analytics and charts will be added in the next phase."
        ).grid(row=2, column=0, columnspan=3, padx=20, pady=20, sticky="w")
