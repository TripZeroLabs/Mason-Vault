from src.ui.theme import setup_theme
from src.ui.main_window import MasonVaultApp
from src.ui.splash_screen import SplashScreen


def show_main_app(app, splash):
    splash.destroy()
    app.deiconify()
    app.after(300, app.show_unlock_screen)


if __name__ == "__main__":
    setup_theme()

    app = MasonVaultApp()
    app.withdraw()

    splash = SplashScreen(app)

    app.after(2200, lambda: show_main_app(app, splash))
    app.mainloop()