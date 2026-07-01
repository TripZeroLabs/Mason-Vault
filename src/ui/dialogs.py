from pathlib import Path
from typing import Callable

import customtkinter as ctk
from PIL import Image

from src.config import APP_BUILD, APP_NAME, APP_VERSION, COMPANY_NAME, GITHUB_REPOSITORY
from src.ui.theme import (
    BORDER,
    BTN_HEIGHT,
    CARD_BG,
    CARD_BG_ALT,
    DANGER,
    DARK_BG,
    FIELD_BG,
    PRIMARY_BLUE,
    PRIMARY_BLUE_HOVER,
    SUCCESS,
    TEXT_FAINT,
    TEXT_LIGHT,
    TEXT_MUTED,
)


class BaseDialog(ctk.CTkToplevel):
    """Shared modal dialog styling for Mason Vault."""

    def __init__(self, master, title: str, size: str = "560x520"):
        super().__init__(master)
        self.title(title)
        self.geometry(size)
        self.resizable(False, False)
        self.configure(fg_color=DARK_BG)
        self.set_window_icon()
        self.transient(master)
        self.grab_set()
        self.center_window(size)

    def set_window_icon(self) -> None:
        icon_path = Path("assets/icons/mason-vault-icon.png")
        if not icon_path.exists():
            return
        try:
            import tkinter as tk
            self._window_icon = tk.PhotoImage(file=str(icon_path))
            self.iconphoto(False, self._window_icon)
        except Exception:
            pass

    def center_window(self, size: str) -> None:
        self.update_idletasks()
        width, height = [int(value) for value in size.split("x")]
        x = int((self.winfo_screenwidth() / 2) - (width / 2))
        y = int((self.winfo_screenheight() / 2) - (height / 2))
        self.geometry(f"{width}x{height}+{x}+{y}")


class AboutDialog(BaseDialog):
    """Scrollable About screen with project, version, and TripZero Labs information."""

    def __init__(self, master):
        super().__init__(master, f"About {APP_NAME}", "620x640")
        self.logo_path = Path("assets/icons/mason-vault-icon.png")
        self.build_ui()

    def build_ui(self) -> None:
        outer = ctk.CTkFrame(self, fg_color=CARD_BG, border_color=BORDER, border_width=1, corner_radius=22)
        outer.pack(fill="both", expand=True, padx=24, pady=24)
        outer.grid_columnconfigure(0, weight=1)
        outer.grid_rowconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(outer, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 0))
        scroll.grid_columnconfigure(0, weight=1)

        if self.logo_path.exists():
            logo = ctk.CTkImage(
                light_image=Image.open(self.logo_path),
                dark_image=Image.open(self.logo_path),
                size=(128, 128),
            )
            ctk.CTkLabel(scroll, image=logo, text="").grid(row=0, column=0, pady=(18, 8))

        ctk.CTkLabel(scroll, text=APP_NAME, font=("Arial", 30, "bold"), text_color=TEXT_LIGHT).grid(row=1, column=0)
        ctk.CTkLabel(scroll, text=f"Version {APP_VERSION}", font=("Arial", 14, "bold"), text_color=PRIMARY_BLUE).grid(row=2, column=0, pady=(4, 14))

        description = (
            "A secure offline password manager built with Python, CustomTkinter, "
            "and local password-derived encryption. Mason Vault is designed for "
            "privacy, simplicity, and modern desktop usability."
        )
        ctk.CTkLabel(scroll, text=description, font=("Arial", 13), text_color=TEXT_MUTED, wraplength=480, justify="center").grid(row=3, column=0, padx=28, pady=(0, 18))

        info = ctk.CTkFrame(scroll, fg_color=CARD_BG_ALT, corner_radius=16)
        info.grid(row=4, column=0, sticky="ew", padx=28, pady=(0, 20))
        info.grid_columnconfigure(1, weight=1)
        rows = [
            ("Built by", COMPANY_NAME),
            ("Build", APP_BUILD),
            ("Repository", GITHUB_REPOSITORY),
            ("License", "MIT"),
            ("Storage", "Local encrypted vault"),
            ("Security", "Master-password derived encryption"),
            ("Platform", "Linux / Windows-ready Python desktop app"),
        ]
        for row, (label, value) in enumerate(rows):
            ctk.CTkLabel(info, text=label, font=("Arial", 12, "bold"), text_color=TEXT_FAINT).grid(row=row, column=0, sticky="w", padx=18, pady=(14 if row == 0 else 6, 14 if row == len(rows)-1 else 6))
            ctk.CTkLabel(info, text=value, font=("Arial", 12), text_color=TEXT_LIGHT, wraplength=300, justify="right").grid(row=row, column=1, sticky="e", padx=18, pady=(14 if row == 0 else 6, 14 if row == len(rows)-1 else 6))

        roadmap = ctk.CTkFrame(scroll, fg_color=CARD_BG_ALT, corner_radius=16)
        roadmap.grid(row=5, column=0, sticky="ew", padx=28, pady=(0, 18))
        ctk.CTkLabel(roadmap, text="Roadmap", font=("Arial", 15, "bold"), text_color=PRIMARY_BLUE).pack(anchor="w", padx=18, pady=(16, 6))
        roadmap_text = (
            "• v1.0 public release under TripZero Labs\n"
            "• Windows executable and Linux package\n"
            "• Secure notes and API key storage\n"
            "• Import/export workflow\n"
            "• Optional backup tools"
        )
        ctk.CTkLabel(roadmap, text=roadmap_text, font=("Arial", 12), text_color=TEXT_MUTED, justify="left").pack(anchor="w", padx=18, pady=(0, 16))

        ctk.CTkLabel(
            scroll,
            text="© 2026 TripZero Labs. Built as a privacy-first local desktop application.",
            font=("Arial", 11),
            text_color=TEXT_FAINT,
            wraplength=480,
            justify="center",
        ).grid(row=6, column=0, padx=28, pady=(0, 16))

        ctk.CTkButton(
            outer,
            text="Close",
            height=BTN_HEIGHT,
            fg_color=PRIMARY_BLUE,
            hover_color=PRIMARY_BLUE_HOVER,
            command=self.destroy,
        ).grid(row=1, column=0, sticky="ew", padx=38, pady=18)


