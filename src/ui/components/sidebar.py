from pathlib import Path
from typing import Callable

import customtkinter as ctk
from PIL import Image

from src.ui.theme import (
    BORDER,
    BTN_HEIGHT,
    CARD_BG_ALT,
    DARK_BG,
    FIELD_BG,
    PANEL_BG,
    PRIMARY_BLUE,
    PRIMARY_BLUE_HOVER,
    TEXT_FAINT,
    TEXT_LIGHT,
    TEXT_MUTED,
)


class Sidebar(ctk.CTkFrame):
    """Left navigation panel with Mason Vault branding, search, and categories."""

    CATEGORIES = ["All", "Personal", "Work", "Finance", "Social"]

    def __init__(
        self,
        master,
        on_new_entry: Callable[[], None] | None = None,
        on_search: Callable[[str], None] | None = None,
        on_category_selected: Callable[[str], None] | None = None,
        on_settings: Callable[[], None] | None = None,
        on_about: Callable[[], None] | None = None,
        on_help: Callable[[], None] | None = None,
    ):
        super().__init__(master, width=320, fg_color=PANEL_BG, corner_radius=0)
        self.on_new_entry = on_new_entry
        self.on_search = on_search
        self.on_category_selected = on_category_selected
        self.on_settings = on_settings
        self.on_about = on_about
        self.on_help = on_help
        self.logo_path = Path("assets/icons/mason-vault-icon.png")
        self.category_buttons: dict[str, ctk.CTkButton] = {}
        self.category_count_labels: dict[str, ctk.CTkLabel] = {}
        self.active_category = "All"
        self.search_var = ctk.StringVar()
        self.build_ui()

    def build_ui(self) -> None:
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        brand = ctk.CTkFrame(self, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="ew", padx=22, pady=(24, 18))
        brand.grid_columnconfigure(0, weight=1)

        if self.logo_path.exists():
            logo_image = ctk.CTkImage(
                light_image=Image.open(self.logo_path),
                dark_image=Image.open(self.logo_path),
                size=(136, 136),
            )
            ctk.CTkLabel(brand, image=logo_image, text="").grid(row=0, column=0, pady=(0, 8))

        ctk.CTkLabel(
            brand,
            text="MASON VAULT",
            font=("Arial", 28, "bold"),
            text_color=TEXT_LIGHT,
        ).grid(row=1, column=0)
        ctk.CTkLabel(
            brand,
            text="SECURE. PRIVATE. YOURS.",
            font=("Arial", 11, "bold"),
            text_color=TEXT_MUTED,
        ).grid(row=2, column=0, pady=(4, 0))

        search_block = ctk.CTkFrame(self, fg_color="transparent")
        search_block.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 18))
        search_block.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            search_block,
            textvariable=self.search_var,
            placeholder_text="Search entries...",
            height=BTN_HEIGHT,
            fg_color=FIELD_BG,
            border_color=BORDER,
            text_color=TEXT_LIGHT,
        )
        self.search_entry.grid(row=0, column=0, sticky="ew")
        self.search_entry.bind("<KeyRelease>", lambda _event: self._handle_search())

        ctk.CTkLabel(
            self,
            text="CATEGORIES",
            font=("Arial", 12, "bold"),
            text_color=PRIMARY_BLUE,
        ).grid(row=2, column=0, sticky="w", padx=24, pady=(0, 10))

        category_block = ctk.CTkFrame(self, fg_color="transparent")
        category_block.grid(row=3, column=0, sticky="ew", padx=18, pady=(0, 14))
        category_block.grid_columnconfigure(0, weight=1)

        for row, label in enumerate(self.CATEGORIES):
            button = ctk.CTkButton(
                category_block,
                text=self._category_label(label),
                anchor="w",
                height=42,
                fg_color=PRIMARY_BLUE if label == self.active_category else "transparent",
                hover_color=PRIMARY_BLUE_HOVER if label == self.active_category else CARD_BG_ALT,
                text_color=TEXT_LIGHT if label == self.active_category else TEXT_MUTED,
                command=lambda selected=label: self._select_category(selected),
            )
            button.grid(row=row, column=0, sticky="ew", padx=4, pady=4)
            self.category_buttons[label] = button

        spacer = ctk.CTkFrame(self, fg_color="transparent")
        spacer.grid(row=4, column=0, sticky="nsew")

        action_block = ctk.CTkFrame(self, fg_color="transparent")
        action_block.grid(row=5, column=0, sticky="ew", padx=22, pady=(0, 18))
        action_block.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(
            action_block,
            text="＋  New Entry",
            height=BTN_HEIGHT,
            fg_color=PRIMARY_BLUE,
            hover_color=PRIMARY_BLUE_HOVER,
            command=self.on_new_entry,
        ).grid(row=0, column=0, sticky="ew")

        footer = ctk.CTkFrame(self, fg_color=DARK_BG, border_color=BORDER, border_width=1, corner_radius=16)
        footer.grid(row=6, column=0, sticky="ew", padx=22, pady=(0, 22))
        footer.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            footer,
            text="⚙  Settings",
            height=38,
            fg_color="transparent",
            hover_color=CARD_BG_ALT,
            text_color=TEXT_MUTED,
            anchor="w",
            command=self.on_settings,
        ).grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        ctk.CTkButton(
            footer,
            text="🤖  Mason Help Agent",
            height=38,
            fg_color="transparent",
            hover_color=CARD_BG_ALT,
            text_color=TEXT_MUTED,
            anchor="w",
            command=self.on_help,
        ).grid(row=1, column=0, sticky="ew", padx=10, pady=4)
        ctk.CTkButton(
            footer,
            text="ⓘ  About Mason Vault",
            height=38,
            fg_color="transparent",
            hover_color=CARD_BG_ALT,
            text_color=TEXT_MUTED,
            anchor="w",
            command=self.on_about,
        ).grid(row=2, column=0, sticky="ew", padx=10, pady=(4, 10))

        ctk.CTkLabel(
            self,
            text="© 2026 TripZero Labs",
            font=("Arial", 11),
            text_color=TEXT_FAINT,
        ).grid(row=7, column=0, pady=(0, 18))

    def _category_label(self, category: str, count: int = 0) -> str:
        icons = {
            "All": "▦",
            "Personal": "👤",
            "Work": "💼",
            "Finance": "💵",
            "Social": "💬",
        }
        return f"{icons.get(category, '•')}  {category}        {count}"

    def _handle_search(self) -> None:
        if self.on_search:
            self.on_search(self.search_var.get().strip())

    def _select_category(self, category: str) -> None:
        self.active_category = category
        self._refresh_category_buttons()
        if self.on_category_selected:
            self.on_category_selected(category)

    def _refresh_category_buttons(self) -> None:
        for category, button in self.category_buttons.items():
            is_active = category == self.active_category
            button.configure(
                fg_color=PRIMARY_BLUE if is_active else "transparent",
                hover_color=PRIMARY_BLUE_HOVER if is_active else CARD_BG_ALT,
                text_color=TEXT_LIGHT if is_active else TEXT_MUTED,
            )

    def set_active_category(self, category: str) -> None:
        if category not in self.CATEGORIES:
            category = "All"
        self.active_category = category
        self._refresh_category_buttons()

    def set_search_text(self, text: str) -> None:
        self.search_var.set(text)

    def set_category_counts(self, counts: dict[str, int]) -> None:
        for category, button in self.category_buttons.items():
            button.configure(text=self._category_label(category, counts.get(category, 0)))
