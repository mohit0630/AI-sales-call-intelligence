from groq import Groq
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def analyze_sales_call(transcript: str) -> dict:
    print("Initializing analysis engine...")

    prompt = f"""
You are a world-class sales intelligence AI and expert sales coach.
Below is a sales call transcript. It may be in Hindi, English, or Hinglish.
Analyze it deeply and return ONLY valid JSON — no extra text, no explanation, no markdown.

Transcript:
\"\"\"{transcript}\"\"\"

Return JSON in exactly this format:

{{
  "language": "hindi/english/hinglish",
  "sentiment": "positive/negative/neutral",
  "sentiment_score": <number 1-10>,
  "call_summary": "<2-3 line summary of the call in English>",
  "objections": ["<objection 1>", "<objection 2>"],
  "buying_signals": ["<signal 1>", "<signal 2>"],
  "sales_score": <number 1-10>,
  "win_probability": <number 0-100>,
  "deal_risk_level": "low/medium/high",
  "talk_ratio": {{
    "rep_percentage": <number 0-100>,
    "customer_percentage": <number 0-100>
  }},
  "competitor_mentions": ["<competitor name if mentioned, else empty list>"],
  "rep_performance": {{
    "listening_score": <number 1-10>,
    "empathy_score": <number 1-10>,
    "product_knowledge": <number 1-10>,
    "closing_attempt": true/false
  }},
  "suggestions": [
    "<suggestion 1 in English>",
    "<suggestion 2 in English>",
    "<suggestion 3 in English>"
  ],
  "next_best_action": "<single most important thing the rep should do RIGHT NOW>",
  "call_outcome": "interested/not_interested/follow_up_needed/closed",
  "outcome_reason": {{
    "agreed": "<if customer agreed/interested — exactly why. Write N/A if not applicable>",
    "not_agreed": "<if customer not interested/hesitant — exactly why. Write N/A if not applicable>",
    "key_turning_point": "<the exact moment that changed the direction of the call>"
  }},
  "follow_up_email": {{
    "subject": "<professional email subject line>",
    "body": "<complete professional follow-up email — address objections, reinforce value, clear CTA. 150-200 words.>"
  }}
}}

Rules:
- Always return everything in ENGLISH only
- sales_score: overall call quality 1-10
- sentiment_score: customer mood 1-10 (1=very negative, 10=very positive)
- win_probability: realistic 0-100 chance of closing
- deal_risk_level: low / medium / high
- talk_ratio: estimate rep vs customer speaking time
- next_best_action: one specific actionable step, not generic
- follow_up_email: personalized based on this specific call
- Return ONLY raw JSON, nothing else
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a world-class sales intelligence AI. Always respond with valid raw JSON only. No markdown, no explanation, no code blocks."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=2000
    )

    raw_response = response.choices[0].message.content
    print("Analysis complete. Processing response...")

    try:
        clean = raw_response.strip()
        if clean.startswith("```json"):
            clean = clean[7:]
        if clean.startswith("```"):
            clean = clean[3:]
        if clean.endswith("```"):
            clean = clean[:-3]
        clean = clean.strip()
        insights = json.loads(clean)
        print("Insights extracted successfully.")
        return insights

    except json.JSONDecodeError as e:
        print(f"[ERROR] Failed to parse JSON: {e}")
        return {"error": "Failed to parse response", "raw": raw_response}


def print_insights(insights: dict):
    W = 60
    print("\n" + "=" * W)
    print(" " * 15 + "SALES CALL ANALYSIS REPORT")
    print("=" * W)

    if "error" in insights:
        print(f"  [ERROR] {insights['error']}")
        print("=" * W)
        return

    def row(label, value):
        print(f"  {label:<28} {value}")

    def section(title):
        print(f"\n  {'─' * (W-4)}")
        print(f"  {title.upper()}")
        print(f"  {'─' * (W-4)}")

    # ── OVERVIEW ──
    section("Overview")
    row("Language:",         insights.get("language", "N/A").upper())
    row("Call Outcome:",     insights.get("call_outcome", "N/A").upper().replace("_", " "))
    row("Deal Risk:",        insights.get("deal_risk_level", "N/A").upper())

    # ── SCORES ──
    section("Scores")
    row("Sales Score:",      f"{insights.get('sales_score', 'N/A')}/10")
    row("Sentiment:",        insights.get("sentiment", "N/A").upper())
    row("Sentiment Score:",  f"{insights.get('sentiment_score', 'N/A')}/10")
    row("Win Probability:",  f"{insights.get('win_probability', 'N/A')}%")

    # ── TALK RATIO ──
    tr = insights.get("talk_ratio", {})
    rep_p  = tr.get("rep_percentage", 0)
    cust_p = tr.get("customer_percentage", 0)
    section("Talk Ratio")
    row("Rep Talked:",       f"{rep_p}%")
    row("Customer Talked:",  f"{cust_p}%")
    bar_len   = 40
    rep_bar   = int(bar_len * rep_p / 100)
    cust_bar  = bar_len - rep_bar
    print(f"\n  [{'█' * rep_bar}{'░' * cust_bar}]")
    print(f"   {'Rep':>3} {rep_p}%  |  Customer {cust_p}%")

    # ── SUMMARY ──
    section("Call Summary")
    summary = insights.get("call_summary", "N/A")
    words = summary.split()
    line, lines = "", []
    for w in words:
        if len(line) + len(w) + 1 > 54:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        lines.append(line)
    for l in lines:
        print(f"  {l}")

    # ── OBJECTIONS ──
    section("Objections Detected")
    objs = insights.get("objections", [])
    if objs:
        for o in objs:
            print(f"  ✗  {o}")
    else:
        print("  No objections detected")

    # ── BUYING SIGNALS ──
    section("Buying Signals")
    sigs = insights.get("buying_signals", [])
    if sigs:
        for s in sigs:
            print(f"  ✓  {s}")
    else:
        print("  No buying signals detected")

    # ── COMPETITOR MENTIONS ──
    section("Competitor Mentions")
    comps = insights.get("competitor_mentions", [])
    if comps:
        for c in comps:
            print(f"  ⚠  {c}")
    else:
        print("  No competitors mentioned")

    # ── REP PERFORMANCE ──
    section("Rep Performance")
    rep = insights.get("rep_performance", {})
    scores = [
        ("Listening Score",    rep.get("listening_score", 0)),
        ("Empathy Score",      rep.get("empathy_score", 0)),
        ("Product Knowledge",  rep.get("product_knowledge", 0)),
    ]
    for label, val in scores:
        filled = int((val / 10) * 20)
        bar_str = f"[{'■' * filled}{'·' * (20 - filled)}]"
        print(f"  {label:<22} {bar_str}  {val}/10")

    ca = rep.get("closing_attempt", False)
    print(f"\n  Closing Attempt:         {'Yes ✓' if ca else 'No ✗'}")

    # ── COACHING RECOMMENDATIONS ──
    section("Coaching Recommendations")
    for i, tip in enumerate(insights.get("suggestions", []), 1):
        words = tip.split()
        line, lines = "", []
        for w in words:
            if len(line) + len(w) + 1 > 52:
                lines.append(line)
                line = w
            else:
                line = f"{line} {w}".strip()
        if line:
            lines.append(line)
        print(f"  {i}.  {lines[0]}")
        for l in lines[1:]:
            print(f"      {l}")

    # ── NEXT BEST ACTION ──
    section("Next Best Action")
    nba = insights.get("next_best_action", "N/A")
    words = nba.split()
    line, lines = "", []
    for w in words:
        if len(line) + len(w) + 1 > 54:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        lines.append(line)
    for l in lines:
        print(f"  →  {l}")

    # ── OUTCOME REASON ──
    section("Why Customer Agreed / Did Not Agree")
    reason = insights.get("outcome_reason", {})
    agreed    = reason.get("agreed", "N/A")
    not_agr   = reason.get("not_agreed", "N/A")
    turning   = reason.get("key_turning_point", "N/A")

    print(f"  Why Agreed:")
    print(f"    {agreed}")
    print(f"\n  Why Not Agreed:")
    print(f"    {not_agr}")
    print(f"\n  Key Turning Point:")
    print(f"    {turning}")

    # ── FOLLOW-UP EMAIL ──
    section("AI Generated Follow-Up Email")
    email = insights.get("follow_up_email", {})
    print(f"  Subject: {email.get('subject', 'N/A')}")
    print(f"\n  {'-'*54}")
    body = email.get("body", "N/A")
    words = body.split()
    line, lines = "", []
    for w in words:
        if len(line) + len(w) + 1 > 54:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        lines.append(line)
    for l in lines:
        print(f"  {l}")

    print("\n" + "=" * W + "\n")


if __name__ == "__main__":
    test_transcripts = {
        "English":  "Hi, I am interested in your CRM software. What is the pricing? I think it might be too expensive for our startup. We have a tight budget. We are also looking at Salesforce. Can you offer any discount?",
        "Hindi":    "Haan ji, aapka product dekhaa. Price bahut zyada lag rahi hai. Hamare liye budget mein fit nahi ho raha. Koi offer hai kya? Sochna padega.",
        "Hinglish": "Bhai, product toh achha hai yaar. But price sun ke dil baith gaya. Itna afford nahi hoga abhi. Koi EMI option hai kya? Ya phir koi special deal mil sakti hai?"
    }

    for lang, transcript in test_transcripts.items():
        print(f"\n{'[ Testing: ' + lang + ' ]':=<60}")
        insights = analyze_sales_call(transcript)
        print_insights(insights)