class SettingsDialog(BaseDialog):
    """Settings screen for RC4 product polish options."""

    def __init__(
        self,
        master,
        current_theme: str,
        auto_lock_minutes: int,
        clipboard_seconds: int,
        on_save: Callable[[str, int, int], None],
        on_lock_now: Callable[[], None],
    ):
        super().__init__(master, "Mason Vault Settings", "620x620")
        self.on_save = on_save
        self.on_lock_now = on_lock_now
        self.theme_var = ctk.StringVar(value=current_theme)
        self.auto_lock_var = ctk.StringVar(value=str(auto_lock_minutes))
        self.clipboard_var = ctk.StringVar(value=str(clipboard_seconds))
        self.status_var = ctk.StringVar(value="")
        self.build_ui()

    def build_ui(self) -> None:
        card = ctk.CTkFrame(self, fg_color=CARD_BG, border_color=BORDER, border_width=1, corner_radius=22)
        card.pack(fill="both", expand=True, padx=24, pady=24)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(card, text="Settings", font=("Arial", 30, "bold"), text_color=TEXT_LIGHT).grid(row=0, column=0, sticky="w", padx=30, pady=(28, 4))
        ctk.CTkLabel(card, text="Tune security timing and interface preferences.", font=("Arial", 13), text_color=TEXT_MUTED).grid(row=1, column=0, sticky="w", padx=30, pady=(0, 22))

        self._section(card, row=2, title="General", fields=[
            ("Theme", ctk.CTkOptionMenu, self.theme_var, ["Dark", "Light", "System"]),
        ])
        self._section(card, row=3, title="Security", fields=[
            ("Auto-lock after", ctk.CTkOptionMenu, self.auto_lock_var, ["5", "10", "15", "30", "60"]),
            ("Clear clipboard after", ctk.CTkOptionMenu, self.clipboard_var, ["10", "20", "30", "60", "120"]),
        ])

        security_note = (
            "Theme, auto-lock, and clipboard timing now save locally and load "
            "automatically the next time Mason Vault starts."
        )
        ctk.CTkLabel(card, text=security_note, font=("Arial", 11), text_color=TEXT_FAINT, wraplength=520, justify="left").grid(row=4, column=0, sticky="w", padx=30, pady=(6, 16))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.grid(row=5, column=0, sticky="ew", padx=30, pady=(0, 16))
        button_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="settings_buttons")

        ctk.CTkButton(button_row, text="Save Settings", height=BTN_HEIGHT, fg_color=PRIMARY_BLUE, hover_color=PRIMARY_BLUE_HOVER, command=self.save).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(button_row, text="Lock Vault Now", height=BTN_HEIGHT, fg_color=CARD_BG_ALT, hover_color=PRIMARY_BLUE_HOVER, command=self.lock_now).grid(row=0, column=1, sticky="ew", padx=8)
        ctk.CTkButton(button_row, text="Close", height=BTN_HEIGHT, fg_color=CARD_BG_ALT, hover_color=PRIMARY_BLUE_HOVER, command=self.destroy).grid(row=0, column=2, sticky="ew", padx=(8, 0))

        ctk.CTkLabel(card, textvariable=self.status_var, font=("Arial", 12, "bold"), text_color=SUCCESS).grid(row=6, column=0, sticky="w", padx=30, pady=(0, 24))

    def _section(self, parent, row: int, title: str, fields: list[tuple]) -> None:
        section = ctk.CTkFrame(parent, fg_color=CARD_BG_ALT, corner_radius=16)
        section.grid(row=row, column=0, sticky="ew", padx=30, pady=(0, 16))
        section.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(section, text=title, font=("Arial", 15, "bold"), text_color=PRIMARY_BLUE).grid(row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(16, 8))
        for idx, (label, widget_type, variable, values) in enumerate(fields, start=1):
            ctk.CTkLabel(section, text=label, font=("Arial", 12, "bold"), text_color=TEXT_MUTED).grid(row=idx, column=0, sticky="w", padx=18, pady=(8, 16 if idx == len(fields) else 8))
            if widget_type is ctk.CTkOptionMenu:
                widget = ctk.CTkOptionMenu(section, variable=variable, values=values, height=38, fg_color=FIELD_BG, button_color=PRIMARY_BLUE, button_hover_color=PRIMARY_BLUE_HOVER)
            else:
                widget = widget_type(section, textvariable=variable, height=38, fg_color=FIELD_BG, border_color=BORDER)
            widget.grid(row=idx, column=1, sticky="e", padx=18, pady=(8, 16 if idx == len(fields) else 8))

    def save(self) -> None:
        try:
            auto_lock = int(self.auto_lock_var.get())
            clipboard = int(self.clipboard_var.get())
        except ValueError:
            self.status_var.set("Settings contain invalid values.")
            return
        self.on_save(self.theme_var.get(), auto_lock, clipboard)
        self.status_var.set("Settings saved.")

    def lock_now(self) -> None:
        self.destroy()
        self.on_lock_now()


