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
    SUCCESS,
    TEXT_LIGHT,
    TEXT_MUTED,
    WARNING,
)
from src.utils.clipboard import copy_to_clipboard
from src.vault.password_generator import generate_password


class PasswordPanel(ctk.CTkFrame):
    """Right-side password generator panel."""

    def __init__(self, master, on_password_generated=None, on_status_message=None, get_clipboard_clear_seconds=None):
        super().__init__(master, fg_color=CARD_BG, border_color=BORDER, border_width=1, corner_radius=18)
        self.on_password_generated = on_password_generated
        self.on_status_message = on_status_message
        self.get_clipboard_clear_seconds = get_clipboard_clear_seconds or (lambda: 30)

        self.length_var = ctk.IntVar(value=24)
        self.generated_password_var = ctk.StringVar(value="")
        self.use_uppercase = ctk.BooleanVar(value=True)
        self.use_lowercase = ctk.BooleanVar(value=True)
        self.use_numbers = ctk.BooleanVar(value=True)
        self.use_symbols = ctk.BooleanVar(value=True)
        self.exclude_confusing = ctk.BooleanVar(value=True)

        self.build_ui()

    def build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=0)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=26, pady=(26, 20))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Password Generator",
            font=("Arial", 22, "bold"),
            text_color=TEXT_LIGHT,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text="Create strong website-ready passwords",
            font=("Arial", 12),
            text_color=TEXT_MUTED,
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.length_label = ctk.CTkLabel(
            self,
            text=f"Length: {self.length_var.get()}",
            font=("Arial", 13, "bold"),
            text_color=TEXT_MUTED,
        )
        self.length_label.grid(row=1, column=0, sticky="w", padx=26, pady=(0, 8))

        slider_row = ctk.CTkFrame(self, fg_color="transparent")
        slider_row.grid(row=2, column=0, sticky="ew", padx=26, pady=(0, 20))
        slider_row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(slider_row, text="8", text_color=TEXT_MUTED).grid(row=0, column=0, padx=(0, 10))
        self.length_slider = ctk.CTkSlider(
            slider_row,
            from_=8,
            to=64,
            number_of_steps=56,
            variable=self.length_var,
            command=self.update_length,
            progress_color=PRIMARY_BLUE,
            button_color=PRIMARY_BLUE,
            button_hover_color=PRIMARY_BLUE_HOVER,
        )
        self.length_slider.grid(row=0, column=1, sticky="ew")
        ctk.CTkLabel(slider_row, text="64", text_color=TEXT_MUTED).grid(row=0, column=2, padx=(10, 0))

        options = ctk.CTkFrame(self, fg_color=CARD_BG_ALT, corner_radius=14)
        options.grid(row=3, column=0, sticky="ew", padx=26, pady=(0, 20))
        options.grid_columnconfigure(0, weight=1)

        self._checkbox(options, "Include Uppercase (A-Z)", self.use_uppercase, 0)
        self._checkbox(options, "Include Lowercase (a-z)", self.use_lowercase, 1)
        self._checkbox(options, "Include Numbers (0-9)", self.use_numbers, 2)
        self._checkbox(options, "Include Symbols (!@#$%)", self.use_symbols, 3)
        self._checkbox(options, "Exclude Similar (0,O,1,l)", self.exclude_confusing, 4)

        ctk.CTkLabel(
            self,
            text="Generated Password",
            font=("Arial", 13, "bold"),
            text_color=TEXT_MUTED,
        ).grid(row=4, column=0, sticky="w", padx=26, pady=(0, 8))

        self.generated_entry = ctk.CTkEntry(
            self,
            textvariable=self.generated_password_var,
            placeholder_text="Generated password appears here",
            height=ENTRY_HEIGHT,
            fg_color=FIELD_BG,
            border_color=BORDER,
            text_color=TEXT_LIGHT,
        )
        self.generated_entry.grid(row=5, column=0, sticky="ew", padx=26, pady=(0, 14))

        self.strength_label = ctk.CTkLabel(
            self,
            text="Strength: Ready",
            text_color=TEXT_MUTED,
            font=("Arial", 13, "bold"),
        )
        self.strength_label.grid(row=6, column=0, sticky="w", padx=26, pady=(0, 8))

        self.strength_bar = ctk.CTkProgressBar(self, height=12, progress_color=PRIMARY_BLUE)
        self.strength_bar.set(0)
        self.strength_bar.grid(row=7, column=0, sticky="ew", padx=26, pady=(0, 22))

        button_row = ctk.CTkFrame(self, fg_color="transparent")
        button_row.grid(row=8, column=0, sticky="ew", padx=26, pady=(0, 26))
        button_row.grid_columnconfigure((0, 1), weight=1, uniform="generator_actions")

        ctk.CTkButton(
            button_row,
            text="Generate",
            height=BTN_HEIGHT,
            fg_color=PRIMARY_BLUE,
            hover_color=PRIMARY_BLUE_HOVER,
            command=self.generate,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=(0, 10))
        ctk.CTkButton(
            button_row,
            text="Use Password",
            height=BTN_HEIGHT,
            fg_color=CARD_BG_ALT,
            hover_color=DARK_BLUE,
            text_color=TEXT_LIGHT,
            command=self.use_password,
        ).grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=(0, 10))
        ctk.CTkButton(
            button_row,
            text="Copy Generated Password",
            height=BTN_HEIGHT,
            fg_color=CARD_BG_ALT,
            hover_color=DARK_BLUE,
            text_color=TEXT_LIGHT,
            command=self.copy_password,
        ).grid(row=1, column=0, columnspan=2, sticky="ew")

        self.generate(silent=True)

    def _checkbox(self, parent, text: str, variable: ctk.BooleanVar, row: int) -> None:
        ctk.CTkCheckBox(
            parent,
            text=text,
            variable=variable,
            text_color=TEXT_LIGHT,
            fg_color=PRIMARY_BLUE,
            hover_color=PRIMARY_BLUE_HOVER,
            command=self.generate,
        ).grid(row=row, column=0, sticky="w", padx=18, pady=(13 if row == 0 else 7, 13 if row == 4 else 7))

    def update_length(self, value) -> None:
        length = int(float(value))
        self.length_var.set(length)
        self.length_label.configure(text=f"Length: {length}")
        if self.generated_password_var.get():
            self.generate(silent=True)

    def generate(self, silent: bool = False) -> None:
        try:
            password = generate_password(
                length=self.length_var.get(),
                use_uppercase=self.use_uppercase.get(),
                use_lowercase=self.use_lowercase.get(),
                use_numbers=self.use_numbers.get(),
                use_symbols=self.use_symbols.get(),
                exclude_confusing=self.exclude_confusing.get(),
            )
        except ValueError as error:
            self._status(str(error))
            self.strength_label.configure(text="Strength: Check options", text_color=DANGER)
            self.strength_bar.set(0)
            return

        self.generated_password_var.set(password)
        label, score, color = self._strength(password)
        self.strength_label.configure(text=f"Strength: {label}", text_color=color)
        self.strength_bar.configure(progress_color=color)
        self.strength_bar.set(score)
        if not silent:
            self._status("Password generated.")

    def use_password(self) -> None:
        password = self.generated_password_var.get().strip()
        if not password:
            self._status("Generate a password first.")
            return
        if self.on_password_generated:
            self.on_password_generated(password)
        self._status("Password added to login form.")

    def copy_password(self) -> None:
        password = self.generated_password_var.get().strip()
        if not password:
            self._status("Generate a password first.")
            return
        copy_to_clipboard(password, self.get_clipboard_clear_seconds())
        self._status("Generated password copied.")

    def _strength(self, password: str) -> tuple[str, float, str]:
        length = len(password)
        has_upper = any(char.isupper() for char in password)
        has_lower = any(char.islower() for char in password)
        has_digit = any(char.isdigit() for char in password)
        has_symbol = any(not char.isalnum() for char in password)
        variety = sum([has_upper, has_lower, has_digit, has_symbol])

        if length >= 24 and variety >= 4:
            return "Excellent", 1.0, SUCCESS
        if length >= 18 and variety >= 3:
            return "Strong", 0.78, SUCCESS
        if length >= 12 and variety >= 2:
            return "Fair", 0.52, WARNING
        return "Weak", 0.25, DANGER

    def _status(self, message: str) -> None:
        if self.on_status_message:
            self.on_status_message(message)
