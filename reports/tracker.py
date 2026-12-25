"""The Excel tracker: a log, a campaign calendar, and weekly and monthly reports that fill themselves in.

    python -m reports.tracker

Every figure on the report sheets is a live formula. The file also opens in Google Sheets.
"""

import csv
import datetime as dt
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import CellIsRule, DataBarRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

from watch.offers import OFFERS
from watch.sources import PLAYERS, VENDORS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "public" / "files" / "market-tracker.xlsx"
INK, SKY, PALE, RED, SOFT = "14264D", "A9D8EC", "EEF6FA", "D7301F", "FDE5E1"
TODAY, WEEK = dt.date(2026, 12, 25), dt.date(2026, 12, 21)
ROWS = 500  # the reports read the log and the campaigns down to this row
KINDS = ["Product", "Journey", "Campaign", "Terms", "Message"]
GOALS = ["Save", "Spend", "Borrow", "Refer", "Join", "Protect", "Invest", "Business", "Engage"]
DATE = "d mmm yyyy"
line = Side(style="thin", color="DBE6EF")


def f(**k):
    return Font(name="Arial", size=k.pop("size", 10), color=k.pop("color", INK), **k)


def put(ws, ref, value, fmt=None, **font):
    c = ws[ref]
    c.value, c.font = value, f(**font)
    c.alignment = Alignment(vertical="top", wrap_text=True)
    if fmt:
        c.number_format = fmt
    return c


def entry(ws, ref, value, fmt=None):
    """A cell for the reader to change: blue on yellow."""
    c = put(ws, ref, value, fmt, color="0000FF", bold=True, size=12)
    c.fill = PatternFill("solid", fgColor="FFFF99")
    c.border = Border(left=line, right=line, top=line, bottom=line)
    c.alignment = Alignment(horizontal="left", vertical="center")
    return c


def head(ws, row, names, col=1):
    for i, n in enumerate(names):
        c = ws.cell(row, col + i, n)
        c.font, c.fill = f(bold=True), PatternFill("solid", fgColor=SKY)
        c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 32


def grid(ws, row, col, n, h=None):
    for i in range(n):
        ws.cell(row, col + i).border = Border(bottom=line)
    if h:
        ws.row_dimensions[row].height = h


def widths(ws, *w):
    for i, x in enumerate(w, 1):
        ws.column_dimensions[L(i)].width = x


def title(ws, text, sub):
    put(ws, "A1", text, size=18, bold=True).alignment = Alignment(vertical="center")
    put(ws, "A2", sub, color="42527A").alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 30
    ws.sheet_view.showGridLines = False


def choice(ws, area, source):
    v = DataValidation(type="list", formula1=source, allow_blank=True)
    v.error, v.errorTitle = "Pick a value from the list. New values go on the Lists sheet.", "Not on the list"
    ws.add_data_validation(v)
    v.add(area)


def page(ws, landscape=True, area=None, rows=None):
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.paperSize, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 9, 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    if area:
        ws.print_area = area
    if rows:
        ws.print_title_rows = rows


def rows(name):
    with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


def day(s):
    return dt.date.fromisoformat(s) if s else None


