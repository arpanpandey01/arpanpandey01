# ARPAN.OS — setup

The profile README and its custom-rendered GIF assets live at the repository root.

## Daily transmission

The scheduled workflow is stored at `.github/workflows/daily-transmission.yml`. It updates the marked code snippet in `README.md` once per day (09:47 India time) and can also be run manually from **Actions → Refresh daily transmission**.

The workflow requires GitHub Actions to have read/write access to repository contents:

1. Open **Settings → Actions → General**.
2. Under **Workflow permissions**, allow read and write permissions if repository policy requires it.
3. Open **Actions → Refresh daily transmission → Run workflow** to test it.

Project repository links are intentionally omitted until the corresponding repositories are public, so no URLs are guessed.

The GIFs are custom-rendered animations, not AI-generated images. The README remains readable if external statistics services are temporarily unavailable.
