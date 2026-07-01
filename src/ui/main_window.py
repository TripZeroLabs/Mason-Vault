from pathlib import Path

import customtkinter as ctk

from src.ui import theme as theme_module
import src.ui.components.entry_list as entry_list_module
import src.ui.components.password_panel as password_panel_module
import src.ui.components.sidebar as sidebar_module
import src.ui.components.status_bar as status_bar_module
import src.ui.components.vault_form as vault_form_module
import src.ui.dialogs as dialogs_module
import src.ui.login_window as login_window_module

from src.config import APP_VERSION
from src.ui.components.entry_list import EntryList
from src.ui.components.password_panel import PasswordPanel
from src.ui.components.sidebar import Sidebar
from src.ui.components.status_bar import StatusBar
from src.ui.components.vault_form import VaultForm
from src.ui.dialogs import AboutDialog, HelpChatDialog, SettingsDialog
from src.ui.login_window import LoginWindow
from src.ui.theme import (
    APP_TITLE,
    CARD_BG_ALT,
    DARK_BG,
    MIN_HEIGHT,
    MIN_WIDTH,
    PRIMARY_BLUE,
    PRIMARY_BLUE_HOVER,
    TEXT_LIGHT,
    TEXT_MUTED,
    WINDOW_SIZE,
)
from src.utils.app_settings import AppSettings
from src.vault.models import VaultEntry
from src.vault.storage import VaultStorage


