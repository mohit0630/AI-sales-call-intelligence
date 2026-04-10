import sqlite3
import json
import os
from datetime import datetime

DB_PATH = "data/calls.db"


def init_database():
    os.makedirs("data", exist_ok=True)
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS calls (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            filename            TEXT NOT NULL,
            rep_name            TEXT,
            transcript          TEXT NOT NULL,
            language            TEXT,
            sentiment           TEXT,
            sentiment_score     INTEGER,
            sales_score         INTEGER,
            win_probability     INTEGER,
            deal_risk_level     TEXT,
            call_outcome        TEXT,
            call_summary        TEXT,
            objections          TEXT,
            buying_signals      TEXT,
            competitor_mentions TEXT,
            suggestions         TEXT,
            next_best_action    TEXT,
            listening_score     INTEGER,
            empathy_score       INTEGER,
            product_knowledge   INTEGER,
            closing_attempt     BOOLEAN,
            talk_rep            INTEGER,
            talk_customer       INTEGER,
            outcome_agreed      TEXT,
            outcome_not_agreed  TEXT,
            key_turning_point   TEXT,
            email_subject       TEXT,
            email_body          TEXT,
            created_at          TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("Database initialized successfully.")


def save_call(filename: str, transcript: str, insights: dict, rep_name: str = "Unknown") -> int:
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    rep    = insights.get("rep_performance", {})
    tr     = insights.get("talk_ratio", {})
    reason = insights.get("outcome_reason", {})
    email  = insights.get("follow_up_email", {})

    cursor.execute("""
        INSERT INTO calls (
            filename, rep_name, transcript, language, sentiment,
            sentiment_score, sales_score, win_probability, deal_risk_level,
            call_outcome, call_summary, objections, buying_signals,
            competitor_mentions, suggestions, next_best_action,
            listening_score, empathy_score, product_knowledge, closing_attempt,
            talk_rep, talk_customer,
            outcome_agreed, outcome_not_agreed, key_turning_point,
            email_subject, email_body, created_at
        ) VALUES (
            ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
        )
    """, (
        filename,
        rep_name,
        transcript,
        insights.get("language", ""),
        insights.get("sentiment", ""),
        insights.get("sentiment_score", 0),
        insights.get("sales_score", 0),
        insights.get("win_probability", 0),
        insights.get("deal_risk_level", ""),
        insights.get("call_outcome", ""),
        insights.get("call_summary", ""),
        json.dumps(insights.get("objections", [])),
        json.dumps(insights.get("buying_signals", [])),
        json.dumps(insights.get("competitor_mentions", [])),
        json.dumps(insights.get("suggestions", [])),
        insights.get("next_best_action", ""),
        rep.get("listening_score", 0),
        rep.get("empathy_score", 0),
        rep.get("product_knowledge", 0),
        rep.get("closing_attempt", False),
        tr.get("rep_percentage", 0),
        tr.get("customer_percentage", 0),
        reason.get("agreed", ""),
        reason.get("not_agreed", ""),
        reason.get("key_turning_point", ""),
        email.get("subject", ""),
        email.get("body", ""),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    call_id = cursor.lastrowid
    conn.commit()
    conn.close()
    print(f"Call record saved. ID: {call_id}")
    return call_id


def get_all_calls() -> list:
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM calls ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()

    calls = []
    for row in rows:
        calls.append({
            "id":                  row[0],
            "filename":            row[1],
            "rep_name":            row[2],
            "transcript":          row[3],
            "language":            row[4],
            "sentiment":           row[5],
            "sentiment_score":     row[6],
            "sales_score":         row[7],
            "win_probability":     row[8],
            "deal_risk_level":     row[9],
            "call_outcome":        row[10],
            "call_summary":        row[11],
            "objections":          json.loads(row[12]) if row[12] else [],
            "buying_signals":      json.loads(row[13]) if row[13] else [],
            "competitor_mentions": json.loads(row[14]) if row[14] else [],
            "suggestions":         json.loads(row[15]) if row[15] else [],
            "next_best_action":    row[16],
            "listening_score":     row[17],
            "empathy_score":       row[18],
            "product_knowledge":   row[19],
            "closing_attempt":     row[20],
            "talk_rep":            row[21],
            "talk_customer":       row[22],
            "outcome_agreed":      row[23],
            "outcome_not_agreed":  row[24],
            "key_turning_point":   row[25],
            "email_subject":       row[26],
            "email_body":          row[27],
            "created_at":          row[28]
        })
    return calls


def get_analytics() -> dict:
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM calls")
    total_calls = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(sales_score) FROM calls")
    avg_sales_score = round(cursor.fetchone()[0] or 0, 1)

    cursor.execute("SELECT AVG(sentiment_score) FROM calls")
    avg_sentiment = round(cursor.fetchone()[0] or 0, 1)

    cursor.execute("SELECT AVG(win_probability) FROM calls")
    avg_win_prob = round(cursor.fetchone()[0] or 0, 1)

    cursor.execute("SELECT sentiment, COUNT(*) FROM calls GROUP BY sentiment")
    sentiment_dist = dict(cursor.fetchall())

    cursor.execute("SELECT call_outcome, COUNT(*) FROM calls GROUP BY call_outcome")
    outcome_dist = dict(cursor.fetchall())

    cursor.execute("SELECT deal_risk_level, COUNT(*) FROM calls GROUP BY deal_risk_level")
    risk_dist = dict(cursor.fetchall())

    cursor.execute("SELECT objections FROM calls")
    all_objections = []
    for row in cursor.fetchall():
        all_objections.extend(json.loads(row[0]) if row[0] else [])
    objection_counts = {}
    for obj in all_objections:
        objection_counts[obj] = objection_counts.get(obj, 0) + 1
    top_objections = sorted(
        objection_counts.items(), key=lambda x: x[1], reverse=True
    )[:5]

    cursor.execute("SELECT MAX(sales_score) FROM calls")
    best_score = cursor.fetchone()[0] or 0

    cursor.execute("SELECT MIN(sales_score) FROM calls")
    worst_score = cursor.fetchone()[0] or 0

    conn.close()

    return {
        "total_calls":            total_calls,
        "avg_sales_score":        avg_sales_score,
        "avg_sentiment_score":    avg_sentiment,
        "avg_win_probability":    avg_win_prob,
        "sentiment_distribution": sentiment_dist,
        "outcome_distribution":   outcome_dist,
        "risk_distribution":      risk_dist,
        "top_objections":         top_objections,
        "best_score":             best_score,
        "worst_score":            worst_score
    }


def get_call_by_id(call_id: int) -> dict:
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM calls WHERE id = ?", (call_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return {}
    calls = get_all_calls()
    for c in calls:
        if c["id"] == call_id:
            return c
    return {}


if __name__ == "__main__":
    init_database()
    print("Database ready.")