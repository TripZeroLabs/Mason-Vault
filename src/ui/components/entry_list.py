from typing import Callable

import customtkinter as ctk

from src.ui.theme import (
    BORDER,
    CARD_BG,
    CARD_BG_ALT,
    PANEL_BG,
    PRIMARY_BLUE,
    PRIMARY_BLUE_HOVER,
    TEXT_FAINT,
    TEXT_LIGHT,
    TEXT_MUTED,
)


class EntryList(ctk.CTkFrame):
    """Middle vault list panel showing filtered saved entries."""

    def __init__(self, master, on_entry_selected: Callable[[int], None] | None = None):
        super().__init__(master, width=340, fg_color=PANEL_BG, corner_radius=0)
        self.on_entry_selected = on_entry_selected
        self.selected_entry_index: int | None = None
        self.entry_buttons: list[ctk.CTkButton] = []
        self.count_var = ctk.StringVar(value="0 entries")
        self.build_ui()

    def build_ui(self) -> None:
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="All Entries",
            font=("Arial", 22, "bold"),
            text_color=TEXT_LIGHT,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            textvariable=self.count_var,
            font=("Arial", 12),
            text_color=TEXT_MUTED,
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.list_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.list_frame.grid_columnconfigure(0, weight=1)

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 16))
        footer.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            footer,
            text="Local encrypted storage",
            font=("Arial", 11),
            text_color=TEXT_FAINT,
        ).grid(row=0, column=0, sticky="w")

        self.set_entries([])

    def set_entries(self, entries: list[tuple[int, str, str]], selected_index: int | None = None) -> None:
        self.selected_entry_index = selected_index
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self.entry_buttons.clear()

        self.count_var.set(f"{len(entries)} entr{'y' if len(entries) == 1 else 'ies'}")

        if not entries:
            empty = ctk.CTkFrame(
                self.list_frame,
                fg_color=CARD_BG,
                border_color=BORDER,
                border_width=1,
                corner_radius=16,
            )
            empty.grid(row=0, column=0, sticky="ew", padx=6, pady=20)
            ctk.CTkLabel(
                empty,
                text="No entries found",
                font=("Arial", 15, "bold"),
                text_color=TEXT_LIGHT,
            ).pack(pady=(22, 4))
            ctk.CTkLabel(
                empty,
                text="Create a login or change filters.",
                font=("Arial", 12),
                text_color=TEXT_MUTED,
                justify="center",
            ).pack(pady=(0, 22))
            return

        for row, (entry_index, website, username) in enumerate(entries):
            is_selected = entry_index == self.selected_entry_index
            card = ctk.CTkButton(
                self.list_frame,
                text=f"{website}\n{username}" if username else website,
                anchor="w",
                height=78,
                fg_color=PRIMARY_BLUE if is_selected else "transparent",
                hover_color=PRIMARY_BLUE_HOVER if is_selected else CARD_BG_ALT,
                text_color=TEXT_LIGHT,
                border_width=1 if is_selected else 0,
                border_color=PRIMARY_BLUE if is_selected else CARD_BG_ALT,
                command=lambda selected=entry_index: self._select_entry(selected),
            )
            card.grid(row=row, column=0, sticky="ew", padx=6, pady=6)
            self.entry_buttons.append(card)

    def _select_entry(self, index: int) -> None:
        self.selected_entry_index = index
        if self.on_entry_selected:
            self.on_entry_selected(index)