class HelpChatDialog(BaseDialog):
    """Small local Mason help agent for explaining how to use the app."""

    def __init__(self, master):
        super().__init__(master, "Mason Help Agent", "700x640")
        self.message_var = ctk.StringVar()
        self.build_ui()
        self._add_agent_message(
            "Hey, I’m Mason. Ask me how to save passwords, use categories, generate strong passwords, lock the vault, or change themes."
        )

    def build_ui(self) -> None:
        shell = ctk.CTkFrame(self, fg_color=CARD_BG, border_color=BORDER, border_width=1, corner_radius=22)
        shell.pack(fill="both", expand=True, padx=24, pady=24)
        shell.grid_columnconfigure(0, weight=1)
        shell.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            shell,
            text="🤖 Mason Help Agent",
            font=("Arial", 28, "bold"),
            text_color=TEXT_LIGHT,
        ).grid(row=0, column=0, sticky="w", padx=28, pady=(24, 4))
        ctk.CTkLabel(
            shell,
            text="Local help for learning Mason Vault. No internet or account required.",
            font=("Arial", 13),
            text_color=TEXT_MUTED,
        ).grid(row=1, column=0, sticky="w", padx=28, pady=(0, 16))

        self.chat_box = ctk.CTkTextbox(
            shell,
            fg_color=FIELD_BG,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT_LIGHT,
            wrap="word",
        )
        self.chat_box.grid(row=2, column=0, sticky="nsew", padx=28, pady=(0, 14))
        self.chat_box.configure(state="disabled")

        suggestions = ctk.CTkFrame(shell, fg_color="transparent")
        suggestions.grid(row=3, column=0, sticky="ew", padx=28, pady=(0, 12))
        suggestions.grid_columnconfigure((0, 1, 2), weight=1, uniform="help_chips")
        for col, question in enumerate([
            "How do I save a login?",
            "How does the generator work?",
            "Is my vault encrypted?",
        ]):
            ctk.CTkButton(
                suggestions,
                text=question,
                height=34,
                fg_color=CARD_BG_ALT,
                hover_color=PRIMARY_BLUE_HOVER,
                text_color=TEXT_LIGHT,
                command=lambda q=question: self._ask_preset(q),
            ).grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 6, 0 if col == 2 else 6))

        input_row = ctk.CTkFrame(shell, fg_color="transparent")
        input_row.grid(row=4, column=0, sticky="ew", padx=28, pady=(0, 22))
        input_row.grid_columnconfigure(0, weight=1)

        self.input_entry = ctk.CTkEntry(
            input_row,
            textvariable=self.message_var,
            placeholder_text="Ask Mason how to use the vault...",
            height=BTN_HEIGHT,
            fg_color=FIELD_BG,
            border_color=BORDER,
            text_color=TEXT_LIGHT,
        )
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.input_entry.bind("<Return>", lambda _event: self.send_message())

        ctk.CTkButton(
            input_row,
            text="Send",
            width=100,
            height=BTN_HEIGHT,
            fg_color=PRIMARY_BLUE,
            hover_color=PRIMARY_BLUE_HOVER,
            text_color="#FFFFFF",
            command=self.send_message,
        ).grid(row=0, column=1)

    def _ask_preset(self, question: str) -> None:
        self.message_var.set(question)
        self.send_message()

    def send_message(self) -> None:
        question = self.message_var.get().strip()
        if not question:
            return
        self.message_var.set("")
        self._add_user_message(question)
        self._add_agent_message(self._answer(question))

    def _add_user_message(self, message: str) -> None:
        self._append_chat(f"\nYou: {message}\n", "user")

    def _add_agent_message(self, message: str) -> None:
        self._append_chat(f"Mason: {message}\n", "agent")

    def _append_chat(self, text: str, _sender: str) -> None:
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", text)
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def _answer(self, question: str) -> str:
        q = question.lower()
        if any(word in q for word in ["save", "add", "entry", "login"]):
            return (
                "To save a login, click New Entry, enter the website, username, password, category, and notes, "
                "then click Save Entry. The sidebar and entry list update right away."
            )
        if any(word in q for word in ["generate", "generator", "password length", "strong"]):
            return (
                "Use the Password Generator panel to choose a length and character rules. Click Generate, then Use Password "
                "to place it into the current login form, or Copy Generated Password to copy it."
            )
        if any(word in q for word in ["encrypt", "secure", "security", "master", "safe"]):
            return (
                "Mason Vault stores your vault locally and encrypts it using a key derived from your master password. "
                "There is no cloud sync in this version, so your data stays on this device."
            )
        if any(word in q for word in ["category", "personal", "work", "finance", "social", "filter"]):
            return (
                "Categories help filter entries in the sidebar. Choose Personal, Work, Finance, or Social on an entry, "
                "then use the category buttons on the left to filter your vault."
            )
        if any(word in q for word in ["theme", "light", "dark", "color"]):
            return (
                "Open Settings, choose Dark or Light, and click Save Settings. Mason Vault saves that preference locally "
                "and reloads it next time you launch the app."
            )
        if any(word in q for word in ["lock", "unlock", "auto", "clipboard", "copy"]):
            return (
                "Use Lock Vault to lock the app when you step away. Auto-lock and clipboard clear timing are controlled in Settings. "
                "Copied passwords are cleared after your configured timeout."
            )
        return (
            "I can help with saving logins, categories, password generation, encryption, themes, locking, and clipboard clearing. "
            "Try asking: ‘How do I save a login?’ or ‘Is my vault encrypted?’"
        )
