
from datetime import datetime, timezone
from pathlib import Path

README_PATH = Path("README.md")

START_MARKER = "<!-- DAILY_TRANSMISSION_START -->"
END_MARKER = "<!-- DAILY_TRANSMISSION_END -->"

SNIPPETS = [
    "constexpr int square(int n) { return n * n; }",
    "const auto isEven = [](int n) { return n % 2 == 0; };",
    "for (int i = 0; i < n; ++i) { process(i); }",
    "int mid = left + (right - left) / 2;",
    "const int answer = *max_element(v.begin(), v.end());",
    "unordered_map<int, int> frequency;",
    "sort(v.begin(), v.end());"
]


def update_readme():
    if not README_PATH.exists():
        raise FileNotFoundError("README.md not found")

    content = README_PATH.read_text(encoding="utf-8")

    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError("Daily transmission markers are missing")

    start = content.index(START_MARKER) + len(START_MARKER)
    end = content.index(END_MARKER, start)

    day = datetime.now(timezone.utc).timetuple().tm_yday
    snippet = SNIPPETS[(day - 1) % len(SNIPPETS)]

    replacement = (
        "\n\n```cpp\n"
        + snippet
        + "\n```\n\n"
    )

    updated = content[:start] + replacement + content[end:]

    README_PATH.write_text(updated, encoding="utf-8")
    print(f"Daily transmission updated: {snippet}")


if __name__ == "__main__":
    update_readme()
