from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER
import io
from datetime import datetime


# ── COLOR PALETTE ──────────────────────────────────────────────────────────
BG       = colors.HexColor("#0D1117")
WHITE    = colors.HexColor("#E6EDF3")
MUTED    = colors.HexColor("#8B949E")
DIM      = colors.HexColor("#484F58")
BORDER   = colors.HexColor("#1C2128")
GREEN    = colors.HexColor("#3FB950")
YELLOW   = colors.HexColor("#D29922")
RED      = colors.HexColor("#F85149")
BLUE     = colors.HexColor("#58A6FF")
ACCENT   = colors.HexColor("#E6EDF3")


def score_color(s):
    if s >= 7: return GREEN
    if s >= 4: return YELLOW
    return RED


def risk_color(r):
    r = r.lower() if r else ""
    if r == "low":  return GREEN
    if r == "high": return RED
    return YELLOW


def generate_pdf_report(call_data: dict, insights: dict, transcript: str) -> bytes:
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=20*mm,
        bottomMargin=20*mm
    )

    styles = getSampleStyleSheet()

    # Custom styles
    def style(name, parent="Normal", **kwargs):
        return ParagraphStyle(name, parent=styles[parent], **kwargs)

    S = {
        "logo":     style("logo",     fontSize=18, fontName="Helvetica-Bold",  textColor=WHITE,  spaceAfter=2),
        "tagline":  style("tagline",  fontSize=7,  fontName="Helvetica",       textColor=DIM,    spaceAfter=16, letterSpacing=2),
        "h1":       style("h1",       fontSize=13, fontName="Helvetica-Bold",  textColor=WHITE,  spaceBefore=12, spaceAfter=6),
        "h2":       style("h2",       fontSize=8,  fontName="Helvetica-Bold",  textColor=DIM,    spaceBefore=10, spaceAfter=6, letterSpacing=1.5),
        "body":     style("body",     fontSize=8.5,fontName="Helvetica",       textColor=MUTED,  spaceAfter=4,  leading=14),
        "mono":     style("mono",     fontSize=8,  fontName="Courier",         textColor=MUTED,  spaceAfter=4,  leading=13),
        "tip":      style("tip",      fontSize=8,  fontName="Helvetica",       textColor=MUTED,  spaceAfter=3,  leading=13, leftIndent=12),
        "center":   style("center",   fontSize=8,  fontName="Helvetica",       textColor=MUTED,  alignment=TA_CENTER),
    }

    story = []

    # ── HEADER ──────────────────────────────────────────────────────────────
    header_data = [[
        Paragraph("◈ CALLIQ", S["logo"]),
        Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y  %H:%M')}", S["center"])
    ]]
    header_table = Table(header_data, colWidths=[90*mm, 80*mm])
    header_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), BG),
        ("TOPPADDING",  (0,0), (-1,-1), 12),
        ("BOTTOMPADDING",(0,0),(-1,-1), 12),
        ("LEFTPADDING", (0,0), (-1,-1), 14),
        ("RIGHTPADDING",(0,0), (-1,-1), 14),
        ("ROUNDEDCORNERS", (0,0), (-1,-1), 4),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 4*mm))

    # ── CALL META ───────────────────────────────────────────────────────────
    filename = call_data.get("filename", "Unknown")
    rep_name = call_data.get("rep_name", "—")
    lang     = insights.get("language", "").upper()
    created  = call_data.get("created_at", "")

    meta_data = [[
        Paragraph("SALES CALL ANALYSIS REPORT", S["h2"]),
        Paragraph("", S["body"])
    ]]
    meta_table = Table(meta_data, colWidths=[120*mm, 50*mm])
    meta_table.setStyle(TableStyle([
        ("LINEBELOW", (0,0), (-1,0), 0.5, BORDER),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)

    info_rows = [
        ["File", filename, "Language", lang],
        ["Rep",  rep_name, "Date",     created],
    ]
    info_table = Table(info_rows, colWidths=[22*mm, 68*mm, 22*mm, 58*mm])
    info_table.setStyle(TableStyle([
        ("FONTNAME",    (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,0), (-1,-1), 7.5),
        ("TEXTCOLOR",   (0,0), (0,-1), DIM),
        ("TEXTCOLOR",   (2,0), (2,-1), DIM),
        ("TEXTCOLOR",   (1,0), (1,-1), MUTED),
        ("TEXTCOLOR",   (3,0), (3,-1), MUTED),
        ("TOPPADDING",  (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ("LINEBELOW",   (0,0), (-1,-1), 0.3, BORDER),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 4*mm))

    # ── SCORE GRID ───────────────────────────────────────────────────────────
    s    = insights.get("sales_score", 0)
    ss   = insights.get("sentiment_score", 0)
    wp   = insights.get("win_probability", 0)
    risk = insights.get("deal_risk_level", "medium")

    def score_cell(label, value, unit="", color=WHITE):
        return [
            Paragraph(label.upper(), ParagraphStyle("sl", fontSize=6, fontName="Helvetica", textColor=DIM, letterSpacing=1)),
            Paragraph(f"{value}{unit}", ParagraphStyle("sv", fontSize=16, fontName="Helvetica-Bold", textColor=color)),
        ]

    score_data = [
        [
            score_cell("Sales Score",    s,  "/10", score_color(s)),
            score_cell("Win Probability",wp, "%",   score_color(wp//10)),
            score_cell("Sentiment Score",ss, "/10", score_color(ss)),
            score_cell("Deal Risk",      risk.upper(), "", risk_color(risk)),
        ]
    ]

    score_table = Table(score_data, colWidths=[42*mm, 42*mm, 42*mm, 44*mm])
    score_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), BG),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
        ("LEFTPADDING",   (0,0), (-1,-1), 12),
        ("RIGHTPADDING",  (0,0), (-1,-1), 12),
        ("LINEAFTER",     (0,0), (2,0),   0.5, BORDER),
        ("BOX",           (0,0), (-1,-1), 0.5, BORDER),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 4*mm))

    # ── TALK RATIO ───────────────────────────────────────────────────────────
    tr      = insights.get("talk_ratio", {})
    rep_p   = tr.get("rep_percentage", 50)
    cust_p  = tr.get("customer_percentage", 50)
    outcome = insights.get("call_outcome", "").replace("_"," ").title()
    sen     = insights.get("sentiment", "").capitalize()

    ratio_rows = [
        [
            Paragraph("TALK RATIO",  ParagraphStyle("tl", fontSize=6, fontName="Helvetica", textColor=DIM, letterSpacing=1)),
            Paragraph("SENTIMENT",   ParagraphStyle("tl", fontSize=6, fontName="Helvetica", textColor=DIM, letterSpacing=1)),
            Paragraph("OUTCOME",     ParagraphStyle("tl", fontSize=6, fontName="Helvetica", textColor=DIM, letterSpacing=1)),
        ],
        [
            Paragraph(f"Rep {rep_p}%  |  Customer {cust_p}%", ParagraphStyle("tv", fontSize=9, fontName="Helvetica-Bold", textColor=MUTED)),
            Paragraph(sen,  ParagraphStyle("tv", fontSize=9, fontName="Helvetica-Bold", textColor=MUTED)),
            Paragraph(outcome, ParagraphStyle("tv", fontSize=9, fontName="Helvetica-Bold", textColor=MUTED)),
        ]
    ]
    ratio_table = Table(ratio_rows, colWidths=[56*mm, 56*mm, 58*mm])
    ratio_table.setStyle(TableStyle([
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LINEAFTER",     (0,0), (1,-1),  0.3, BORDER),
        ("LINEBELOW",     (0,0), (-1,-1), 0.3, BORDER),
    ]))
    story.append(ratio_table)
    story.append(Spacer(1, 5*mm))

    # ── SUMMARY ──────────────────────────────────────────────────────────────
    story.append(Paragraph("CALL SUMMARY", S["h2"]))
    story.append(Paragraph(insights.get("call_summary", ""), S["body"]))
    story.append(Spacer(1, 3*mm))

    # ── TWO COLUMNS: OBJECTIONS + SIGNALS ────────────────────────────────────
    objs  = insights.get("objections", [])
    sigs  = insights.get("buying_signals", [])
    comps = insights.get("competitor_mentions", [])

    obj_text  = "\n".join([f"✕  {o}" for o in objs])  if objs  else "None detected"
    sig_text  = "\n".join([f"✓  {s}" for s in sigs])  if sigs  else "None detected"
    comp_text = "\n".join([f"▲  {c}" for c in comps]) if comps else "None mentioned"

    two_col = [
        [Paragraph("OBJECTIONS DETECTED", S["h2"]),  Paragraph("BUYING SIGNALS", S["h2"])],
        [Paragraph(obj_text,  S["mono"]),             Paragraph(sig_text, S["mono"])],
    ]
    two_table = Table(two_col, colWidths=[85*mm, 85*mm])
    two_table.setStyle(TableStyle([
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
        ("LINEAFTER",    (0,0), (0,-1),  0.3, BORDER),
        ("RIGHTPADDING", (0,0), (0,-1),  10),
        ("LEFTPADDING",  (1,0), (1,-1),  10),
        ("LINEBELOW",    (0,0), (-1,0),  0.3, BORDER),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(two_table)
    story.append(Spacer(1, 2*mm))

    story.append(Paragraph("COMPETITOR MENTIONS", S["h2"]))
    story.append(Paragraph(comp_text, S["mono"]))
    story.append(Spacer(1, 3*mm))

    # ── REP PERFORMANCE ──────────────────────────────────────────────────────
    story.append(Paragraph("REP PERFORMANCE", S["h2"]))
    rep = insights.get("rep_performance", {})
    ls  = rep.get("listening_score", 0)
    es  = rep.get("empathy_score", 0)
    pk  = rep.get("product_knowledge", 0)
    ca  = rep.get("closing_attempt", False)

    perf_rows = [
        ["Listening Score",   f"{ls}/10", "Empathy Score",     f"{es}/10"],
        ["Product Knowledge", f"{pk}/10", "Closing Attempt",   "Yes" if ca else "No"],
    ]
    perf_table = Table(perf_rows, colWidths=[45*mm, 40*mm, 45*mm, 40*mm])
    perf_table.setStyle(TableStyle([
        ("FONTNAME",    (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,0), (-1,-1), 8),
        ("TEXTCOLOR",   (0,0), (0,-1), DIM),
        ("TEXTCOLOR",   (2,0), (2,-1), DIM),
        ("TEXTCOLOR",   (1,0), (1,-1), MUTED),
        ("TEXTCOLOR",   (3,0), (3,-1), MUTED),
        ("TOPPADDING",  (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ("LINEBELOW",   (0,0), (-1,-1), 0.3, BORDER),
    ]))
    story.append(perf_table)
    story.append(Spacer(1, 3*mm))

    # ── DECISION ANALYSIS ────────────────────────────────────────────────────
    story.append(Paragraph("DECISION ANALYSIS", S["h2"]))
    reason  = insights.get("outcome_reason", {})
    agreed  = reason.get("agreed", "N/A")
    not_agr = reason.get("not_agreed", "N/A")
    turning = reason.get("key_turning_point", "N/A")

    dec_rows = [
        [Paragraph("Why Agreed",         ParagraphStyle("dk", fontSize=7, fontName="Helvetica-Bold", textColor=GREEN)),
         Paragraph("Why Did Not Agree",  ParagraphStyle("dk", fontSize=7, fontName="Helvetica-Bold", textColor=RED))],
        [Paragraph(agreed,  S["body"]),
         Paragraph(not_agr, S["body"])],
        [Paragraph("Key Turning Point",  ParagraphStyle("dk", fontSize=7, fontName="Helvetica-Bold", textColor=YELLOW)), ""],
        [Paragraph(turning, S["body"]), ""],
    ]
    dec_table = Table(dec_rows, colWidths=[85*mm, 85*mm])
    dec_table.setStyle(TableStyle([
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
        ("LINEAFTER",    (0,0), (0,1),   0.3, BORDER),
        ("RIGHTPADDING", (0,0), (0,-1),  10),
        ("LEFTPADDING",  (1,0), (1,-1),  10),
        ("LINEBELOW",    (0,0), (-1,1),  0.3, BORDER),
        ("SPAN",         (0,2), (-1,2)),
        ("SPAN",         (0,3), (-1,3)),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(dec_table)
    story.append(Spacer(1, 3*mm))

    # ── COACHING TIPS ─────────────────────────────────────────────────────────
    story.append(Paragraph("COACHING RECOMMENDATIONS", S["h2"]))
    tips = insights.get("suggestions", [])
    for i, tip in enumerate(tips, 1):
        story.append(Paragraph(f"{i:02d}.  {tip}", S["tip"]))
    story.append(Spacer(1, 2*mm))

    # ── NEXT BEST ACTION ─────────────────────────────────────────────────────
    nba = insights.get("next_best_action", "")
    if nba:
        story.append(Paragraph("NEXT BEST ACTION", S["h2"]))
        nba_data = [[Paragraph(f"→  {nba}", ParagraphStyle("nba", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE, leading=14))]]
        nba_table = Table(nba_data, colWidths=[170*mm])
        nba_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), BG),
            ("TOPPADDING",    (0,0), (-1,-1), 10),
            ("BOTTOMPADDING", (0,0), (-1,-1), 10),
            ("LEFTPADDING",   (0,0), (-1,-1), 14),
            ("BOX",           (0,0), (-1,-1), 0.5, BORDER),
            ("LINEBEFORE",    (0,0), (0,-1),  3,   ACCENT),
        ]))
        story.append(nba_table)
        story.append(Spacer(1, 3*mm))

    # ── FOLLOW-UP EMAIL ──────────────────────────────────────────────────────
    email = insights.get("follow_up_email", {})
    subj  = email.get("subject", "")
    body  = email.get("body", "")
    if subj and body:
        story.append(Paragraph("AI GENERATED FOLLOW-UP EMAIL", S["h2"]))
        email_rows = [
            [Paragraph(f"Subject: {subj}", ParagraphStyle("es", fontSize=7.5, fontName="Helvetica-Bold", textColor=MUTED))],
            [Paragraph(body, S["mono"])],
        ]
        email_table = Table(email_rows, colWidths=[170*mm])
        email_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), BG),
            ("TOPPADDING",    (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
            ("LEFTPADDING",   (0,0), (-1,-1), 12),
            ("RIGHTPADDING",  (0,0), (-1,-1), 12),
            ("LINEBELOW",     (0,0), (0,0),   0.3, BORDER),
            ("BOX",           (0,0), (-1,-1), 0.5, BORDER),
        ]))
        story.append(email_table)
        story.append(Spacer(1, 3*mm))

    # ── TRANSCRIPT ───────────────────────────────────────────────────────────
    story.append(Paragraph("FULL TRANSCRIPT", S["h2"]))
    story.append(Paragraph(transcript, S["mono"]))
    story.append(Spacer(1, 4*mm))

    # ── FOOTER ───────────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(
        "Generated by CallIQ — AI Sales Intelligence Platform  |  Confidential",
        ParagraphStyle("footer", fontSize=6.5, fontName="Helvetica", textColor=DIM, alignment=TA_CENTER)
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()