def start(ws):
    title(ws, "Market tracker", "Malaysian wallets and digital banks. Filled with real entries up to 25 December 2026.")
    widths(ws, 26, 92)
    put(ws, "A4", "Today", bold=True)
    entry(ws, "B4", TODAY, DATE)
    put(ws, "A5", "")
    put(ws, "B5", "Type the date of your report, or =TODAY(). Status and days left on the Campaigns sheet follow it.", color="42527A")
    head(ws, 7, ["Sheet", "What to do there"])
    guide = [
        ("Change log", "Add one row for each change you notice. Columns A to N are yours. Columns O to R fill themselves in."),
        ("Campaigns", "Add one row for each offer. Status, days left and length fill themselves in."),
        ("Weekly report", "Type the Monday of the week. The counts, the top changes and the offers that are about to end appear by themselves."),
        ("Monthly report", "Type the first day of the month. The month is compared with the month before."),
        ("Rate check", "Type a balance and a number of months. The table shows what each savings banner really pays."),
        ("Partners", "Vendors of loyalty, referral and message tools: what they say, how much they advertise, how their website ranks."),
        ("Lists", "Names in the drop-down menus, and the rule for scoring impact."),
    ]
    for i, (a, b) in enumerate(guide, 8):
        put(ws, f"A{i}", a, bold=True).hyperlink = f"#'{a}'!A1"
        put(ws, f"B{i}", b)
        grid(ws, i, 1, 2, 30)
    put(ws, "A17", "Colours", bold=True, size=12)
    entry(ws, "A18", "Blue on yellow")
    put(ws, "B18", "Cells to change.")
    put(ws, "A19", "Dark text")
    put(ws, "B19", "Data, or formulas. Leave the formulas alone.")
    put(ws, "A21", "Weekly routine", bold=True, size=12)
    steps = ["Monday: open the drafts that the watch script made, and check each one on the live page.", "Add the real changes to the Change log. Give each an impact score with the rule on the Lists sheet.",
             "Update the Campaigns sheet: new offers, new end dates.", "Set the week on the Weekly report, read the top five aloud, and cut what nobody would act on.", "First Monday of the month: do the same with the Monthly report."]
    for i, s in enumerate(steps, 22):
        put(ws, f"A{i}", f"Step {i - 21}")
        put(ws, f"B{i}", s)
    put(ws, "A28", "Where the data comes from", bold=True, size=12)
    put(ws, "A29", "Changes")
    put(ws, "B29", "Public pages, compared across copies in Common Crawl (36 crawls) and the live pages of 25 December 2026. App release notes from the App Store.")
    put(ws, "A30", "Campaigns")
    put(ws, "B30", "Start and end dates from the terms where the terms could be read. Otherwise the first day the offer was seen, marked 'seen'.")
    put(ws, "A31", "Not included")
    put(ws, "B31", "Anything behind a login, personal data, and anything a site asks robots not to read.")
    for r in (29, 30):
        ws.row_dimensions[r].height = 30
    page(ws)


def log(ws):
    title(ws, "Change log", "One row for each change. Newest first, but the order does not matter to the reports.")
    names = ["ID", "Date", "Platform", "Kind", "What changed", "Before", "After", "Good for", "Impact 1 to 5", "Why it matters", "Next step", "Page", "Old text last seen", "New text first seen", "What to do with it", "Week starts", "Order in week", "Order in month"]
    head(ws, 4, names)
    widths(ws, 8, 13, 20, 12, 34, 30, 34, 11, 9, 48, 42, 34, 13, 13, 20, 13, 9, 9)
    data = rows("changes")
    for i, r in enumerate(data, 5):
        values = [r["id"], day(r["when"]), PLAYERS[r["who"]]["name"], r["dim"], r["title"], r["before"], r["after"], r["side"].capitalize(), int(r["impact"]), r["why"], r["act"], r["page"], day(r["seen_old"]), day(r["seen_new"])]
        for j, v in enumerate(values, 1):
            c = ws.cell(i, j, v)
            c.font, c.alignment, c.border = f(bold=j == 5), Alignment(vertical="top", wrap_text=True), Border(bottom=line)
            if j in (2, 13, 14):
                c.number_format = DATE
        ws.cell(i, 12).hyperlink = "https://" + r["page"].replace(" ", "%20")
    for i in range(5, ROWS + 1):
        ws[f"O{i}"] = f'=IF(I{i}="","",IF(I{i}>=5,"Tell the team today",IF(I{i}>=3,"Weekly report","Keep in the log")))'
        ws[f"P{i}"] = f'=IF(B{i}="","",B{i}-WEEKDAY(B{i},3))'
        ws[f"Q{i}"] = f"=IF(B{i}=\"\",\"\",IF(AND(B{i}>='Weekly report'!$B$4,B{i}<='Weekly report'!$B$5),I{i}*1000-ROW(),\"\"))"
        ws[f"R{i}"] = f"=IF(B{i}=\"\",\"\",IF(AND(B{i}>='Monthly report'!$B$4,B{i}<='Monthly report'!$B$5),I{i}*1000-ROW(),\"\"))"
        for k in "OPQR":
            ws[f"{k}{i}"].font, ws[f"{k}{i}"].alignment = f(color="42527A"), Alignment(vertical="top", wrap_text=True)
        ws[f"P{i}"].number_format = DATE
    for k in "QR":
        ws.column_dimensions[k].hidden = True
    choice(ws, f"C5:C{ROWS}", "Lists!$A$5:$A$24")
    choice(ws, f"D5:D{ROWS}", "Lists!$B$5:$B$9")
    choice(ws, f"H5:H{ROWS}", "Lists!$C$5:$C$7")
    whole = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True)
    whole.error, whole.errorTitle = "Use a whole number from 1 to 5. The rule is on the Lists sheet.", "Impact"
    ws.add_data_validation(whole)
    whole.add(f"I5:I{ROWS}")
    ws.conditional_formatting.add(f"I5:I{ROWS}", CellIsRule(operator="greaterThanOrEqual", formula=["5"], font=Font(name="Arial", bold=True, color="FFFFFF"), fill=PatternFill("solid", bgColor=RED)))
    ws.conditional_formatting.add(f"I5:I{ROWS}", CellIsRule(operator="equal", formula=["4"], font=Font(name="Arial", bold=True, color=INK), fill=PatternFill("solid", bgColor=SOFT)))
    ws.freeze_panes, ws.auto_filter.ref = "F5", f"A4:R{4 + len(data)}"
    page(ws, rows="4:4", area=f"A1:P{4 + len(data)}")
    return len(data)


