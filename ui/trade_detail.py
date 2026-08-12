from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageTk
from sqlalchemy.orm import selectinload

from core.database import SessionLocal
from core.models import Trade, Tag

# برچسب‌های فارسی و انگلیسی برای چک‌لیست
CHECKLIST_LABELS = {
    "checklist_bias_smt": "Bias / SMT",
    "checklist_discount": "Discount",
    "checklist_premium": "Premium",
    "checklist_smt": "SMT",
    "checklist_smr": "SMR",
    "checklist_smm": "SMM",
    "checklist_fvg": "FVG",
    "checklist_ob": "Order Block",
    "checklist_entry_zone": "Proper Entry Zone",
    "checklist_risk_ok": "Risk Accepted",
    "checklist_sl_logical": "Logical Stop Loss",
    "checklist_exit_plan": "Exit As Planned",
    "checklist_no_fomo": "No FOMO",
    "checklist_rules_followed": "Rules Followed",
}


class TradeDetailWindow(ctk.CTkToplevel):
    def __init__(self, parent, trade_id):
        super().__init__(parent)
        self.title("Trade Detail")
        self.geometry("900x700")
        self.trade_id = trade_id
        self.grab_set()

        session = SessionLocal()
        trade = (session.query(Trade).options(selectinload(Trade.tags),selectinload(Trade.screenshots),).filter_by(id=trade_id).first())
        session.close()

        if trade is None:
            ctk.CTkLabel(self, text="Trade not found.").pack(padx=40, pady=40)
            return

        self._build(trade)

    def _build(self, trade):
        self.trade = trade

        # اسکرول برای کل جزئیات
        container = ctk.CTkScrollableFrame(self, width=860, height=660)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(
            container,
            text=f"Trade #{trade.id}",
            font=ctk.CTkFont(size=26, weight="bold"),
        ).pack(anchor="w", padx=10, pady=(8, 12))

        # --- اطلاعات پایه ---
        ctk.CTkLabel(container, text="Base Info", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(6, 4))

        info = [
            ("Symbol", trade.symbol or "-"),
            ("Direction", trade.direction or "-"),
            ("HTF Bias", trade.bias_htf or "-"),
            ("Session", trade.session or "-"),
            ("Entry", trade.entry_price),
            ("Stop Loss", trade.sl_price),
            ("Take Profit", trade.tp_price),
            ("Exit Price", trade.exit_price),
            ("Result (R)", trade.result_r),
            ("PnL", trade.result_pnl),
            ("Risk Amount", trade.risk_amount),
        ]
        info_frame = ctk.CTkFrame(container)
        info_frame.pack(fill="x", padx=10, pady=4)
        for i, (k, v) in enumerate(info):
            ctk.CTkLabel(info_frame, text=f"{k}:", font=ctk.CTkFont(weight="bold"), width=110, anchor="w").grid(
                row=i, column=0, padx=8, pady=3, sticky="w"
            )
            ctk.CTkLabel(info_frame, text=str(v), width=200, anchor="w").grid(
                row=i, column=1, padx=8, pady=3, sticky="w"
            )

        # --- چک‌لیست ---
        ctk.CTkLabel(container, text="ICT Checklist", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(12, 4))
        checklist_frame = ctk.CTkFrame(container)
        checklist_frame.pack(fill="x", padx=10, pady=4)
        for i, (key, label) in enumerate(CHECKLIST_LABELS.items()):
            val = getattr(trade, key, False)
            state = "✔" if val else "✘"
            ctk.CTkLabel(checklist_frame, text=f"{state}  {label}", anchor="w").grid(
                row=i // 2, column=i % 2, padx=20, pady=4, sticky="w"
            )

        # --- تگ‌ها ---
        tags = ", ".join(tag.name for tag in trade.tags) or "-"
        ctk.CTkLabel(container, text="Tags", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(12, 4))
        ctk.CTkLabel(container, text=tags, anchor="w", justify="left").pack(anchor="w", padx=10)

        # --- دلایل و یادداشت‌ها ---
        ctk.CTkLabel(container, text="Reason Entered", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(12, 4))
        ctk.CTkLabel(container, text=trade.reason_entered or "-", anchor="w", justify="left", wraplength=800).pack(anchor="w", padx=10)

        ctk.CTkLabel(container, text="Reason Not Entered", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(12, 4))
        ctk.CTkLabel(container, text=trade.reason_not_entered or "-", anchor="w", justify="left", wraplength=800).pack(anchor="w", padx=10)

        ctk.CTkLabel(container, text="Emotional State", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(12, 4))
        ctk.CTkLabel(container, text=trade.emotional_state or "-", anchor="w", justify="left", wraplength=800).pack(anchor="w", padx=10)

        ctk.CTkLabel(container, text="Notes", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(12, 4))
        ctk.CTkLabel(container, text=trade.notes or "-", anchor="w", justify="left", wraplength=800).pack(anchor="w", padx=10)

        # --- اسکرین‌شات‌ها ---
        if trade.screenshots:
            ctk.CTkLabel(container, text="Screenshots", font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=10, pady=(12, 8))
            for shot in trade.screenshots:
                path = Path(shot.file_path)
                if path.exists():
                    try:
                        img = Image.open(path)
                        img.thumbnail((400, 300))
                        photo = ImageTk.PhotoImage(img)
                        lbl = ctk.CTkLabel(container, text=f"  {shot.kind.title()}", compound="left", image=photo)
                        lbl.image = photo  # نگه‌داشتن مرجع
                        lbl.pack(anchor="w", padx=10, pady=6)
                        ctk.CTkLabel(container, text=f"  {shot.kind} screenshot", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=14)
                    except Exception:
                        ctk.CTkLabel(container, text=f"{shot.kind}: could not load image").pack(anchor="w", padx=10)
                else:
                    ctk.CTkLabel(container, text=f"{shot.kind}: file not found").pack(anchor="w", padx=10)
        else:
            ctk.CTkLabel(container, text="No screenshots attached.", anchor="w").pack(anchor="w", padx=10, pady=8)

        # --- دکمه بستن ---
        ctk.CTkButton(self, text="Close", command=self.destroy).pack(pady=12)
