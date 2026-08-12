import json
from pathlib import Path

import pandas as pd


def export_trades(trades, out_dir, fmt="csv"):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(trades)

    if fmt == "csv":
        path = out_dir / "trades_export.csv"
        df.to_csv(path, index=False, encoding="utf-8-sig")
    elif fmt == "excel":
        path = out_dir / "trades_export.xlsx"
        df.to_excel(path, index=False)
    elif fmt == "json":
        path = out_dir / "trades_export.json"
        path.write_text(json.dumps(trades, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        raise ValueError("unsupported format")

    return str(path)
