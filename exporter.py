import pandas as pd
import json
import io


def export_data(df: pd.DataFrame, fmt: str):
    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")

    if fmt == "csv":
        buf = io.StringIO()
        df.to_csv(buf, index=False)
        return buf.getvalue().encode("utf-8"), f"scraped_{timestamp}.csv", "text/csv"

    elif fmt == "json":
        data = json.dumps(df.to_dict(orient="records"), indent=2, ensure_ascii=False)
        return data.encode("utf-8"), f"scraped_{timestamp}.json", "application/json"

    elif fmt == "excel":
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Data")
        return buf.getvalue(), f"scraped_{timestamp}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
