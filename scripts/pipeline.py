import json, os, random, time
from datetime import datetime, timezone, timedelta
from pathlib import Path

JST = timezone(timedelta(hours=9))

PRICE_YEN = int(os.getenv("PRICE_YEN", "2000000"))
# 仮メトリクス（最初はダミーでOK。後で実データに差し替える）
def calc_metrics():
    # 返信率/面談化率/成立率のダミー（最初は一定で出してOK）
    reply = float(os.getenv("REPLY_RATE", "0.02"))
    meeting = float(os.getenv("MEETING_RATE", "0.005"))
    close = float(os.getenv("CLOSE_RATE", "0.10"))
    # cpaは仮：広告費 / 予約数（ここでは予約数= 面談数×0.6仮）
    spend = int(os.getenv("SPEND_YEN", "300000"))
    bookings = max(1, int(1000 * meeting * 0.6))
    cpa = spend / bookings
    return {
        "reply_rate": reply,
        "meeting_rate": meeting,
        "close_rate": close,
        "spend_yen": spend,
        "source": "simulation",
        "bookings_est": bookings,
        "cpa_yen": round(cpa, 2),
        "price_yen": PRICE_YEN
    }

def decide(metrics):
    # All inputs from calc_metrics currently rely on estimated bookings.
    return {"go": False, "reason": "試算専用。実予約と支出の照合待ち", "metrics": metrics}

def write_latest(decision):
    Path("docs").mkdir(parents=True, exist_ok=True)
    now = datetime.now(JST).strftime("%Y-%m-%d %H:%M JST")
    m = decision["metrics"]
    lines = [
        f"# Daily Report ({now})",
        "",
        f"- decision: {'GO' if decision['go'] else 'HOLD'}",
        f"- reason: {decision['reason']}",
        "",
        "## Simulation only",
        f"- reply_rate: {m['reply_rate']:.4f}",
        f"- meeting_rate: {m['meeting_rate']:.4f}",
        f"- close_rate: {m['close_rate']:.4f}",
        f"- spend_yen: {m['spend_yen']}",
        f"- bookings_est: {m['bookings_est']}",
        f"- cpa_yen: {m['cpa_yen']}",
        f"- price_yen: {m['price_yen']}",
        "",
        "## Next",
        "- 実績を照合する",
    ]
    Path("docs/latest.md").write_text("\n".join(lines), encoding="utf-8")

def main():
    metrics = calc_metrics()
    decision = decide(metrics)
    Path("reports").mkdir(parents=True, exist_ok=True)
    Path("reports/decision.json").write_text(json.dumps(decision, ensure_ascii=False, indent=2), encoding="utf-8")
    write_latest(decision)

if __name__ == "__main__":
    main()
