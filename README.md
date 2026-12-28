# Project-FreeGames-Api

> **An API that tracks free games.**  
> It scans the stores, collects current giveaways, and writes the result to clean JSON files.

<p>
  <img src="https://img.shields.io/badge/python-3.13%2B-blue?logo=python&logoColor=white" alt="Python 3.13+">
  <img src="https://img.shields.io/badge/stores-3-7c3aed" alt="3 stores">
  <img src="https://img.shields.io/badge/output-JSON-orange" alt="JSON output">
</p>

## What it does

- Scans **Epic Games**, **Steam**, and **GOG** for free games.
- Uses your region (country, language, currency) for store queries.
- Writes one JSON file for all games, with prices and expiration times.
- Keeps simple statistics for scans, prices, and scan times.
- Sends errors to ntfy if you set it up.

## Quick start

1. **Install the dependencies.**

   ```bash
   uv sync
   ```

   Or with `pip`:

   ```bash
   pip install -r requirements.txt
   ```

2. **Create your config.**

   ```bash
   cp config.ini.example config.ini
   ```

3. **Run the scanner.**

   ```bash
   uv run launcher.py
   ```

   Or use the virtual environment directly:

   ```bash
   .venv/Scripts/python.exe launcher.py
   ```

The scanner creates these folders from the config: `output/`, `output/public/` and `cache/`.

## Config

`config.ini` has these sections.

### `[general]`

| Key | Default | Meaning |
| --- | --- | --- |
| `enabled` | `true` | When `false`, the scanner does nothing and exits. |
| `error_tries` | `3` | How many times the scanner tries each store. Must be 1 or more. |
| `public_games` | `true` | Also writes `games.json` to the public output folder. |
| `public_info` | `true` | Also writes `status.json` and `statistics.json` to the public output folder. |
| `api_status_message` | empty | Default status message. |

### `[location]` (optional)

Sets the region for the store queries. Missing keys use the defaults.

| Key | Default | Meaning |
| --- | --- | --- |
| `country_code` | `DE` | Country code, for example `US` or `GB`. |
| `locale` | `de-DE` | Language and country, for example `en-US`. |
| `currency_code` | `EUR` | Currency code, for example `USD` or `GBP`. |

The price currency comes from the store. The `currency_code` value sets the symbol for GOG prices.

### `[destinations]`

| Key | Meaning |
| --- | --- |
| `output_folder` | Folder for the private output files. |
| `public_output_folder` | Folder for the public output files, for example to serve with nginx. |
| `cache_folder` | Folder for cache and backup files. |

### `[statistics]`

| Key | Meaning |
| --- | --- |
| `update_statistics` | When `true`, updates `statistics.json` after each run. |
| `public_statistics` | When `true`, also writes `statistics.json` to the public output folder. |

### `[ntfy]` (optional)

Sends errors to an [ntfy](https://ntfy.sh) topic.

| Key | Meaning |
| --- | --- |
| `url` | Topic URL. Leave empty to disable. |
| `token` | Bearer token, if the topic needs one. |

## Output files

The scanner writes these files to `output_folder`:

| File | Content |
| --- | --- |
| `games.json` | A list of free games. |
| `status.json` | `last_scan` (UTC time), `successfully` (true or false) and `message`. |
| `statistics.json` | Scan counts, total and maximum prices, scan times and all seen games. |
| `error.log` | Warnings and errors. |
| `status_message.txt` | A copy of the current status message. |

If `public_games`, `public_info` or `public_statistics` is `true`, the matching files are also written to `public_output_folder`.

### Example game

```json
{
    "name": "Bounty Train",
    "description": "Be prepared to conquer the Wild West on rails!",
    "link": "https://www.gog.com/en/game/bounty_train",
    "image": "https://images.gog-statics.com/example.png",
    "expiration": "2026-10-05T13:00:59+00:00",
    "normal_price": "9.99€",
    "shop": "gog"
}
```

Each game has `name`, `description`, `link`, `image`, `expiration`, `normal_price` and `shop`.  
`image` and `expiration` can be `null`.

## Command line

Set the status message:

```bash
uv run launcher.py --set-message "Back soon"
```

The command saves the message to `status.json` and exits.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | The scan worked, or the scanner is disabled. |
| `1` | All stores failed, or an unexpected error occurred. The old `games.json` is kept. |
| `130` | The run was stopped with Ctrl+C. |

## Notes

- The scanner retries a failed store `error_tries` times. It waits 180 seconds between tries.
- A scan counts as successful when at least one store works.
- The scanner runs a single process. To run it on a schedule, use cron, a systemd timer or Task Scheduler.