def campaigns(ws):
    title(ws, "Campaigns", "One row for each offer. An empty end date means that the page names none.")
    head(ws, 4, ["ID", "Platform", "Campaign", "Goal", "Mechanic", "Reward", "Kind of reward", "Start", "End", "Page", "Dates from", "Status", "Days left", "Length, days", "Ending soon"])
    widths(ws, 8, 18, 32, 11, 16, 36, 15, 13, 13, 40, 11, 12, 10, 10, 9)
    data = sorted(rows("campaigns"), key=lambda r: r["start"], reverse=True)
    for i, r in enumerate(data, 5):
        values = [r["id"], PLAYERS[r["who"]]["name"], r["name"], r["goal"], r["mechanic"], r["reward"], {"sure": "Sure", "chance": "Draw", "rate": "Better rate"}[r["kind"]], day(r["start"]), day(r["end"]), r["source"], r["basis"].capitalize()]
        for j, v in enumerate(values, 1):
            c = ws.cell(i, j, v)
            c.font, c.alignment, c.border = f(bold=j == 3), Alignment(vertical="top", wrap_text=True), Border(bottom=line)
            if j in (8, 9):
                c.number_format = DATE
    today = "'Start here'!$B$4"
    for i in range(5, ROWS + 1):
        ws[f"L{i}"] = f'=IF(H{i}="","",IF(H{i}>{today},"Planned",IF(I{i}="","Open",IF(I{i}<{today},"Ended","Running"))))'
        ws[f"M{i}"] = f'=IF(OR(H{i}="",I{i}=""),"",IF(I{i}<{today},"",I{i}-{today}))'
        ws[f"N{i}"] = f'=IF(OR(H{i}="",I{i}=""),"",I{i}-H{i}+1)'
        ws[f"O{i}"] = f"=IF(OR(H{i}=\"\",I{i}=\"\"),\"\",IF(AND(I{i}>='Weekly report'!$B$5-1,I{i}<='Weekly report'!$B$5+14),I{i}*1000+ROW(),\"\"))"
        for k in "LMNO":
            ws[f"{k}{i}"].font, ws[f"{k}{i}"].alignment = f(color="42527A"), Alignment(vertical="top")
    ws.column_dimensions["O"].hidden = True
    choice(ws, f"B5:B{ROWS}", "Lists!$A$5:$A$24")
    choice(ws, f"D5:D{ROWS}", "Lists!$D$5:$D$13")
    choice(ws, f"G5:G{ROWS}", "Lists!$E$5:$E$7")
    ws.conditional_formatting.add(f"L5:L{ROWS}", FormulaRule(formula=['OR(L5="Running",L5="Open")'], font=Font(name="Arial", bold=True, color="0E6F63")))
    ws.conditional_formatting.add(f"M5:M{ROWS}", FormulaRule(formula=["AND(ISNUMBER(M5),M5<=7)"], font=Font(name="Arial", bold=True, color=RED), fill=PatternFill("solid", bgColor=SOFT)))
    ws.freeze_panes, ws.auto_filter.ref = "D5", f"A4:O{4 + len(data)}"
    page(ws, rows="4:4", area=f"A1:N{4 + len(data)}")
    return len(data)


