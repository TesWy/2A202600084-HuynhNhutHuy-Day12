# UI Deployment Notes

This folder contains a single-file static chat client for the VinBank AI Assistant.

## Open locally
- Open `ui/index.html` directly in a browser, or serve the folder with a static server.
- Example:

```bash
cd 06-lab-complete
python -m http.server 5500
```

Then open `http://localhost:5500/ui/`.

## Authentication
- The UI does not embed the backend API key.
- Users enter the `X-API-Key` value in the page at runtime.
- The value is stored only in `sessionStorage`, so it survives refreshes in the same tab but is not committed to the repository.

## GitHub Pages URL
- Expected public URL after pushing to `main`:
- `https://teswy.github.io/2A202600084-HuynhNhutHuy-Day12/ui/`
