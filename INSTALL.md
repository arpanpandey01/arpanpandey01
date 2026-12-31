# ARPAN orbit setup

Copy these files into the root of `arpanpandey01/arpanpandey01`:

- `.github/workflows/update-orbit.yml`
- `scripts/update_orbit.py`
- `assets/arpan-orbit.gif`
- `requirements.txt` (optional for local runs; GitHub Actions installs the dependencies itself)

In `README.md`, replace the old hero image with:

```html
<div align="center">
  <img src="assets/arpan-orbit.gif" alt="AP orbital developer system" width="100%">
</div>
```

The GIF is an illustrative starter preview with an intentionally empty, unbranded centre and sample planets/repositories.
After the workflow runs, GitHub Actions replaces it with data fetched from the public GitHub
repositories and recent public PushEvents for `arpanpandey01`.

The workflow polls every 30 minutes. GitHub Actions scheduled workflows can be delayed during
busy periods. Recent push activity is limited to activity visible through GitHub's public Events API.
