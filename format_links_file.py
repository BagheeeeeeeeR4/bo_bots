# format_links_overwrite.py
# Reads an existing text file with links, formats them one per line separated by dashes,
# and overwrites the same file with the new formatted version.

def format_links_in_place(filename):
    try:
        # Read the file contents
        with open(filename, "r", encoding="utf-8") as f:
            text = f.read()

        separator = "-" * 60

        # Split by lines and clean up
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        formatted_lines = []
        for line in lines:
            # Skip separator lines if they already exist
            if line == separator:
                continue

            formatted_lines.append(line)
            # Only add a separator if it's not already right after this line
            formatted_lines.append(separator)

        # Remove trailing separator if it’s the last line
        if formatted_lines and formatted_lines[-1] == separator:
            formatted_lines.pop()

        # Join everything nicely
        formatted_text = "\n".join(formatted_lines)

        # Overwrite the same file
        with open(filename, "w", encoding="utf-8") as f:
            f.write(formatted_text)

        print(f"✅ '{filename}' formatted successfully (no duplicate separators).")

    except FileNotFoundError:
        print(f"❌ File '{filename}' not found. Please check the name and try again.")


if __name__ == "__main__":
    filename = "format_links_file.txt"
    format_links_in_place(filename)