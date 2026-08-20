"""One-time migration: load the existing tracking spreadsheets into the app's
database, so nobody starts from a blank system.

Usage:
    python import_excel.py "path/to/Parts Stock List JT-PTW TW.xlsx" \
                            "path/to/01_Repair Tracking List_2026.xlsx" \
                            "path/to/Inventory_components.xlsx"

Safe to re-run: it does not de-duplicate, so only run it once against a given
database. If you need to redo it, delete instance/ptwtw.db first (this also
wipes any user accounts and manual edits made in the app).

This is a best-effort import of legacy, hand-maintained spreadsheets that
mix conventions across sheets/years. Spot-check the results in the app after
running -- especially Inventory Components, whose source sheet is a freeform
cabinet/drawer grid rather than a normal table.
"""

import sys
from datetime import datetime, date

import openpyxl

sys.path.insert(0, ".")

from app import create_app, db
from app.models import Component, RepairJob, StockItem


def _s(value):
    if value is None:
        return None
    return str(value).strip() or None


def _f(value):
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _d(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return None


def import_hitachi_jig(wb):
    if "Hitachi Jig" not in wb.sheetnames:
        return 0
    ws = wb["Hitachi Jig"]
    count = 0
    for row in ws.iter_rows(min_row=3, values_only=True):
        part_number, part_name, qty, unit, status, model, date_update = (row + (None,) * 7)[:7]
        if not part_name:
            continue
        db.session.add(
            StockItem(
                part_number=_s(part_number),
                part_name=_s(part_name),
                qty=_f(qty) or 0,
                unit=_s(unit),
                category="Jig",
                status=_s(status),
                model=_s(model),
                date_updated=_d(date_update),
                updated_by="import",
            )
        )
        count += 1
    return count


def import_kla_stock(wb):
    if "Copy of KLA stock" not in wb.sheetnames:
        return 0
    ws = wb["Copy of KLA stock"]
    count = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        date_update, part_number, part_name, qty, category, status, model = (row + (None,) * 7)[:7]
        if not part_name:
            continue
        db.session.add(
            StockItem(
                part_number=_s(part_number),
                part_name=_s(part_name),
                qty=_f(qty) or 0,
                category=_s(category) or "KLA",
                status=_s(status),
                model=_s(model),
                date_updated=_d(date_update),
                updated_by="import",
            )
        )
        count += 1
    return count


def import_hitachi_in_out(wb):
    """'Hitachi Parts In & Out' is a customer exchange/repair log -> RepairJob."""
    if "Hitachi Parts In & Out" not in wb.sheetnames:
        return 0
    ws = wb["Hitachi Parts In & Out"]
    count = 0
    for row in ws.iter_rows(min_row=3, values_only=True):
        (date_update, parts_name, qty, from1, in_date, out_date, customer, returned_in_date,
         from2, out_date2, destination, status, part_number, personnel, remark) = (row + (None,) * 15)[:15]
        if not parts_name or "[Example]" in str(parts_name):
            continue
        remarks_bits = []
        if from1:
            remarks_bits.append(f"From: {from1}")
        if returned_in_date:
            remarks_bits.append(f"Returned in: {_d(returned_in_date)}")
        if from2:
            remarks_bits.append(f"Return from: {from2}")
        if remark:
            remarks_bits.append(str(remark))
        db.session.add(
            RepairJob(
                sales_pic=_s(personnel),
                customer=_s(customer),
                type=f"Hitachi exchange: {_s(parts_name)}",
                part_number=_s(part_number),
                qty=_s(qty),
                in_date=_d(in_date),
                status=_s(status),
                out_date=_d(out_date2) or _d(out_date),
                oem="Hitachi",
                location=_s(destination),
                remarks="; ".join(remarks_bits) or None,
                user_name=_s(personnel),
                updated_by="import",
            )
        )
        count += 1
    return count


def import_repair_2026(wb):
    if "2026" not in wb.sheetnames:
        return 0
    ws = wb["2026"]
    count = 0
    for row in ws.iter_rows(min_row=5, values_only=True):
        (no, sales_pic, customer, po_no, service_report_no, type_, part_number, serial_number,
         qty, in_date, status, out_date, resource, resource2, *_rest) = (row + (None,) * 27)[:27]
        location_shelf = row[18] if len(row) > 18 else None
        note = row[19] if len(row) > 19 else None
        oem = row[20] if len(row) > 20 else None
        department = row[21] if len(row) > 21 else None
        remarks = row[22] if len(row) > 22 else None
        location = row[23] if len(row) > 23 else None
        due = row[24] if len(row) > 24 else None
        user_name = row[25] if len(row) > 25 else None

        if not customer and not part_number and not type_:
            continue

        resource_combined = ", ".join(_s(r) for r in (resource, resource2) if _s(r))

        db.session.add(
            RepairJob(
                job_no=_s(no),
                sales_pic=_s(sales_pic),
                customer=_s(customer),
                po_no=_s(po_no),
                service_report_no=_s(service_report_no),
                type=_s(type_),
                part_number=_s(part_number),
                serial_number=_s(serial_number),
                qty=_s(qty),
                in_date=_d(in_date),
                status=_s(status),
                out_date=_d(out_date),
                resource=resource_combined or None,
                location_shelf=_s(location_shelf),
                note=_s(note),
                oem=_s(oem),
                department=_s(department),
                remarks=_s(remarks),
                location=_s(location),
                due=_s(due),
                user_name=_s(user_name),
                updated_by="import",
            )
        )
        count += 1
    return count


# Cabinet blocks in Inventory_components / Sheet1: each cabinet has 6 drawer
# "slots" laid out as (name_col, qty_col) pairs, repeating down the sheet.
# A slot's cell holds an int = "this is drawer N from here down", or text =
# a component/tool stored in the current drawer (qty read from the next
# column when numeric, else left blank -- covers both the bin-only sections
# like resistors, and the counted sections like the SMD logic ICs).
CABINET_START_COLS = {
    "Cabinet 1": 2,
    "Cabinet 2": 15,
    "Cabinet 3": 28,
    "Cabinet 4": 41,
}


def import_components(wb):
    if "Sheet1" not in wb.sheetnames:
        return 0
    ws = wb["Sheet1"]
    count = 0
    for cabinet, start_col in CABINET_START_COLS.items():
        for slot in range(6):
            name_col = start_col + slot * 2
            qty_col = name_col + 1
            current_drawer = None
            for r in range(1, ws.max_row + 1):
                val = ws.cell(row=r, column=name_col).value
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    current_drawer = int(val)
                    continue
                if isinstance(val, str) and val.strip() and current_drawer is not None:
                    qty_val = ws.cell(row=r, column=qty_col).value
                    qty = _f(qty_val) if isinstance(qty_val, (int, float)) else None
                    db.session.add(
                        Component(
                            cabinet=cabinet,
                            drawer_no=str(current_drawer),
                            component_name=val.strip(),
                            qty=qty,
                            updated_by="import",
                        )
                    )
                    count += 1
    return count


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)

    stock_path, repair_path, components_path = sys.argv[1:4]

    app = create_app()
    with app.app_context():
        print("Loading workbooks (this can take a few seconds)...")
        stock_wb = openpyxl.load_workbook(stock_path, data_only=True)
        repair_wb = openpyxl.load_workbook(repair_path, data_only=True)
        components_wb = openpyxl.load_workbook(components_path, data_only=True)

        n1 = import_hitachi_jig(stock_wb)
        n2 = import_kla_stock(stock_wb)
        n3 = import_hitachi_in_out(stock_wb)
        n4 = import_repair_2026(repair_wb)
        n5 = import_components(components_wb)

        db.session.commit()

        print(f"Imported {n1} Hitachi Jig stock items")
        print(f"Imported {n2} KLA stock items")
        print(f"Imported {n3} Hitachi Parts In & Out jobs (as repair jobs)")
        print(f"Imported {n4} repair jobs from the 2026 sheet")
        print(f"Imported {n5} inventory components")
        print("Done. Review the data in the app -- this was a best-effort migration.")


if __name__ == "__main__":
    main()