LOG = lambda c: f"'Change log'!${c}$5:${c}${ROWS}"  # noqa: E731
CAMP = lambda c: f"Campaigns!${c}$5:${c}${ROWS}"  # noqa: E731


def report(ws, monthly):
    """The weekly and the monthly report share one layout: two dates, a sentence, counts, and the top changes."""
    word, key = ("month", "R") if monthly else ("week", "Q")
    title(ws, f"{word.capitalize()}ly report", "Change the yellow cell. Everything below follows the Change log and the Campaigns sheet.")
    widths(ws, 24, 15, 13, 13, 13, 13, 13, 13, 40)
    put(ws, "A4", f"First day of the {word}", bold=True)
    entry(ws, "B4", dt.date(2026, 12, 1) if monthly else WEEK, DATE)
    put(ws, "A5", "Last day", bold=True)
    put(ws, "B5", "=EOMONTH(B4,0)" if monthly else "=B4+6", DATE).alignment = Alignment(horizontal="left")
    put(ws, "A6", f"The {word} before starts", bold=True)
    put(ws, "B6", "=EDATE(B4,-1)" if monthly else "=B4-7", DATE).alignment = Alignment(horizontal="left")
    between = lambda c, a, b: f'{c},">="&{a},{c},"<="&{b}'  # noqa: E731
    now, was = between(LOG("B"), "$B$4", "$B$5"), between(LOG("B"), "$B$6", "$B$4-1")
    head(ws, 8, ["", f"This {word}", f"{word.capitalize()} before", "Difference"])
    stats = [
        ("Changes noticed", f"=COUNTIFS({now})", f"=COUNTIFS({was})"),
        ("Impact 4 or 5", f'=COUNTIFS({now},{LOG("I")},">=4")', f'=COUNTIFS({was},{LOG("I")},">=4")'),
        ("Terms that got worse", f'=COUNTIFS({now},{LOG("D")},"Terms",{LOG("H")},"Platform")', f'=COUNTIFS({was},{LOG("D")},"Terms",{LOG("H")},"Platform")'),
        ("Campaigns started", f"=COUNTIFS({between(CAMP('H'), '$B$4', '$B$5')})", f"=COUNTIFS({between(CAMP('H'), '$B$6', '$B$4-1')})"),
        ("Campaigns ended", f"=COUNTIFS({between(CAMP('I'), '$B$4', '$B$5')})", f"=COUNTIFS({between(CAMP('I'), '$B$6', '$B$4-1')})"),
    ]
    for i, (n, a, b) in enumerate(stats, 9):
        put(ws, f"A{i}", n)
        put(ws, f"B{i}", a, "0", bold=True, size=12)
        put(ws, f"C{i}", b, "0")
        put(ws, f"D{i}", f"=B{i}-C{i}", "+0;-0;0")
        for c in "BCD":
            ws[f"{c}{i}"].alignment = Alignment(horizontal="left", vertical="top")
        grid(ws, i, 1, 4)
    top = f"INDEX({LOG('E')},MATCH(LARGE({LOG(key)},1),{LOG(key)},0))"
    who = f"INDEX({LOG('C')},MATCH(LARGE({LOG(key)},1),{LOG(key)},0))"
    put(ws, "A15", "For the email", bold=True)
    put(ws, "B15", f'=IF(B9=0,"No changes were noticed this {word}.",B9&IF(B9=1," change"," changes")&" this {word}, "&B10&" with a score of 4 or 5. The biggest is from "&{who}&": "&{top}&".")', size=12, bold=True)
    ws.merge_cells("B15:I15")
    ws.row_dimensions[15].height = 34
    head(ws, 17, ["Changes by platform", *KINDS, "All"])
    names = [p["name"] for k, p in PLAYERS.items() if k in ("gxbank", "ryt", "aeon", "boost", "tng", "setel", "bigpay")]
    for i, n in enumerate(names, 18):
        put(ws, f"A{i}", n)
        for j, _ in enumerate(KINDS, 2):
            put(ws, f"{L(j)}{i}", f"=COUNTIFS({now},{LOG('C')},$A{i},{LOG('D')},{L(j)}$17)", "0;-0;-").alignment = Alignment(horizontal="left")
        put(ws, f"G{i}", f"=SUM(B{i}:F{i})", "0;-0;-", bold=True).alignment = Alignment(horizontal="left")
        grid(ws, i, 1, 7)
    end = 17 + len(names)
    put(ws, f"A{end + 1}", "All", bold=True)
    for j in range(2, 8):
        put(ws, f"{L(j)}{end + 1}", f"=SUM({L(j)}18:{L(j)}{end})", "0;-0;-", bold=True).alignment = Alignment(horizontal="left")
    r = end + 3
    head(ws, r, ["Top changes", "Date", "Kind", "Impact", "Before", "", "After", "", "Next step"])
    for a, b in (("E", "F"), ("G", "H")):
        ws.merge_cells(f"{a}{r}:{b}{r}")
    for n in range(1, 11):
        i = r + n
        at = f"MATCH(LARGE({LOG(key)},{n}),{LOG(key)},0)"
        for c, src, fmt in (("B", "B", DATE), ("C", "D", None), ("D", "I", "0"), ("E", "F", None), ("G", "G", None), ("I", "K", None)):
            put(ws, f"{c}{i}", f'=IFERROR(INDEX({LOG(src)},{at}),"")', fmt).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        put(ws, f"A{i}", f'=IFERROR(INDEX({LOG("C")},{at})&": "&INDEX({LOG("E")},{at}),"")', bold=True)
        ws.merge_cells(f"E{i}:F{i}")
        ws.merge_cells(f"G{i}:H{i}")
        ws[f"D{i}"].alignment = Alignment(horizontal="left", vertical="top")
        grid(ws, i, 1, 9, 40)
    r += 12
    if monthly:
        head(ws, r, ["Campaigns by goal", "Started", "Month before", "Running now"])
        for i, g in enumerate(GOALS, r + 1):
            put(ws, f"A{i}", g)
            put(ws, f"B{i}", f'=COUNTIFS({between(CAMP("H"), "$B$4", "$B$5")},{CAMP("D")},$A{i})', "0;-0;-")
            put(ws, f"C{i}", f'=COUNTIFS({between(CAMP("H"), "$B$6", "$B$4-1")},{CAMP("D")},$A{i})', "0;-0;-")
            put(ws, f"D{i}", f'=COUNTIFS({CAMP("D")},$A{i},{CAMP("L")},"Running")+COUNTIFS({CAMP("D")},$A{i},{CAMP("L")},"Open")', "0;-0;-")
            for c in "BCD":
                ws[f"{c}{i}"].alignment = Alignment(horizontal="left")
            grid(ws, i, 1, 4)
        r += len(GOALS) + 2
        head(ws, r, ["Campaigns started", "Number", "Changes"])
        for n in range(12):
            i = r + 1 + n
            put(ws, f"A{i}", f"=EDATE($B$4,{n - 11})", "mmm yyyy").alignment = Alignment(horizontal="left")
            put(ws, f"B{i}", f"=COUNTIFS({between(CAMP('H'), f'$A{i}', f'EOMONTH($A{i},0)')})", "0").alignment = Alignment(horizontal="left")
            put(ws, f"C{i}", f"=COUNTIFS({between(LOG('B'), f'$A{i}', f'EOMONTH($A{i},0)')})", "0").alignment = Alignment(horizontal="left")
            grid(ws, i, 1, 3)
        ch = BarChart()
        ch.type, ch.style, ch.height, ch.width, ch.gapWidth = "col", 10, 7.4, 17, 60
        ch.title, ch.roundedCorners, ch.legend = "Campaigns started, by month", False, None
        ch.add_data(Reference(ws, min_col=2, min_row=r + 1, max_row=r + 12))
        ch.set_categories(Reference(ws, min_col=1, min_row=r + 1, max_row=r + 12))
        ch.series[0].graphicalProperties.solidFill = "1D5FBF"
        ch.dataLabels = DataLabelList(showVal=True, showSerName=False, showCatName=False, showLegendKey=False)
        ch.title.overlay, ch.x_axis.delete, ch.y_axis.delete, ch.x_axis.number_format, ch.y_axis.majorGridlines = False, False, True, "mmm yy", None
        ws.add_chart(ch, f"E{r}")
        r += 13
    else:
        head(ws, r, ["Offers that end soon", "Ends", "Days after this week", "Goal", "Reward", "", "Platform"])
        ws.merge_cells(f"E{r}:F{r}")
        for n in range(1, 21):
            i = r + n
            at = f"MATCH(SMALL({CAMP('O')},{n}),{CAMP('O')},0)"
            for c, src, fmt in (("A", "C", None), ("B", "I", DATE), ("D", "D", None), ("E", "F", None), ("G", "B", None)):
                put(ws, f"{c}{i}", f'=IFERROR(INDEX({CAMP(src)},{at}),"")', fmt, bold=c == "A").alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            put(ws, f"C{i}", f'=IF(B{i}="","",B{i}-$B$5)', "0").alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            ws.merge_cells(f"E{i}:F{i}")
            grid(ws, i, 1, 7, 27)
        r += 20
    page(ws, area=f"A1:I{r}")
    ws.freeze_panes = "A3"


