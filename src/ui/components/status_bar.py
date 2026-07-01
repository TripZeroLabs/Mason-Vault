import customtkinter as ctk

from src.config import APP_VERSION
from src.ui.theme import DANGER, PANEL_BG, PRIMARY_BLUE, SUCCESS, TEXT_LIGHT, WARNING


class StatusBar(ctk.CTkFrame):
    """Bottom app status bar."""

    def __init__(self, master):
        super().__init__(master, fg_color=PANEL_BG, height=46, corner_radius=0)
        self.message_var = ctk.StringVar(value="Vault locked • Enter master password")
        self.build_ui()

    def build_ui(self) -> None:
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)

        self.message_label = ctk.CTkLabel(
            self,
            textvariable=self.message_var,
            font=("Arial", 12),
            text_color=TEXT_LIGHT,
        )
        self.message_label.grid(row=0, column=0, sticky="w", padx=22)

        ctk.CTkLabel(
            self,
            text=f"TripZero Labs • {APP_VERSION}",
            font=("Arial", 12, "bold"),
            text_color=PRIMARY_BLUE,
        ).grid(row=0, column=1, sticky="e", padx=22)

    def set_message(self, message: str, state: str = "success") -> None:
        icons = {
            "success": "🟢",
            "error": "🔴",
            "warning": "🟡",
            "info": "🔵",
        }
        colors = {
            "success": SUCCESS,
            "error": DANGER,
            "warning": WARNING,
            "info": TEXT_LIGHT,
        }
        self.message_label.configure(text_color=colors.get(state, TEXT_LIGHT))
        self.message_var.set(f"{icons.get(state, '🔵')} {message}")