class MasonVaultApp(ctk.CTk):
    """Main Mason Vault desktop application window."""

    def __init__(self):
        super().__init__()

        self.data_directory = Path("data")
        self.settings = AppSettings.load(self.data_directory)
        self.current_theme = self.settings.theme
        self.apply_theme_runtime(self.current_theme)

        self.title(APP_TITLE)
        self.set_window_icon()
        self.geometry(self.get_startup_geometry())
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(fg_color=DARK_BG)
        self.protocol("WM_DELETE_WINDOW", self.handle_app_close)
        self.storage: VaultStorage | None = None
        self.entries: list[VaultEntry] = []
        self.selected_index: int | None = None
        self.search_text = ""
        self.category_filter = "All"
        self.is_unlocked = False
        self.auto_lock_minutes = self.settings.auto_lock_minutes
        self.clipboard_clear_seconds = self.settings.clipboard_clear_seconds
        self.auto_lock_job = None

        self.build_ui()
        self.refresh_sidebar()

    def set_window_icon(self) -> None:
        """Apply the official Mason Vault icon to the app window where supported."""
        icon_path = Path("assets/icons/mason-vault-icon.png")
        if not icon_path.exists():
            return
        try:
            import tkinter as tk
            self._window_icon = tk.PhotoImage(file=str(icon_path))
            self.iconphoto(True, self._window_icon)
        except Exception:
            pass

    def get_startup_geometry(self) -> str:
        """Restore the previous window size/position, or use a near-maximized desktop layout."""
        saved_geometry = getattr(self.settings, "window_geometry", "")
        if saved_geometry and "x" in saved_geometry:
            return saved_geometry

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        width = min(1850, max(MIN_WIDTH, screen_width - 80))
        height = min(1040, max(MIN_HEIGHT, screen_height - 80))
        x = max(20, int((screen_width - width) / 2))
        y = max(20, int((screen_height - height) / 2))
        return f"{width}x{height}+{x}+{y}"

    def save_window_state(self) -> None:
        """Persist the current window geometry so Mason Vault opens how the user left it."""
        try:
            self.update_idletasks()
            self.settings.window_geometry = self.geometry()
            self.settings.theme = self.current_theme
            self.settings.auto_lock_minutes = self.auto_lock_minutes
            self.settings.clipboard_clear_seconds = self.clipboard_clear_seconds
            self.settings.save(self.data_directory)
        except Exception:
            pass

    def handle_app_close(self) -> None:
        self.save_window_state()
        self.destroy()

    def build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.sidebar = Sidebar(
            self,
            on_new_entry=self.handle_new_entry,
            on_search=self.handle_search,
            on_category_selected=self.handle_category_selected,
            on_settings=self.open_settings,
            on_about=self.open_about,
            on_help=self.open_help_chat,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.entry_list = EntryList(
            self,
            on_entry_selected=self.handle_entry_selected,
        )
        self.entry_list.grid(row=0, column=1, sticky="nsew")

        content = ctk.CTkFrame(self, fg_color=DARK_BG, corner_radius=0)
        content.grid(row=0, column=2, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=1)

        self.build_header(content)

        workspace = ctk.CTkFrame(content, fg_color="transparent")
        workspace.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 28))
        workspace.grid_columnconfigure(0, weight=7, uniform="workspace")
        workspace.grid_columnconfigure(1, weight=4, uniform="workspace")
        workspace.grid_rowconfigure(0, weight=1)

        self.status_bar = StatusBar(self)
        self.status_bar.grid(row=1, column=0, columnspan=3, sticky="ew")

        self.vault_form = VaultForm(
            workspace,
            on_save=self.handle_save_entry,
            on_delete=self.handle_delete_entry,
            on_generate_request=self.handle_generate_request,
            on_status_message=self.handle_status_message,
            get_clipboard_clear_seconds=self.get_clipboard_clear_seconds,
        )
        self.vault_form.grid(row=0, column=0, sticky="nsew", padx=(0, 16))

        self.password_panel = PasswordPanel(
            workspace,
            on_password_generated=self.handle_password_generated,
            on_status_message=self.handle_status_message,
            get_clipboard_clear_seconds=self.get_clipboard_clear_seconds,
        )
        self.password_panel.grid(row=0, column=1, sticky="nsew", padx=(16, 0))

    def build_header(self, parent) -> None:
        header = ctk.CTkFrame(parent, fg_color=CARD_BG_ALT, height=128, corner_radius=20, border_width=1, border_color=PRIMARY_BLUE)
        header.grid(row=0, column=0, sticky="ew", padx=22, pady=(20, 18))
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)

        try:
            from PIL import Image
            logo_image = ctk.CTkImage(
                light_image=Image.open("assets/icons/mason-vault-icon.png"),
                dark_image=Image.open("assets/icons/mason-vault-icon.png"),
                size=(76, 76),
            )
            mark = ctk.CTkLabel(header, image=logo_image, text="")
        except Exception:
            mark = ctk.CTkLabel(
                header,
                text="MV",
                font=("Arial", 24, "bold"),
                text_color="#FFFFFF",
                fg_color=PRIMARY_BLUE,
                width=76,
                height=76,
                corner_radius=14,
            )
        mark.grid(row=0, column=0, rowspan=2, sticky="w", padx=(26, 20), pady=26)

        title_block = ctk.CTkFrame(header, fg_color="transparent")
        title_block.grid(row=0, column=1, sticky="sw", pady=(26, 0))

        ctk.CTkLabel(
            title_block,
            text="Mason Vault",
            font=("Arial", 36, "bold"),
            text_color=TEXT_LIGHT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Secure. Private. Yours.  •  Local-first encrypted credential management",
            font=("Arial", 13),
            text_color=TEXT_MUTED,
        ).grid(row=1, column=1, sticky="nw", pady=(2, 26))

        pill = ctk.CTkFrame(header, fg_color=DARK_BG, corner_radius=15, border_width=1, border_color=PRIMARY_BLUE)
        pill.grid(row=0, column=2, rowspan=2, sticky="e", padx=(18, 24), pady=36)
        ctk.CTkButton(
            pill,
            text="🔒  Lock Vault",
            width=130,
            height=38,
            fg_color=PRIMARY_BLUE,
            hover_color=PRIMARY_BLUE_HOVER,
            command=self.lock_vault,
        ).pack(padx=10, pady=10)

    def show_unlock_screen(self) -> None:
        LoginWindow(
            self,
            data_directory=self.data_directory,
            on_unlocked=self.unlock_vault,
        )

    def unlock_vault(self, storage: VaultStorage) -> None:
        self.storage = storage
        self.entries = self.storage.load_entries()
        self.is_unlocked = True
        self.selected_index = None
        self.vault_form.clear()
        if self.category_filter in {"Personal", "Work", "Finance", "Social"}:
            self.vault_form.set_category(self.category_filter)
        self.refresh_sidebar()
        self.status_bar.set_message(f"Vault unlocked • Master password encryption active • {APP_VERSION}")
        self.reset_auto_lock_timer()

    def lock_vault(self) -> None:
        if not self.is_unlocked:
            self.status_bar.set_message("Vault is already locked.", state="info")
            self.show_unlock_screen()
            return

        self.storage = None
        self.entries = []
        self.selected_index = None
        self.is_unlocked = False
        self.vault_form.clear()
        self.refresh_sidebar()
        self.status_bar.set_message("Vault locked.", state="info")
        self.cancel_auto_lock_timer()
        self.show_unlock_screen()

    def require_unlocked(self) -> bool:
        if self.is_unlocked and self.storage is not None:
            return True

        self.status_bar.set_message("Unlock the vault first.", state="error")
        self.show_unlock_screen()
        return False

    def handle_new_entry(self) -> None:
        self.reset_auto_lock_timer()
        if not self.require_unlocked():
            return
        self.selected_index = None
        self.vault_form.clear()
        if self.category_filter in {"Personal", "Work", "Finance", "Social"}:
            self.vault_form.set_category(self.category_filter)
        self.refresh_sidebar()
        self.status_bar.set_message("New entry ready.", state="info")

    def handle_search(self, search_text: str) -> None:
        self.search_text = search_text.lower()
        self.refresh_sidebar()

    def handle_category_selected(self, category: str) -> None:
        self.category_filter = category
        if hasattr(self, "sidebar"):
            self.sidebar.set_active_category(category)
        self.refresh_sidebar()
        self.status_bar.set_message(f"Showing {category} entries." if category != "All" else "Showing all entries.", state="info")

    def handle_entry_selected(self, index: int) -> None:
        self.reset_auto_lock_timer()
        if not self.require_unlocked():
            return
        if index < 0 or index >= len(self.entries):
            return
        self.selected_index = index
        self.vault_form.load_entry(self.entries[index])
        self.refresh_sidebar()
        self.status_bar.set_message(f"Loaded {self.entries[index].website}.")

    def handle_save_entry(self, entry: VaultEntry) -> None:
        self.reset_auto_lock_timer()
        if not self.require_unlocked():
            return
        if self.selected_index is None:
            self.entries.append(entry)
            self.selected_index = len(self.entries) - 1
            message = "Entry saved."
        else:
            self.entries[self.selected_index] = entry
            message = "Entry updated."

        assert self.storage is not None
        self.storage.save_entries(self.entries)

        # Keep the saved item visible immediately after saving.
        self.search_text = ""
        if hasattr(self, "sidebar"):
            self.sidebar.set_search_text("")
        if entry.category in {"Personal", "Work", "Finance", "Social"}:
            self.category_filter = entry.category
            if hasattr(self, "sidebar"):
                self.sidebar.set_active_category(entry.category)

        self.entries = self.storage.load_entries()
        self.refresh_sidebar()
        self.vault_form.load_entry(self.entries[self.selected_index])
        self.status_bar.set_message(message)

    def handle_delete_entry(self) -> None:
        self.reset_auto_lock_timer()
        if not self.require_unlocked():
            return
        if self.selected_index is None:
            self.status_bar.set_message("No entry selected to delete.", state="error")
            return

        deleted = self.entries.pop(self.selected_index)
        self.storage.save_entries(self.entries)
        self.selected_index = None
        self.vault_form.clear()
        self.refresh_sidebar()
        self.status_bar.set_message(f"Deleted {deleted.website}.")

    def handle_generate_request(self) -> None:
        self.password_panel.generate()
        self.password_panel.use_password()

    def handle_password_generated(self, password: str) -> None:
        self.vault_form.set_password(password)
        self.status_bar.set_message("Generated password added to form.")

    def reset_auto_lock_timer(self) -> None:
        self.cancel_auto_lock_timer()
        if self.is_unlocked:
            self.auto_lock_job = self.after(
                self.auto_lock_minutes * 60 * 1000,
                self.auto_lock_due_to_inactivity,
            )

    def cancel_auto_lock_timer(self) -> None:
        if self.auto_lock_job is not None:
            try:
                self.after_cancel(self.auto_lock_job)
            except Exception:
                pass
            self.auto_lock_job = None

    def auto_lock_due_to_inactivity(self) -> None:
        if self.is_unlocked:
            self.lock_vault()

    def get_clipboard_clear_seconds(self) -> int:
        return self.clipboard_clear_seconds

    def open_about(self) -> None:
        AboutDialog(self)

    def open_help_chat(self) -> None:
        HelpChatDialog(self)

    def open_settings(self) -> None:
        SettingsDialog(
            self,
            current_theme=self.current_theme,
            auto_lock_minutes=self.auto_lock_minutes,
            clipboard_seconds=self.clipboard_clear_seconds,
            on_save=self.apply_settings,
            on_lock_now=self.lock_vault,
        )

    def apply_settings(self, theme: str, auto_lock_minutes: int, clipboard_seconds: int) -> None:
        previous_selected_index = self.selected_index
        previous_entries = list(self.entries)

        self.current_theme = theme
        self.auto_lock_minutes = auto_lock_minutes
        self.clipboard_clear_seconds = clipboard_seconds
        self.settings = AppSettings(
            theme=theme,
            auto_lock_minutes=auto_lock_minutes,
            clipboard_clear_seconds=clipboard_seconds,
            window_geometry=self.geometry(),
        )
        self.settings.save(self.data_directory)

        self.apply_theme_runtime(theme)
        self.rebuild_ui_after_theme_change(previous_entries, previous_selected_index)
        self.status_bar.set_message(
            f"Settings saved • Theme: {theme} • Auto-lock: {auto_lock_minutes} min • Clipboard clear: {clipboard_seconds}s",
            state="success",
        )
        self.reset_auto_lock_timer()

    def apply_theme_runtime(self, theme: str) -> None:
        palette = theme_module.apply_app_theme(theme)
        modules = [
            theme_module,
            sidebar_module,
            entry_list_module,
            vault_form_module,
            password_panel_module,
            status_bar_module,
            dialogs_module,
            login_window_module,
        ]
        for module in modules:
            for name, value in palette.items():
                setattr(module, name, value)
        globals().update(palette)

    def rebuild_ui_after_theme_change(
        self,
        previous_entries: list[VaultEntry],
        previous_selected_index: int | None,
    ) -> None:
        for child in self.winfo_children():
            child.destroy()

        self.configure(fg_color=DARK_BG)
        self.entries = previous_entries
        self.selected_index = previous_selected_index if previous_selected_index is not None and previous_selected_index < len(self.entries) else None
        self.build_ui()
        self.refresh_sidebar()
        if self.selected_index is not None:
            self.vault_form.load_entry(self.entries[self.selected_index])

    def handle_status_message(self, message: str) -> None:
        if hasattr(self, "status_bar"):
            self.status_bar.set_message(message)

    def refresh_sidebar(self) -> None:
        filtered_entries: list[tuple[int, str, str]] = []
        counts = {"All": len(self.entries), "Personal": 0, "Work": 0, "Finance": 0, "Social": 0}

        for entry in self.entries:
            entry_category = getattr(entry, "category", "Personal") or "Personal"
            if entry_category in counts:
                counts[entry_category] += 1

        for index, entry in enumerate(self.entries):
            haystack = f"{entry.website} {entry.username} {getattr(entry, 'category', '')}".lower()
            entry_category = getattr(entry, "category", "Personal") or "Personal"
            if self.category_filter != "All" and entry_category != self.category_filter:
                continue
            if self.search_text and self.search_text not in haystack:
                continue
            username_line = f"{entry.username}  •  {entry_category}" if entry.username else entry_category
            filtered_entries.append((index, entry.website, username_line))

        self.sidebar.set_active_category(self.category_filter)
        self.sidebar.set_category_counts(counts)
        if hasattr(self, "entry_list"):
            self.entry_list.set_entries(filtered_entries, selected_index=self.selected_index)