def rate_check(ws):
    title(ws, "Rate check", "What a savings banner really pays. Simple interest by the month, rules read on the banks' pages on 25 December 2026.")
    widths(ws, 34, 12, 14, 14, 12, 74)
    for i, (n, v, fmt, note) in enumerate([("Balance, RM", 30000, "#,##0", "Any amount up to RM100,000."), ("Months you can leave it", 12, "0", "1 to 12."), ("Will you do the monthly tasks?", "Yes", None, "Card or bill payments, needed by Ryt Bank."), ("Is it new money for the bank?", "Yes", None, "Needed by Boost Bank, and by the 1% back at GXBank.")], 4):
        put(ws, f"A{i}", n, bold=True)
        entry(ws, f"B{i}", v, fmt)
        put(ws, f"C{i}", note, color="42527A").alignment = Alignment(vertical="center")
    choice(ws, "B6:B7", '"Yes,No"')
    v = DataValidation(type="whole", operator="between", formula1="1", formula2="12")
    ws.add_data_validation(v)
    v.add("B5")
    head(ws, 9, ["Offer", "Banner, %", "You earn, RM", "Real rate, %", "Place", "The condition"])
    head(ws, 9, ["Months locked", "Before, %", "After, %", "Base, %", "Cap, RM", "Needs", "Once", "1% back"], col=8)
    first, last = 10, 9 + len(OFFERS)
    for i, o in enumerate(OFFERS, first):
        put(ws, f"A{i}", o["name"], bold=True)
        put(ws, f"B{i}", o["banner"], "0.00")
        for c, v in zip("HIJKLMNO", (o.get("term"), o.get("early"), o.get("after"), o.get("base"), o.get("cap"), o.get("needs"), "Yes" if o.get("once") else None, "Yes" if o.get("back") else None), strict=True):
            put(ws, f"{c}{i}", v, "0.00" if c in "IJK" else "#,##0" if c == "L" else None)
        full = f'IF(N{i}="Yes",H{i},INT($B$5/H{i})*H{i})'
        # Tasks: capped top rate. New money missing: the later rate. No term: the banner. Term not reached: the early rate.
        put(ws, f"C{i}", f'=IF(M{i}="tasks",(MIN($B$4,L{i})*IF($B$6="Yes",B{i},K{i})+MAX($B$4-L{i},0)*K{i})/1200*$B$5,'
                         f'IF(AND(M{i}="new",$B$7<>"Yes"),$B$4/1200*J{i}*$B$5,IF(H{i}="",$B$4/1200*B{i}*$B$5,IF($B$5<H{i},$B$4/1200*I{i}*$B$5,'
                         f'$B$4/1200*(B{i}*{full}+J{i}*($B$5-{full}))+IF(AND(O{i}="Yes",$B$7="Yes",$B$4>=20000),MIN($B$4*0.01,400),0)))))', "#,##0", bold=True, size=12)
        put(ws, f"D{i}", f"=IF($B$4*$B$5=0,0,C{i}/$B$4/$B$5*1200)", "0.00")
        put(ws, f"E{i}", f"=RANK(C{i},$C${first}:$C${last})", "0")
        put(ws, f"F{i}", o["rule"])
        grid(ws, i, 1, 6, 42)
        for c in "BCDE":
            ws[f"{c}{i}"].alignment = Alignment(horizontal="left", vertical="top")
    ws.conditional_formatting.add(f"C{first}:C{last}", DataBarRule(start_type="num", start_value=0, end_type="max", color="8FC3E8"))
    ws.conditional_formatting.add(f"E{first}:E{last}", CellIsRule(operator="equal", formula=["1"], font=Font(name="Arial", bold=True, color="0E6F63")))
    r = last + 2
    put(ws, f"A{r}", "In one sentence", bold=True)
    best, top = f"INDEX(A{first}:A{last},MATCH(MAX(C{first}:C{last}),C{first}:C{last},0))", f"INDEX(A{first}:A{last},MATCH(MAX(B{first}:B{last}),B{first}:B{last},0))"
    put(ws, f"B{r}", f'="For "&$B$5&" months, "&{best}&" pays the most: RM"&TEXT(MAX(C{first}:C{last}),"#,##0")&". The biggest banner, "&{top}&", comes in place "&INDEX(E{first}:E{last},MATCH(MAX(B{first}:B{last}),B{first}:B{last},0))&"."', size=12, bold=True)
    ws.merge_cells(f"B{r}:F{r}")
    ws.row_dimensions[r].height = 34
    ch = BarChart()
    ch.type, ch.style, ch.height, ch.width, ch.gapWidth = "bar", 10, 8.5, 24, 45
    ch.title, ch.roundedCorners = "The banner and the real rate, % a year", False
    for col, colour in ((2, "B9CBDB"), (4, "1D5FBF")):
        ch.add_data(Reference(ws, min_col=col, min_row=9, max_row=last), titles_from_data=True)
        ch.series[-1].graphicalProperties.solidFill = colour
    ch.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
    ch.x_axis.scaling.orientation = "maxMin"
    ch.title.overlay, ch.legend.overlay, ch.legend.position = False, False, "b"
    ch.x_axis.delete, ch.y_axis.delete, ch.y_axis.majorGridlines = False, True, None
    ch.dataLabels = DataLabelList(showVal=True, showSerName=False, showCatName=False, showLegendKey=False)
    ws.add_chart(ch, f"A{r + 2}")
    put(ws, f"A{r + 21}", "Not financial advice. Rates change: check the bank's page first.", color="42527A").alignment = Alignment(wrap_text=False)
    page(ws, area=f"A1:F{r + 21}")


