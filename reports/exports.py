import csv
from decimal import Decimal
from io import BytesIO

from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# A cell starting with one of these could be run as a formula when opened in Excel.
FORMULA_PREFIXES = ('=', '+', '-', '@', '\t', '\r')


def clean(value, for_xlsx):
    """Make a value safe to write: neutralise spreadsheet formulas, convert types."""
    if value is None:
        return ''
    if isinstance(value, Decimal):
        return float(value) if for_xlsx else str(value)
    if isinstance(value, str) and value.startswith(FORMULA_PREFIXES):
        return "'" + value
    return value


def export_response(base_name, headers, rows, fmt):
    filename = f'{base_name}-{timezone.localdate().isoformat()}'
    if fmt == 'xlsx':
        return _xlsx(filename, base_name, headers, rows)
    return _csv(filename, headers, rows)


def _csv(filename, headers, rows):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
    response.write('\ufeff')  # lets Excel open UTF-8 correctly
    writer = csv.writer(response)
    writer.writerow(headers)
    for row in rows:
        writer.writerow([clean(v, False) for v in row])
    return response


def _xlsx(filename, title, headers, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='1E3A8A')
        cell.alignment = Alignment(horizontal='center', vertical='center')
    widths = [len(str(h)) for h in headers]
    for row in rows:
        values = [clean(v, True) for v in row]
        ws.append(values)
        for i, v in enumerate(values):
            widths[i] = max(widths[i], len(str(v)))
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = min(width + 3, 45)
    ws.freeze_panes = 'A2'

    buffer = BytesIO()
    wb.save(buffer)
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
    return response