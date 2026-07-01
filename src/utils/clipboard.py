from threading import Timer

import pyperclip


def copy_to_clipboard(text: str, clear_after_seconds: int = 30) -> None:
    """
    Copy text to the system clipboard and clear it after a short delay.

    The clipboard is only cleared if it still contains the same sensitive value,
    so newer clipboard content is not erased.
    """
    pyperclip.copy(text)
    Timer(clear_after_seconds, clear_clipboard_if_matches, args=(text,)).start()


def clear_clipboard_if_matches(text: str) -> None:
    """
    Clear the clipboard only if it still contains the sensitive value.
    """
    try:
        if pyperclip.paste() == text:
            pyperclip.copy("")
    except Exception:
        pass