def partners(ws):
    title(ws, "Partners", "Eleven vendors of loyalty, referral and message tools, read on their own front pages, Google Ads Transparency Center and the Tranco list.")
    names = ["Vendor", "Google ads, 90 days", "Site rank, Dec 2025", "Site rank, Dec 2026", "Rank gain", "AI words per 1,000", "First 'agent' on the front page", "Months with that claim", "Attention"]
    head(ws, 4, names)
    widths(ws, 18, 13, 14, 14, 12, 13, 18, 14, 30)
    data = rows("vendors")
    for i, v in enumerate(data, 5):
        put(ws, f"A{i}", v["vendor"], bold=True)
        put(ws, f"B{i}", int(v["ads_90_days"]), "#,##0")
        put(ws, f"C{i}", int(v["rank_dec_2025"]) if v["rank_dec_2025"] else None, "#,##0")
        put(ws, f"D{i}", int(v["rank_dec_2026"]) if v["rank_dec_2026"] else None, "#,##0")
        put(ws, f"E{i}", f'=IF(OR(C{i}="",D{i}=""),"",C{i}/D{i}-1)', "+0%;-0%;0%")
        put(ws, f"F{i}", float(v["ai_per_1000_words"]), "0.0")
        put(ws, f"G{i}", day(v["first_agent_claim"]) or "Not yet", "mmm yyyy")
        put(ws, f"H{i}", f"=IF(ISNUMBER(G{i}),DATEDIF(G{i},'Start here'!$B$4,\"m\"),\"\")", "0")
        put(ws, f"I{i}", f'=IF(AND(ISNUMBER(E{i}),E{i}>=0.5,B{i}>=50),"Rising and advertising",IF(AND(ISNUMBER(E{i}),E{i}>=0.5),"Rising",IF(B{i}>=200,"Big advertiser","")))')
        for c in "BCDEFGH":
            ws[f"{c}{i}"].alignment = Alignment(horizontal="left", vertical="top")
        grid(ws, i, 1, 9)
    ws.conditional_formatting.add(f"B5:B{4 + len(VENDORS)}", DataBarRule(start_type="num", start_value=0, end_type="max", color="8FC3E8"))
    e = 6 + len(VENDORS)
    for k, t in enumerate(["A lower rank means a more popular site. Braze and OneSignal rank high partly because their code runs inside customers' apps.", "Google rounds large ad counts. Only Google is counted: no Meta, no LinkedIn, no events.", "Vendors choose their own words. Ask for a customer in this market before you believe a claim."]):
        put(ws, f"A{e + k}", t, color="42527A").alignment = Alignment(wrap_text=False)
    ws.freeze_panes = "B5"
    page(ws)


