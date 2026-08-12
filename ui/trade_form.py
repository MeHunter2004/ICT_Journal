from datetime import datetime
from pathlib import Path
import shutil

import customtkinter as ctk
from tkinter import filedialog, messagebox

from core.database import SessionLocal
from core.models import Trade, Tag, Screenshot
from core.calculations import calc_r, calc_rr
from .widgets import labeled_entry, labeled_combo, section_title


SCREENSHOT_DIR = Path(__file__).resolve().parent.parent / "data" / "screenshots"
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


class TradeFormFrame(ctk.CTkScrollableFrame):
    def __init__(self, parent, on_saved=None):
        super().__init__(parent)
        self.on_saved = on_saved
        self.screenshot_paths = {"bias": "", "structure": "", "entry": ""}
        self._build()

    def _build(self):
        section_title(self, "New Trade").pack(anchor="w", padx=10, pady=(10, 15))

        self.f_symbol, self.e_symbol = labeled_entry(self, "Symbol")
        self.f_symbol.pack(fill="x", padx=10, pady=6)

        self.f_dir, self.cb_dir = labeled_combo(self, "Direction", ["Buy", "Sell"])
        self.f_dir.pack(fill="x", padx=10, pady=6)

        self.f_bias, self.cb_bias = labeled_combo(
            self,
            "HTF Bias",
            ["Bullish", "Bearish", "Range", "No Bias"]
        )
        self.f_bias.pack(fill="x", padx=10, pady=6)

        self.f_session, self.e_session = labeled_entry(self, "Session")
        self.f_session.pack(fill="x", padx=10, pady=6)

        self.f_entry, self.e_entry = labeled_entry(self, "Entry Price")
        self.f_entry.pack(fill="x", padx=10, pady=6)

        self.f_sl, self.e_sl = labeled_entry(self, "Stop Loss")
        self.f_sl.pack(fill="x", padx=10, pady=6)

        self.f_tp, self.e_tp = labeled_entry(self, "Take Profit")
        self.f_tp.pack(fill="x", padx=10, pady=6)

        self.f_exit, self.e_exit = labeled_entry(self, "Exit Price")
        self.f_exit.pack(fill="x", padx=10, pady=6)

        self.f_risk, self.e_risk = labeled_entry(self, "Risk Amount")
        self.f_risk.pack(fill="x", padx=10, pady=6)

        section_title(self, "ICT Checklist").pack(anchor="w", padx=10, pady=(20, 10))
        self.vars = {}

        items = [
            ("checklist_bias_smt", "Bias / SMT"),
            ("checklist_discount", "Discount"),
            ("checklist_premium", "Premium"),
            ("checklist_smt", "SMT"),
            ("checklist_smr", "SMR"),
            ("checklist_smm", "SMM"),
            ("checklist_fvg", "FVG"),
            ("checklist_ob", "Order Block"),
            ("checklist_entry_zone", "Proper Entry Zone"),
            ("checklist_risk_ok", "Risk Accepted"),
            ("checklist_sl_logical", "Logical Stop Loss"),
            ("checklist_exit_plan", "Exit As Planned"),
            ("checklist_no_fomo", "No FOMO"),
            ("checklist_rules_followed", "Rules Followed"),
        ]

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=10)

        for i, (key, label) in enumerate(items):
            v = ctk.BooleanVar(value=False)
            self.vars[key] = v
            cb = ctk.CTkCheckBox(grid, text=label, variable=v)
            cb.grid(row=i // 2, column=i % 2, sticky="w", padx=10, pady=6)

        section_title(self, "Tags").pack(anchor="w", padx=10, pady=(20, 10))
        self.f_tag, self.e_tag = labeled_entry(self, "Tags (comma separated)", "London, FVG, News")
        self.f_tag.pack(fill="x", padx=10, pady=6)

        section_title(self, "Notes").pack(anchor="w", padx=10, pady=(20, 10))

        self.reason_enter = ctk.CTkTextbox(self, height=90)
        self.reason_enter.pack(fill="x", padx=10, pady=6)
        self.reason_enter.insert("1.0", "Reason entered...")

        self.reason_not = ctk.CTkTextbox(self, height=90)
        self.reason_not.pack(fill="x", padx=10, pady=6)
        self.reason_not.insert("1.0", "Reason not entered...")

        self.emotion = ctk.CTkTextbox(self, height=90)
        self.emotion.pack(fill="x", padx=10, pady=6)
        self.emotion.insert("1.0", "Emotional state...")

        self.notes = ctk.CTkTextbox(self, height=110)
        self.notes.pack(fill="x", padx=10, pady=6)
        self.notes.insert("1.0", "General notes...")

        section_title(self, "Screenshots").pack(anchor="w", padx=10, pady=(20, 10))
        self.ss_labels = {}

        for kind, text in [("bias", "Bias"), ("structure", "Structure"), ("entry", "Entry")]:
            row = ctk.CTkFrame(self)
            row.pack(fill="x", padx=10, pady=4)

            lbl = ctk.CTkLabel(row, text=f"{text}: None")
            lbl.pack(side="left", padx=10)

            ctk.CTkButton(
                row,
                text="Choose",
                width=100,
                command=lambda k=kind, l=lbl: self.pick_image(k, l)
            ).pack(side="right", padx=10)

            self.ss_labels[kind] = lbl

        self.out = ctk.CTkLabel(self, text="")
        self.out.pack(anchor="w", padx=10, pady=10)

        ctk.CTkButton(self, text="Save Trade", command=self.save_trade).pack(padx=10, pady=20)

    def pick_image(self, kind, label):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")]
        )
        if path:
            self.screenshot_paths[kind] = path
            label.configure(text=f"{kind.title()}: selected")

    def save_trade(self):
        session = SessionLocal()
        try:
            entry = float(self.e_entry.get() or 0)
            sl = float(self.e_sl.get() or 0)
            tp = float(self.e_tp.get() or 0)
            exit_price = float(self.e_exit.get() or 0)
            risk_amount = float(self.e_risk.get() or 0)

            pnl, r = calc_r(self.cb_dir.get(), entry, sl, exit_price, risk_amount)
            rr = calc_rr(entry, sl, tp)

            trade = Trade(
                traded_at=datetime.utcnow(),
                symbol=self.e_symbol.get(),
                direction=self.cb_dir.get(),
                session=self.e_session.get(),
                bias_htf=self.cb_bias.get(),
                entry_price=entry,
                sl_price=sl,
                tp_price=tp,
                exit_price=exit_price,
                risk_amount=risk_amount,
                result_pnl=pnl,
                result_r=r,
                reason_entered=self.reason_enter.get("1.0", "end").strip(),
                reason_not_entered=self.reason_not.get("1.0", "end").strip(),
                emotional_state=self.emotion.get("1.0", "end").strip(),
                notes=self.notes.get("1.0", "end").strip(),
            )

            for k, v in self.vars.items():
                setattr(trade, k, bool(v.get()))

            session.add(trade)
            session.flush()

            tag_names = [t.strip() for t in self.e_tag.get().split(",") if t.strip()]
            for name in tag_names:
                tag = session.query(Tag).filter_by(name=name).first()
                if not tag:
                    tag = Tag(name=name)
                    session.add(tag)
                    session.flush()
                trade.tags.append(tag)

            for kind, src in self.screenshot_paths.items():
                if src:
                    ext = Path(src).suffix
                    dst = SCREENSHOT_DIR / f"trade_{trade.id}_{kind}{ext}"
                    shutil.copy2(src, dst)
                    session.add(
                        Screenshot(
                            trade_id=trade.id,
                            kind=kind,
                            file_path=str(dst)
                        )
                    )

            session.commit()

            self.out.configure(text=f"Saved. RR={rr}, Result R={r}, PnL={pnl}")
            messagebox.showinfo("Saved", "Trade saved successfully.")

            if self.on_saved:
                self.on_saved()

        except Exception as e:
            session.rollback()
            messagebox.showerror("Error", str(e))
        finally:
            session.close()
