from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.models.estimate import Estimate

THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=10)
TITLE_FONT = Font(bold=True, size=16)
SUBTITLE_FONT = Font(bold=True, size=11)

TYPE_LABELS = {
    "material": "材料費",
    "labor": "労務費",
    "expense": "諸経費",
}


def generate_estimate_excel(estimate: Estimate) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "見積書"

    # Column widths
    col_widths = [6, 12, 40, 12, 8, 15, 15, 20]
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # Title
    ws.merge_cells("A1:H1")
    cell = ws["A1"]
    cell.value = "御 見 積 書"
    cell.font = TITLE_FONT
    cell.alignment = Alignment(horizontal="center")

    # Estimate info
    ws["A3"] = "見積番号："
    ws["B3"] = estimate.estimate_no
    ws["A4"] = "見積日："
    ws["B4"] = str(estimate.estimate_date)
    ws["A5"] = "有効期限："
    ws["B5"] = str(estimate.valid_until) if estimate.valid_until else ""

    # Customer info
    if estimate.project and estimate.project.customer:
        ws["A7"] = f"{estimate.project.customer.name} 御中"
        ws["A7"].font = SUBTITLE_FONT

    # Title
    ws["A9"] = "件名："
    ws["B9"] = estimate.title
    ws["B9"].font = SUBTITLE_FONT

    # Total summary
    ws["A11"] = "合計金額（税込）"
    ws["A11"].font = SUBTITLE_FONT
    ws.merge_cells("B11:C11")
    ws["B11"] = float(estimate.total_amount)
    ws["B11"].font = Font(bold=True, size=14)
    ws["B11"].number_format = '¥#,##0'

    # Detail header
    row = 13
    headers = ["No.", "分類", "品名・内容", "数量", "単位", "単価", "金額", "備考"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.border = THIN_BORDER
        cell.alignment = Alignment(horizontal="center")

    # Items
    sorted_items = sorted(estimate.items, key=lambda x: x.item_no)
    for item in sorted_items:
        row += 1
        values = [
            item.item_no,
            TYPE_LABELS.get(item.item_type, item.item_type),
            item.description,
            float(item.quantity),
            item.unit or "",
            float(item.unit_price),
            float(item.amount),
            item.notes or "",
        ]
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.border = THIN_BORDER
            if col in (6, 7):
                cell.number_format = '#,##0'

    # Subtotal, tax, total
    row += 2
    ws.cell(row=row, column=5, value="小計").font = SUBTITLE_FONT
    ws.cell(row=row, column=7, value=float(estimate.subtotal_amount)).number_format = '¥#,##0'
    ws.cell(row=row, column=7).border = THIN_BORDER

    row += 1
    ws.cell(row=row, column=5, value=f"消費税（{estimate.tax_rate}%）")
    ws.cell(row=row, column=7, value=float(estimate.tax_amount)).number_format = '¥#,##0'
    ws.cell(row=row, column=7).border = THIN_BORDER

    row += 1
    ws.cell(row=row, column=5, value="合計").font = SUBTITLE_FONT
    ws.cell(row=row, column=7, value=float(estimate.total_amount)).number_format = '¥#,##0'
    ws.cell(row=row, column=7).font = Font(bold=True, size=12)
    ws.cell(row=row, column=7).border = THIN_BORDER

    # Notes
    if estimate.notes:
        row += 2
        ws.cell(row=row, column=1, value="備考：").font = SUBTITLE_FONT
        row += 1
        ws.cell(row=row, column=1, value=estimate.notes)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
