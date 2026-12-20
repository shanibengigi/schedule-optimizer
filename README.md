# Schedule Optimizer

**Build the best possible semester timetable at the Hebrew University of Jerusalem in seconds.**

Pick your courses, say what matters to you (days off, earliest and latest hours, times you're busy), and the app searches every valid combination of lectures and tutorials and shows you the top 3 schedules.

**Live demo:** https://schedule-optimizer-iota.vercel.app
> The backend runs on a free server that sleeps when idle, so the first request may take about 30 seconds.

<!-- Screenshot: save an image as docs/screenshot.png -->
![Screenshot](docs/screenshot.png)

---

## Features

- **Full HUJI catalog:** search all 5,629 courses of the 2026/27 academic year by name or number.
- **Your preferences:** choose days off, earliest start and latest end times, and block specific time slots (work, sports, anything).
- **Top 3 schedules:** every valid schedule is scored (number of days on campus, gaps between classes, hours outside your preferred window, days-off violations), and the 3 best are shown on a weekly grid.
- **Honest fallback:** if no conflict-free schedule exists, the app allows up to 3 overlaps, picks the schedules with the least overlap, and shows overlapping classes side by side with a clear warning.
- **Explains failures:** when no schedule is possible, it tells you which lectures or tutorials always collide with each other, or are fully covered by your blocked times.
- **Export to calendar:** one click downloads the schedule on screen as an `.ics` file with weekly recurring events for the whole semester, ready for Apple Calendar, Google Calendar or Outlook.
- **Remembers your choices:** courses and preferences are saved in the browser (`localStorage`), so a refresh never loses your work.
- **Works on phones:** on small screens the weekly grid scrolls sideways with the hours column pinned, so every class stays readable.

## Architecture

```
engine/            Generic constraint solver - knows nothing about universities
  model.py         TimeSlot, Option, Choice
  solver.py        Backtracking search with blocked times and a conflict budget
  scoring.py       Preferences, weights and the scoring function
  optimizer.py     Returns the top-k schedules
domains/huji.py    Translates Hebrew University data into engine objects
planner.py         Loads the local catalog and runs the engine
api.py             FastAPI backend
web/               React + Vite frontend (Hebrew, right-to-left)
catalog/           Compact local copy of the course catalog
tests/             pytest suite
```

The core idea is a clean split between a **generic engine** and a **domain layer**. The engine solves a classic constraint satisfaction problem: given a list of *choices* (for example "the tutorial group for Linear Algebra"), each with several *options* (specific groups with time slots), pick exactly one option per choice so that nothing overlaps, then rank the results. Only `domains/huji.py` knows what a HUJI course looks like, so the same engine can later power a different domain, such as **shift scheduling** for workplaces (planned).

**Deployment:** the FastAPI backend runs on Render and the React frontend on Vercel. Both redeploy automatically on every push to `main`.

## How I got the data

The university's course catalog (the Shnaton) has no public API or bulk download. While browsing the Shnaton website, I opened the browser's DevTools Network tab and noticed the site loads its data from an internal JSON API. From there I mapped out the endpoints I needed:

- `GET /api/faculties` lists the 22 faculties.
- `POST /api/courses/search-advanced` with a faculty code returns every course in that faculty, including its groups (but not their meeting times).
- `GET /api/courses/groups-with-sessions` returns the actual meeting times, and accepts several course IDs at once.

`download_catalog.py` uses these to download the whole catalog:

- Requests sessions in **batches of 10 course IDs** (larger batches were rejected by the server).
- **Retries** each failed request up to 3 times.
- **Resumes** where it stopped, skipping courses already downloaded.

The raw download was about **113 MB**, too large for a repository or a small server. `compact_catalog.py` keeps only the fields the app needs and writes a single **4.6 MB** file (`catalog/sessions.json`), so the deployed app never needs to call the university servers.

## Running locally

Requirements: Python 3.10+ and Node.js.

```bash
git clone https://github.com/shanibengigi/schedule-optimizer.git
cd schedule-optimizer

# Backend (http://127.0.0.1:8000)
pip install -r requirements.txt
python3 -m uvicorn api:app --reload
```

In a second terminal:

```bash
# Frontend (http://localhost:5173)
cd web
npm install
npm run dev
```

## Tests

```bash
python3 -m pytest
```

## Updating the catalog

The Shnaton is reachable only from the university network, so a VPN connection is needed. Run this before each semester:

```bash
python3 download_catalog.py
python3 compact_catalog.py
```

Then commit the updated `catalog/` folder. The app shows the date of the last update.

Also update the semester start and end dates in `SEMESTERS` at the top of `web/src/App.jsx`, which the calendar export uses.

## Tech stack

Python, FastAPI, pytest, React, Vite, Render, Vercel.