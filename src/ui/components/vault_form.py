from typing import Callable

import customtkinter as ctk

from src.ui.theme import (
    BORDER,
    BTN_HEIGHT,
    CARD_BG,
    CARD_BG_ALT,
    DANGER,
    DARK_BLUE,
    ENTRY_HEIGHT,
    FIELD_BG,
    PRIMARY_BLUE,
    PRIMARY_BLUE_HOVER,
    TEXT_FAINT,
    TEXT_LIGHT,
    TEXT_MUTED,
)
from src.utils.clipboard import copy_to_clipboard
from src.vault.models import VaultEntry


class VaultForm(ctk.CTkFrame):
    """Form for creating, editing, copying, and deleting vault entries."""

    def __init__(
        self,
        master,
        on_save: Callable[[VaultEntry], None] | None = None,
        on_delete: Callable[[], None] | None = None,
        on_generate_request: Callable[[], None] | None = None,
        on_status_message: Callable[[str], None] | None = None,
        get_clipboard_clear_seconds: Callable[[], int] | None = None,
    ):
        super().__init__(master, fg_color=CARD_BG, border_color=BORDER, border_width=1, corner_radius=18)
        self.on_save = on_save
        self.on_delete = on_delete
        self.on_generate_request = on_generate_request
        self.on_status_message = on_status_message
        self.get_clipboard_clear_seconds = get_clipboard_clear_seconds or (lambda: 30)
        self.website_var = ctk.StringVar()
        self.username_var = ctk.StringVar()
        self.password_var = ctk.StringVar()
        self.category_var = ctk.StringVar(value="Personal")
        self.context_var = ctk.StringVar(value="New credential record")
        self.password_visible = False
        self.build_ui()

    def build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(11, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(26, 18))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Login Information",
            font=("Arial", 24, "bold"),
            text_color=TEXT_LIGHT,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            textvariable=self.context_var,
            font=("Arial", 13),
            text_color=TEXT_MUTED,
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self._label("Website", 1)
        self.website_entry = self._entry(row=2, placeholder="example.com", variable=self.website_var)

        self._label("Username / Email", 3)
        self.username_entry = self._entry(row=4, placeholder="email@example.com", variable=self.username_var)

        self._label("Category", 5)
        self.category_menu = ctk.CTkOptionMenu(
            self,
            variable=self.category_var,
            values=["Personal", "Work", "Finance", "Social"],
            height=ENTRY_HEIGHT,
            fg_color=FIELD_BG,
            button_color=PRIMARY_BLUE,
            button_hover_color=PRIMARY_BLUE_HOVER,
            text_color=TEXT_LIGHT,
        )
        self.category_menu.grid(row=6, column=0, sticky="ew", padx=28, pady=(0, 16))

        self._label("Password", 7)
        password_row = ctk.CTkFrame(self, fg_color="transparent")
        password_row.grid(row=8, column=0, sticky="ew", padx=28, pady=(0, 16))
        password_row.grid_columnconfigure(0, weight=1)

        self.password_entry = ctk.CTkEntry(
            password_row,
            textvariable=self.password_var,
            placeholder_text="Password",
            show="*",
            height=ENTRY_HEIGHT,
            fg_color=FIELD_BG,
            border_color=BORDER,
            text_color=TEXT_LIGHT,
        )
        self.password_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        action_specs = [
            ("👁", CARD_BG_ALT, DARK_BLUE, self.toggle_password_visibility),
            ("📋", CARD_BG_ALT, DARK_BLUE, self.copy_password),
            ("🎲", PRIMARY_BLUE, PRIMARY_BLUE_HOVER, self.on_generate_request),
        ]
        for col, (label, fg, hover, command) in enumerate(action_specs, start=1):
            ctk.CTkButton(
                password_row,
                text=label,
                width=48,
                height=ENTRY_HEIGHT,
                fg_color=fg,
                hover_color=hover,
                text_color=TEXT_LIGHT if fg != PRIMARY_BLUE else "#FFFFFF",
                command=command,
            ).grid(row=0, column=col, padx=(0 if col == 1 else 6, 0))

        helper = ctk.CTkLabel(
            self,
            text="Use the generator panel for strong website-ready passwords.",
            font=("Arial", 11),
            text_color=TEXT_FAINT,
        )
        helper.grid(row=9, column=0, sticky="w", padx=28, pady=(0, 12))

        self._label("Notes", 10)
        self.notes_box = ctk.CTkTextbox(
            self,
            height=180,
            fg_color=FIELD_BG,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT_LIGHT,
        )
        self.notes_box.grid(row=11, column=0, sticky="nsew", padx=28, pady=(0, 20))

        button_row = ctk.CTkFrame(self, fg_color="transparent")
        button_row.grid(row=12, column=0, sticky="ew", padx=28, pady=(0, 28))
        button_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="vault_actions")

        buttons = [
            ("Save Entry", PRIMARY_BLUE, PRIMARY_BLUE_HOVER, self._handle_save),
            ("Copy Password", CARD_BG_ALT, DARK_BLUE, self.copy_password),
            ("Delete Entry", DANGER, "#B91C1C", self.on_delete),
        ]
        for col, (text, fg, hover, command) in enumerate(buttons):
            ctk.CTkButton(
                button_row,
                text=text,
                height=BTN_HEIGHT,
                fg_color=fg,
                hover_color=hover,
                text_color="#FFFFFF" if fg in {PRIMARY_BLUE, DANGER} else TEXT_LIGHT,
                command=command,
            ).grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 8, 0 if col == 2 else 8))

    def _label(self, text: str, row: int) -> None:
        ctk.CTkLabel(
            self,
            text=text,
            font=("Arial", 13, "bold"),
            text_color=TEXT_MUTED,
        ).grid(row=row, column=0, sticky="w", padx=28, pady=(0, 7))

    def _entry(self, row: int, placeholder: str, variable: ctk.StringVar) -> ctk.CTkEntry:
        entry = ctk.CTkEntry(
            self,
            textvariable=variable,
            placeholder_text=placeholder,
            height=ENTRY_HEIGHT,
            fg_color=FIELD_BG,
            border_color=BORDER,
            text_color=TEXT_LIGHT,
        )
        entry.grid(row=row, column=0, sticky="ew", padx=28, pady=(0, 16))
        return entry

    def _handle_save(self) -> None:
        entry = self.get_entry()
        if not entry.website or not entry.username or not entry.password:
            self._status("Website, username, and password are required.")
            return
        if self.on_save:
            self.on_save(entry)

    def get_entry(self) -> VaultEntry:
        return VaultEntry(
            website=self.website_var.get().strip(),
            username=self.username_var.get().strip(),
            password=self.password_var.get().strip(),
            notes=self.notes_box.get("1.0", "end").strip(),
            category=self.category_var.get().strip() or "Personal",
        )

    def load_entry(self, entry: VaultEntry) -> None:
        self.website_var.set(entry.website)
        self.username_var.set(entry.username)
        self.password_var.set(entry.password)
        self.category_var.set(getattr(entry, "category", "Personal") or "Personal")
        self.notes_box.delete("1.0", "end")
        self.notes_box.insert("1.0", entry.notes)
        self.context_var.set(f"🌐 {entry.website} • {getattr(entry, 'category', 'Personal')} credential")

    def clear(self) -> None:
        self.website_var.set("")
        self.username_var.set("")
        self.password_var.set("")
        self.category_var.set("Personal")
        self.notes_box.delete("1.0", "end")
        self.context_var.set("New credential record")

    def set_password(self, password: str) -> None:
        self.password_var.set(password)

    def set_category(self, category: str) -> None:
        if category in {"Personal", "Work", "Finance", "Social"}:
            self.category_var.set(category)

    def toggle_password_visibility(self) -> None:
        self.password_visible = not self.password_visible
        self.password_entry.configure(show="" if self.password_visible else "*")

    def copy_password(self) -> None:
        password = self.password_var.get().strip()
        if not password:
            self._status("No password to copy.")
            return
        copy_to_clipboard(password, self.get_clipboard_clear_seconds())
        self._status("Password copied to clipboard.")

    def _status(self, message: str) -> None:
        if self.on_status_message:
            self.on_status_message(message)
