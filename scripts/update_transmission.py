from datetime import datetime, timezone
from pathlib import Path

# Curated snippets rotate by day-of-year, so the same day always shows the same item.
SNIPPETS = [
    ("cpp", "// Prefer clear invariants over clever code.\nfor (const auto& item : input) {\n    process(item);\n}"),
    ("python", "# Make the simple case easy to understand.\nresults = [transform(item) for item in items]"),
    ("cpp", "// Data structures are choices about trade-offs.\nstd::unordered_map<std::string, int> frequency;"),
    ("python", "# Small experiments make better assumptions.\nfor experiment in experiments:\n    measure(experiment)"),
    ("cpp", "// Keep ownership and lifetime visible.\nauto result = build(input);"),
    ("python", "# Validate your assumptions early.\nassert dataset is not None"),
    ("cpp", "// First make it correct; then make it fast.\nif (is_valid(state)) {\n    update(state);\n}"),
]

def main():
    # Use UTC date for a stable schedule independent of runner timezone.
    today = datetime.now(timezone.utc).timetuple().tm_yday
    language, snippet = SNIPPETS[(today - 1) % len(SNIPPETS)]
    readme_path = Path("README.md")
    readme = readme_path.read_text(encoding="utf-8")
    start = "<!-- DAILY_TRANSMISSION_START -->"
    end = "<!-- DAILY_TRANSMISSION_END -->"
    if start not in readme or end not in readme:
        raise SystemExit("Daily transmission markers are missing from README.md")
    block = f"{start}\n```{language}\n{snippet}\n```\n{end}"
    before, rest = readme.split(start, 1)
    _, after = rest.split(end, 1)
    readme_path.write_text(before + block + after, encoding="utf-8")

if __name__ == "__main__":
    main()
