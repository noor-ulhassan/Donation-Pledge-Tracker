"""Practice only, not part of the app: check input before using it."""


def check_pages(pages_text):
    """Return the page count as a number, or raise ValueError with a helpful message."""
    if pages_text.strip() == "":
        raise ValueError("Enter the number of pages.")

    try:
        pages = int(pages_text)
    except ValueError:
        raise ValueError("Pages must be a whole number, such as 250.")

    if pages > 5000:
        raise ValueError("A book cannot have more than 5000 pages.")

    return pages


def try_to_add(pages_text):
    """Plays the part of a button click."""
    try:
        pages = check_pages(pages_text)
    except ValueError as error:
        print(f"Typed {pages_text!r}: refused. {error}")
        return

    print(f"Typed {pages_text!r}: accepted. {pages} pages would be saved here.")


if __name__ == "__main__":
    try_to_add("250")
    try_to_add("")
    try_to_add("many")
    try_to_add("5000")
    try_to_add("5001")
