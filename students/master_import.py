import csv
import io

from django.db import transaction

from .models import Branch, MasterStudent

REQUIRED = ['enrollment_no', 'name', 'branch', 'graduation_year']


def decode_upload(upload):
    raw = upload.read()
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        return raw.decode('cp1252', errors='replace')


def import_master_csv(upload):
    """Returns (added, updated, errors). Nothing is saved if there are any errors."""
    reader = csv.DictReader(io.StringIO(decode_upload(upload)))
    headers = [h.strip().lower().replace(' ', '_') for h in (reader.fieldnames or [])]
    missing = [c for c in REQUIRED if c not in headers]
    if missing:
        return 0, 0, ['Missing column(s): ' + ', '.join(missing)
                      + '. Download the sample file to see the format.']
    reader.fieldnames = headers

    branches = {b.code.upper(): b for b in Branch.objects.all()}
    rows, errors, seen = [], [], set()

    for line_no, row in enumerate(reader, start=2):
        enrollment = (row.get('enrollment_no') or '').strip().upper()
        name = ' '.join((row.get('name') or '').split())
        code = (row.get('branch') or '').strip().upper()
        year_text = (row.get('graduation_year') or '').strip()

        if not any([enrollment, name, code, year_text]):
            continue  # blank line

        problems = []
        if not enrollment:
            problems.append('enrollment_no is empty')
        elif len(enrollment) > 30:
            problems.append('enrollment_no is too long')
        elif enrollment in seen:
            problems.append('enrollment_no appears twice in the file')
        if not name:
            problems.append('name is empty')
        elif len(name) > 100:
            problems.append('name is too long')
        if code not in branches:
            problems.append(f'unknown branch "{code}"')
        year = None
        try:
            year = int(year_text)
        except ValueError:
            problems.append('graduation_year must be a number')
        else:
            if not 2000 <= year <= 2100:
                problems.append('graduation_year must be between 2000 and 2100')

        if problems:
            errors.append(f'Row {line_no}: ' + '; '.join(problems))
            continue
        seen.add(enrollment)
        rows.append((enrollment, name, branches[code], year))

    if not rows and not errors:
        errors.append('The file has no student rows.')
    if errors:
        return 0, 0, errors

    added = updated = 0
    with transaction.atomic():
        for enrollment, name, branch, year in rows:
            _, created = MasterStudent.objects.update_or_create(
                enrollment_no=enrollment,
                defaults={'name': name, 'branch': branch, 'graduation_year': year})
            if created:
                added += 1
            else:
                updated += 1
    return added, updated, []