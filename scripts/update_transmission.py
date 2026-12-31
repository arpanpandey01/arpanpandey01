from datetime import datetime, timezone
from pathlib import Path

README_PATH = Path("README.md")

START_MARKER = "<!-- DAILY_TRANSMISSION_START -->"
END_MARKER = "<!-- DAILY_TRANSMISSION_END -->"

TRANSMISSIONS = [
    "while (learning) { keep_building(); }",
    "if (challenge) solve(challenge);",
    "debugging today, improving tomorrow.",
    "const progress = consistency + patience;",
    "return curiosity ? exploration : repetition;",
    "for (;;) { learn(); build(); improve(); }",
    "// Small steps. Long-term execution.",
]


def get_daily_transmission():
    day = datetime.now(timezone.utc).timetuple().tm_yday
    return TRANSMISSIONS[day % len(TRANSMISSIONS)]


def update_readme():
    if not README_PATH.exists():
        raise FileNotFoundError("README.md not found.")

    content = README_PATH.read_text(encoding="utf-8")

    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError("Daily transmission markers are missing from README.md.")

    start = content.index(START_MARKER) + len(START_MARKER)
    end = content.index(END_MARKER)

    if start > end:
        raise ValueError("Daily transmission markers are in the wrong order.")

    transmission = get_daily_transmission()

    updated_content = (
        content[:start]
        + "\n\n```text\n"
        + transmission
        + "\n```\n\n"
        + content[end:]
    )

    README_PATH.write_text(updated_content, encoding="utf-8")
    print("Daily transmission updated successfully.")


if __name__ == "__main__":
    update_readme()
