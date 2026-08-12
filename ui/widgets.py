import customtkinter as ctk


def labeled_entry(parent, label, placeholder=""):
    """Entry با لیبل اختصاصی"""
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    lbl = ctk.CTkLabel(frame, text=label)
    lbl.pack(anchor="w", pady=(0, 4))
    ent = ctk.CTkEntry(frame, placeholder_text=placeholder)
    ent.pack(fill="x")
    return frame, ent


def labeled_combo(parent, label, values):
    """ComboBox با لیبل اختصاصی"""
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    lbl = ctk.CTkLabel(frame, text=label)
    lbl.pack(anchor="w", pady=(0, 4))
    cb = ctk.CTkComboBox(frame, values=values)
    cb.set(values[0] if values else "")
    cb.pack(fill="x")
    return frame, cb


def section_title(parent, text):
    """عنوان بخش"""
    return ctk.CTkLabel(parent, text=text, font=ctk.CTkFont(size=18, weight="bold"))