def lists(ws):
    title(ws, "Lists", "Add a platform at the end of column A, and it appears in the menus.")
    head(ws, 4, ["Platform", "Kind", "Good for", "Goal", "Reward"])
    widths(ws, 24, 14, 14, 14, 14, 4, 10, 90)
    for col, values in (("A", [p["name"] for p in PLAYERS.values()]), ("B", KINDS), ("C", ["Customer", "Platform", "Neutral"]), ("D", GOALS), ("E", ["Sure", "Draw", "Better rate"])):
        for i, v in enumerate(values, 5):
            put(ws, f"{col}{i}", v)
    head(ws, 4, ["Impact", "How to choose the score"], col=7)
    for i, (n, t) in enumerate([(5, "Most customers earn less, pay more or lose the service. Or a rival moves the whole market."), (4, "A new product, or new terms for a large group of customers."), (3, "One group of customers notices, or one competitor learns something."), (2, "A small step, a test or a new end date."), (1, "Words or pictures only.")], 5):
        put(ws, f"G{i}", n, bold=True).alignment = Alignment(horizontal="left")
        put(ws, f"H{i}", t)
    head(ws, 11, ["Kind", "What belongs there"], col=7)
    for i, (n, t) in enumerate([("Product", "Something new to use, or something gone."), ("Journey", "Pages, menus, sign-up steps, and what the first screen asks people to do."), ("Campaign", "Offers, events, stamp cards, referrals and draws."), ("Terms", "Rates, fees, limits, conditions and end dates."), ("Message", "Headlines, claims and the words a platform uses about itself.")], 12):
        put(ws, f"G{i}", n, bold=True)
        put(ws, f"H{i}", t)
    page(ws)


def main():
    wb = Workbook()
    sheets = [wb.active] + [wb.create_sheet() for _ in range(7)]
    for ws, n in zip(sheets, ("Start here", "Weekly report", "Monthly report", "Change log", "Campaigns", "Rate check", "Partners", "Lists"), strict=True):
        ws.title = n
    s = {w.title: w for w in sheets}
    start(s["Start here"])
    report(s["Weekly report"], False)
    report(s["Monthly report"], True)
    a, b = log(s["Change log"]), campaigns(s["Campaigns"])
    rate_check(s["Rate check"])
    partners(s["Partners"])
    lists(s["Lists"])
    wb.properties.title, wb.properties.creator = "Market tracker", "Amrin Barata"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(a, "changes,", b, "campaigns in", OUT.name)


if __name__ == "__main__":
    main()
