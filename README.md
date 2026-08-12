# ICT Trading Journal — Hunter Edition

A local-first Windows desktop trading journal built for ICT-style trading with slight personal modifications.
English UI, Persian-capable notes, automated R calculation, tags, screenshots, and full export support
for future data mining.

## Features

- Modern CustomTkinter UI with **Light / Dark** themes
- Structured database (SQLite via SQLAlchemy)
- Full ICT checklist (Bias, SMT, SMM, SMR, FVG, OB, risk rules...)
- Auto RR & R calculation from Entry / SL / TP / Exit
- Tag system (multiple tags per trade)
- Up to 3 screenshots per trade (Bias / Structure / Entry)
- Journal list with search, filters, sorting
- Dashboard with performance stats
- Export to Excel / CSV / JSON + full backup

## Quick start
```bash
pip install -r requirements.txt
python main.py
```

## Project structure
```bash
    ICT_Journal/
    ├── main.py              # entry point
    ├── requirements.txt
    ├── README.md
    ├── icon.ico
    ├── core/
    │   ├── database.py      # engine / session
    │   ├── models.py        # SQLAlchemy models
    │   ├── calculations.py  # R / RR / PnL logic
    │   ├── export.py        # Excel / CSV / JSON export
    │   └── theme.py         # theme + settings persistence
    └── ui/
        ├── main_window.py   # sidebar + navigation
        ├── dashboard.py
        ├── trade_form.py
        ├── journal_list.py
        └── widgets.py       # shared UI helpers
```

## Roadmap
    Phase 2: advanced analytics dashboard & charts
    Phase 3: data-mining routines, pattern scoring, AI summaries

## Notes
    All data is stored locally in data/trading_journal.db
    Screenshots are saved under data/screenshots/
    Persian notes are fully supported in reason / notes / emotion fields
