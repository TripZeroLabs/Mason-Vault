import secrets
import string

SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?"
CONFUSING_CHARACTERS = "0O1lI"


def _remove_confusing_characters(characters: str) -> str:
    for char in CONFUSING_CHARACTERS:
        characters = characters.replace(char, "")
    return characters


def get_character_groups(
    use_uppercase: bool = True,
    use_lowercase: bool = True,
    use_numbers: bool = True,
    use_symbols: bool = True,
    exclude_confusing: bool = True,
) -> list[str]:
    groups: list[str] = []

    if use_uppercase:
        groups.append(string.ascii_uppercase)
    if use_lowercase:
        groups.append(string.ascii_lowercase)
    if use_numbers:
        groups.append(string.digits)
    if use_symbols:
        groups.append(SYMBOLS)

    if exclude_confusing:
        groups = [_remove_confusing_characters(group) for group in groups]
        groups = [group for group in groups if group]

    return groups


def generate_password(
    length: int = 16,
    use_uppercase: bool = True,
    use_lowercase: bool = True,
    use_numbers: bool = True,
    use_symbols: bool = True,
    exclude_confusing: bool = True,
) -> str:
    """Generate a secure password using selected rules.

    Guarantees at least one character from each selected group when possible.
    """
    groups = get_character_groups(
        use_uppercase=use_uppercase,
        use_lowercase=use_lowercase,
        use_numbers=use_numbers,
        use_symbols=use_symbols,
        exclude_confusing=exclude_confusing,
    )

    if not groups:
        raise ValueError("Select at least one password option.")

    if length < len(groups):
        raise ValueError("Password length is too short for the selected options.")

    all_characters = "".join(groups)
    password_chars = [secrets.choice(group) for group in groups]
    password_chars.extend(secrets.choice(all_characters) for _ in range(length - len(password_chars)))

    secrets.SystemRandom().shuffle(password_chars)
    return "".join(password_chars)
