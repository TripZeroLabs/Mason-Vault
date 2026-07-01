from pathlib import Path
from typing import Callable

import customtkinter as ctk
from PIL import Image

from src.ui.theme import (
    BORDER,
    CARD_BG,
    CARD_BG_ALT,
    DANGER,
    DARK_BG,
    FIELD_BG,
    PRIMARY_BLUE,
    PRIMARY_BLUE_HOVER,
    SUCCESS,
    TEXT_LIGHT,
    TEXT_MUTED,
)
from src.vault.storage import VaultStorage


class LoginWindow(ctk.CTkToplevel):
    """Master password setup/unlock dialog."""

    def __init__(self, master, data_directory: Path, on_unlocked: Callable[[VaultStorage], None]):
        super().__init__(master)
        self.data_directory = data_directory
        self.on_unlocked = on_unlocked
        self.is_setup_mode = not VaultStorage.is_initialized(data_directory)
        self.logo_path = Path("assets/icons/mason-vault-icon.png")

        self.password_var = ctk.StringVar()
        self.confirm_var = ctk.StringVar()
        self.status_var = ctk.StringVar(value="")
        self.show_password = False

        self.title("Unlock Mason Vault")
        self.set_window_icon()
        self.geometry("520x560" if self.is_setup_mode else "520x500")
        self.resizable(False, False)
        self.configure(fg_color=DARK_BG)
        self.transient(master)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", master.destroy)

        self.center_window()
        self.build_ui()
        self.password_entry.focus_set()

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

    def center_window(self) -> None:
        self.update_idletasks()
        width = 520
        height = 560 if self.is_setup_mode else 500
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width / 2) - (width / 2))
        y = int((screen_height / 2) - (height / 2))
        self.geometry(f"{width}x{height}+{x}+{y}")

    def build_ui(self) -> None:
        card = ctk.CTkFrame(self, fg_color=CARD_BG, border_color=BORDER, border_width=1, corner_radius=22)
        card.pack(fill="both", expand=True, padx=24, pady=24)

        if self.logo_path.exists():
            logo_image = ctk.CTkImage(
                light_image=Image.open(self.logo_path),
                dark_image=Image.open(self.logo_path),
                size=(120, 120),
            )
            ctk.CTkLabel(card, image=logo_image, text="").pack(pady=(28, 8))

        heading = "Create Master Password" if self.is_setup_mode else "Unlock Mason Vault"
        subheading = (
            "Set a strong password to protect your local encrypted vault."
            if self.is_setup_mode
            else "Enter your master password to unlock your encrypted vault."
        )

        ctk.CTkLabel(card, text=heading, font=("Arial", 26, "bold"), text_color=TEXT_LIGHT).pack(pady=(4, 5))
        ctk.CTkLabel(card, text=subheading, font=("Arial", 13), text_color=TEXT_MUTED, wraplength=390, justify="center").pack(pady=(0, 22))

        self.password_entry = ctk.CTkEntry(
            card,
            textvariable=self.password_var,
            placeholder_text="Master password",
            show="*",
            height=44,
            fg_color=FIELD_BG,
            border_color=BORDER,
            text_color=TEXT_LIGHT,
        )
        self.password_entry.pack(fill="x", padx=44, pady=(0, 12))
        self.password_entry.bind("<Return>", lambda _event: self.unlock())

        if self.is_setup_mode:
            self.confirm_entry = ctk.CTkEntry(
                card,
                textvariable=self.confirm_var,
                placeholder_text="Confirm master password",
                show="*",
                height=44,
                fg_color=FIELD_BG,
                border_color=BORDER,
                text_color=TEXT_LIGHT,
            )
            self.confirm_entry.pack(fill="x", padx=44, pady=(0, 12))
            self.confirm_entry.bind("<Return>", lambda _event: self.unlock())
        else:
            self.confirm_entry = None

        ctk.CTkButton(
            card,
            text="Show / Hide Password",
            height=38,
            fg_color=CARD_BG_ALT,
            hover_color=PRIMARY_BLUE_HOVER,
            command=self.toggle_password_visibility,
        ).pack(fill="x", padx=44, pady=(0, 14))

        ctk.CTkButton(
            card,
            text="Create Vault" if self.is_setup_mode else "Unlock Vault",
            height=46,
            fg_color=PRIMARY_BLUE,
            hover_color=PRIMARY_BLUE_HOVER,
            command=self.unlock,
        ).pack(fill="x", padx=44, pady=(0, 14))

        self.status_label = ctk.CTkLabel(card, textvariable=self.status_var, font=("Arial", 12), text_color=DANGER, wraplength=390)
        self.status_label.pack(pady=(0, 12))

        ctk.CTkLabel(
            card,
            text="TripZero Labs • Local encryption • No cloud sync",
            font=("Arial", 12, "bold"),
            text_color=PRIMARY_BLUE,
        ).pack(side="bottom", pady=(0, 24))

    def toggle_password_visibility(self) -> None:
        self.show_password = not self.show_password
        show_value = "" if self.show_password else "*"
        self.password_entry.configure(show=show_value)
        if self.confirm_entry is not None:
            self.confirm_entry.configure(show=show_value)

    def unlock(self) -> None:
        password = self.password_var.get().strip()

        if len(password) < 8:
            self.status_var.set("Master password must be at least 8 characters.")
            self.status_label.configure(text_color=DANGER)
            return

        try:
            if self.is_setup_mode:
                confirm = self.confirm_var.get().strip()
                if password != confirm:
                    self.status_var.set("Passwords do not match.")
                    self.status_label.configure(text_color=DANGER)
                    return
                storage = VaultStorage.initialize_new_vault(self.data_directory, password)
                message = "Vault created and unlocked."
            else:
                storage = VaultStorage.unlock_existing_vault(self.data_directory, password)
                message = "Vault unlocked."

            self.status_var.set(message)
            self.status_label.configure(text_color=SUCCESS)
            self.on_unlocked(storage)
            self.grab_release()
            self.destroy()

        except Exception:
            self.status_var.set("Could not unlock vault. Check your master password.")
            self.status_label.configure(text_color=DANGER)
