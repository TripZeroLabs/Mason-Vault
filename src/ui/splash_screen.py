from pathlib import Path
import customtkinter as ctk
from PIL import Image

from src.ui.theme import (
    APP_TITLE,
    DARK_BG,
    PRIMARY_BLUE,
    TEXT_LIGHT,
    TEXT_MUTED,
)


class SplashScreen(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)

        self.logo_path = Path("assets/icons/mason-vault-icon.png")

        self.overrideredirect(True)
        self.geometry("520x420")
        self.configure(fg_color=DARK_BG)

        self.center_window()
        self.build_ui()

    def center_window(self):
        self.update_idletasks()

        width = 520
        height = 420

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = int((screen_width / 2) - (width / 2))
        y = int((screen_height / 2) - (height / 2))

        self.geometry(f"{width}x{height}+{x}+{y}")

    def build_ui(self):
        container = ctk.CTkFrame(
            self,
            fg_color=DARK_BG,
            border_width=2,
            border_color=PRIMARY_BLUE,
            corner_radius=24,
        )
        container.pack(fill="both", expand=True, padx=18, pady=18)

        if self.logo_path.exists():
            logo = ctk.CTkImage(
                light_image=Image.open(self.logo_path),
                dark_image=Image.open(self.logo_path),
                size=(170, 170),
            )

            logo_label = ctk.CTkLabel(container, image=logo, text="")
            logo_label.pack(pady=(35, 10))

        ctk.CTkLabel(
            container,
            text=APP_TITLE,
            font=("Arial", 34, "bold"),
            text_color=TEXT_LIGHT,
        ).pack(pady=(5, 0))

        ctk.CTkLabel(
            container,
            text="Secure. Private. Yours.\nLocal-first encrypted credential management.",
            font=("Arial", 15),
            text_color=TEXT_MUTED,
            justify="center",
        ).pack(pady=(10, 20))

        ctk.CTkLabel(
            container,
            text="TripZero Labs • Mason Vault",
            font=("Arial", 14, "bold"),
            text_color=PRIMARY_BLUE,
        ).pack(pady=(10, 0))