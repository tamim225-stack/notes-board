# Notes Board

A cork board of sticky notes you can install like an app on your phone or computer. It works offline.

**Open or install it:** https://tamim225-stack.github.io/notes-board/

- Each sticky note shows its title; tap it to read or edit the whole note.
- Group notes (type a group name in a note, or use **+ New group**), and search across all of them.
- Pull a note off its pin to tear it off. The pin stays for 7 days: tap it to bring the note back, or pull the pin away to delete the note for good.
- Customize (tap the **Notes** title): note size and position, board colour or picture (cork, wood, plain or your own photo), and the look of the search box, groups and New button.
- Keys: **N** new note, **/** search, **Enter** in the title jumps to the text, **Ctrl+Enter** or **Esc** saves and closes.

## Install it

- **Windows (Chrome or Edge):** open the link and click the **Install** icon in the address bar.
- **Android (Chrome):** open the link, tap **⋮ → Add to Home screen → Install**.
- **iPhone/iPad (Safari):** tap **Share → Add to Home Screen**.

Your notes stay on each device (in the browser's storage) and are not synced between devices.

## Files

| File | What it is |
|---|---|
| `index.html` | The whole app (HTML, CSS and JavaScript in one file) |
| `assets/` | Board pictures (cork, wood) and the sticky-note photos |
| `manifest.webmanifest` | App name, icons and colours used when it's installed |
| `sw.js` | Service worker that saves the app (and its fonts) on the device for offline use |
| `icons/` | App icons |
| `tools/make_icons.py` | Redraws the icons from the board pictures (needs Pillow) |
| `tools/extract_assets.py` | One-time helper that moved the pictures out of the original single-file version |

## Run it locally

```powershell
python -m http.server 8769 --bind 127.0.0.1
```

Then open http://localhost:8769. The offline worker only runs over `https://` or on `localhost`.

## Publishing an update

After changing files, raise `VERSION` in `sw.js` (for example to `notes-board-v2`). Installed copies then fetch the new version the next time they're online.
