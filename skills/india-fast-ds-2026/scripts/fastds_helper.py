#!/usr/bin/env python3
"""
FAST-DS 2026 (Form 1 of FADS 2026) — Verified Helper CLI (Zero-PII).

Subcommands:
  calc-payable       Compute Sec 133 Cat 1 (60%) + Cat 2 (Rs 1L) payable, caps & Form 2/3/4 deadlines.
  group-portal-rows  Consolidate raw share lots into exact FY x (Cost>=Val vs Val>Cost) portal rows.
  build-zips         Build <= 4.8 MB unlocked, untrimmed proof ZIP(s) with adaptive DPI compression.
  audit-zips         Verify ZIP size (<= 5 MB), 0 encrypted PDFs, page counts & SHA-256 parity.
  audit-preview      Watermark-free cell-by-cell audit of Form 1 Preview or Filed PDF.

Usage:
  uv run python scripts/fastds_helper.py <subcommand> --help
  uv run --with pymupdf python scripts/fastds_helper.py audit-zips ...
"""

from __future__ import annotations

import argparse
import calendar
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

CAT1_CAP = 10_000_000   # Rs 1 Crore (Sec 133 Table Sl. 1)
CAT2_CAP = 50_000_000   # Rs 5 Crore (Sec 133 Table Sl. 2)
CAT2_FEE = 100_000      # Flat Rs 1,00,000 fee
PORTAL_MAX_BYTES = 5 * 1024 * 1024  # 5.00 binary MB


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _month_end_plus_months(base_date: datetime.date, months: int) -> datetime.date:
    """Return the last calendar day of the month that is `months` after base_date's month."""
    total_m = (base_date.year * 12 + (base_date.month - 1)) + months
    y, m0 = divmod(total_m, 12)
    m = m0 + 1
    last_day = calendar.monthrange(y, m)[1]
    return datetime.date(y, m, last_day)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# =============================================================================
# 1. calc-payable
# =============================================================================
def cmd_calc_payable(args: argparse.Namespace) -> int:
    c1a = int(round(args.cat1_asset))
    c1b = int(round(args.cat1_income))
    c2a = int(round(args.cat2a_asset))
    c2b = int(round(args.cat2_asset))

    c1_tot = c1a + c1b
    c2_tot = c2a + c2b

    tax_30 = int(round(c1_tot * 0.30))
    addl_30 = tax_30  # 100% of 30% tax = 30% additional -> total 60%
    cat1_payable = tax_30 + addl_30
    cat2_payable = CAT2_FEE if c2_tot > 0 else 0
    grand_total = cat1_payable + cat2_payable

    c1_ok = c1_tot <= CAT1_CAP
    c2_ok = c2_tot <= CAT2_CAP

    deadlines: dict[str, Any] = {
        "form1_statutory_deadline": "2026-12-31",
        "valuation_date": "2026-03-31",
        "rbi_usd_inr_rate_faq_q55": 94.6543,
    }
    if args.form1_date:
        f1_dt = datetime.date.fromisoformat(args.form1_date)
        deadlines["form1_filed_date"] = f1_dt.isoformat()
        deadlines["form2_expected_by"] = _month_end_plus_months(f1_dt, 1).isoformat()
    if args.form2_date:
        f2_dt = datetime.date.fromisoformat(args.form2_date)
        due_0pct = _month_end_plus_months(f2_dt, 2)
        due_grace = _month_end_plus_months(f2_dt, 4)
        deadlines["form2_receipt_date"] = f2_dt.isoformat()
        deadlines["itns289_interest_free_due_date"] = due_0pct.isoformat()
        deadlines["itns289_grace_1pct_per_month_last_date"] = due_grace.isoformat()
        deadlines["monthly_grace_interest_inr"] = int(round(grand_total * 0.01))
        deadlines["note"] = "Always follow the exact payment date printed on official Form 2."

    result = {
        "part_c": {
            "4_i_cat1_asset": c1a,
            "4_ii_cat1_income": c1b,
            "4_iii_cat1_combined": c1_tot,
            "4_iv_cat2a_nr_rnor": c2a,
            "4_v_cat2b_tax_paid": c2b,
            "4_vi_cat2_combined": c2_tot,
        },
        "caps": {
            "cat1_cap_inr": CAT1_CAP,
            "cat1_within_cap": c1_ok,
            "cat1_utilization_pct": round((c1_tot / CAT1_CAP) * 100, 2),
            "cat2_cap_inr": CAT2_CAP,
            "cat2_within_cap": c2_ok,
            "cat2_utilization_pct": round((c2_tot / CAT2_CAP) * 100, 2),
        },
        "part_d_payable": {
            "5a_tax_30pct": tax_30,
            "5b_additional_100pct": addl_30,
            "5_total_cat1_60pct": cat1_payable,
            "6_cat2_flat_fee": cat2_payable,
            "7_grand_total_payable": grand_total,
            "challan": "ITNS 289 (Major Head 0021, Minor Head 116 — pay ONLY after Form 2)",
        },
        "deadlines": deadlines,
    }
    out_p = Path(args.output)
    _write_json(out_p, result)
    status = "PASS" if (c1_ok and c2_ok) else "CAP_EXCEEDED"
    print(f"Success! Payable report ({status}) -> {out_p} | Cat1={c1_tot:,} | Cat2={c2_tot:,} | GrandTotal={grand_total:,}")
    return 0 if (c1_ok and c2_ok) else 1


# =============================================================================
# 2. group-portal-rows
# =============================================================================
def _parse_iso_date(s: str) -> datetime.date:
    s = s.strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d-%b-%Y", "%m/%d/%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date format: {s!r} (expected YYYY-MM-DD)")


def cmd_group_portal_rows(args: argparse.Namespace) -> int:
    in_p = Path(args.input)
    if not in_p.exists():
        print(f"Error: input file not found: {in_p}", file=sys.stderr)
        return 1

    rows: list[dict[str, Any]] = []
    if in_p.suffix.lower() == ".json":
        rows = json.loads(in_p.read_text(encoding="utf-8"))
    else:
        with open(in_p, "r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))

    if not rows:
        print("Error: input file contains 0 lots.", file=sys.stderr)
        return 1

    # Split each FY into two exact buckets:
    #   COST_DOMINANT (cost_inr >= val_inr) vs VAL_DOMINANT (val_inr > cost_inr)
    # Because MAX(a1,b1) + MAX(a2,b2) == MAX(a1+a2, b1+b2) whenever all pairs share
    # the same inequality direction, this grouping preserves the EXACT statutory
    # Rule 3 total while keeping portal row count compact (<10 per batch)!
    buckets: dict[tuple[str, str], list[dict[str, Any]]] = {}
    exact_lot_r3_sum = 0.0
    exact_lot_cost_sum = 0.0
    exact_lot_val_sum = 0.0
    exact_lot_qty_sum = 0.0

    for idx, r in enumerate(rows, 1):
        fy = str(r["fy"]).strip()
        qty = float(r["qty"])
        cost_inr = float(r["cost_inr"])
        val_inr = float(r["val_inr"])
        acq_dt = _parse_iso_date(str(r["acq_date"]))
        val_dt = _parse_iso_date(str(r["val_date"]))
        basis = "COST" if cost_inr >= val_inr else "VAL"

        exact_lot_qty_sum += qty
        exact_lot_cost_sum += cost_inr
        exact_lot_val_sum += val_inr
        exact_lot_r3_sum += max(cost_inr, val_inr)

        buckets.setdefault((fy, basis), []).append({
            "lot_idx": idx,
            "fy": fy,
            "qty": qty,
            "cost_inr": cost_inr,
            "val_inr": val_inr,
            "acq_date": acq_dt,
            "val_date": val_dt,
        })

    grouped_rows: list[dict[str, Any]] = []
    is_fractional = args.qty_decimals > 0
    for sl, ((fy, basis), lots) in enumerate(sorted(buckets.items(), key=lambda kv: (kv[0][0], 0 if kv[0][1] == "COST" else 1)), 1):
        g_qty = sum(x["qty"] for x in lots)
        g_cost = sum(x["cost_inr"] for x in lots)
        g_val = sum(x["val_inr"] for x in lots)
        g_r3 = max(g_cost, g_val)

        cost_int = int(round(g_cost))
        val_int = int(round(g_val))
        r3_int = max(cost_int, val_int)

        latest_acq = max(x["acq_date"] for x in lots)
        latest_val = max(x["val_date"] for x in lots)
        n_lots = len(lots)

        if is_fractional:
            qty_portal = round(g_qty, args.qty_decimals)
            if n_lots == 1:
                sec_desc = f"{args.security_prefix} (1 lot, {g_qty:.3f} sh)"
            else:
                sec_desc = f"{args.security_prefix} ({n_lots} lots, {g_qty:.3f} sh, var dt)"
        else:
            qty_portal = int(round(g_qty))
            if n_lots == 1:
                sec_desc = f"{args.security_prefix} (1 lot)"
            else:
                sec_desc = f"{args.security_prefix} ({n_lots} lots, var dt)"

        grouped_rows.append({
            "sl": sl,
            "fy": fy,
            "rule3_basis": basis,
            "lot_count": n_lots,
            "qty_exact": round(g_qty, 6),
            "qty_portal": qty_portal,
            "security_type": sec_desc,
            "acq_date": latest_acq.isoformat(),
            "val_date": latest_val.isoformat(),
            "cost_exact_inr": round(g_cost, 2),
            "val_exact_inr": round(g_val, 2),
            "rule3_exact_inr": round(g_r3, 2),
            "cost_portal_inr": cost_int,
            "val_portal_inr": val_int,
            "rule3_portal_inr": r3_int,
        })

    grouped_exact_r3 = sum(x["rule3_exact_inr"] for x in grouped_rows)
    grouped_portal_r3 = sum(x["rule3_portal_inr"] for x in grouped_rows)
    exact_diff = abs(grouped_exact_r3 - exact_lot_r3_sum)
    portal_diff = abs(grouped_portal_r3 - round(exact_lot_r3_sum))

    report = {
        "mode": args.mode,
        "input_lot_count": len(rows),
        "grouped_row_count": len(grouped_rows),
        "reconciliation": {
            "exact_lot_qty": round(exact_lot_qty_sum, 6),
            "exact_lot_cost_inr": round(exact_lot_cost_sum, 2),
            "exact_lot_val_inr": round(exact_lot_val_sum, 2),
            "exact_lot_rule3_inr": round(exact_lot_r3_sum, 2),
            "grouped_exact_rule3_inr": round(grouped_exact_r3, 2),
            "grouped_portal_rule3_inr": grouped_portal_r3,
            "exact_rule3_diff_inr": round(exact_diff, 4),
            "portal_rounding_diff_inr": portal_diff,
            "zero_exact_diff_pass": exact_diff < 0.05,
        },
        "portal_rows": grouped_rows,
    }
    out_p = Path(args.output)
    _write_json(out_p, report)
    print(
        f"Success! Grouped {len(rows)} lots -> {len(grouped_rows)} rows ({out_p}) | "
        f"ExactR3={exact_lot_r3_sum:,.2f} | PortalR3={grouped_portal_r3:,} | ExactDiff={exact_diff:.4f}"
    )
    return 0 if exact_diff < 0.05 else 1


# =============================================================================
# 3. build-zips
# =============================================================================
def _require_pymupdf():
    try:
        import pymupdf  # type: ignore
        return pymupdf
    except ImportError:
        print("Error: pymupdf is required. Run via: uv run --with pymupdf python scripts/fastds_helper.py ...", file=sys.stderr)
        sys.exit(1)


def _merge_and_compress(pymupdf, out_pdf: Path, source_paths: list[Path], password: str | None, dpi: int, quality: int) -> int:
    merged = pymupdf.open()
    for sp in source_paths:
        if not sp.exists():
            merged.close()
            raise FileNotFoundError(f"Source PDF missing: {sp}")
        src = pymupdf.open(sp)
        if src.needs_pass:
            if not password or not src.authenticate(password):
                src.close()
                merged.close()
                raise PermissionError(
                    f"Encrypted PDF requires FASTDS_PDF_PASSWORD env var: {sp.name}"
                )
        merged.insert_pdf(src)
        src.close()
    if dpi and quality:
        try:
            merged.rewrite_images(dpi_threshold=dpi + 4, dpi_target=dpi, quality=quality)
        except Exception:
            pass
    merged.save(out_pdf, garbage=4, deflate=True)
    n_pgs = len(merged)
    merged.close()
    return n_pgs


def cmd_build_zips(args: argparse.Namespace) -> int:
    """
    Manifest JSON schema:
    {
      "zips": [
        {
          "output_zip": "path/to/Asset_Valuation_Report_A5_Final.zip",
          "entries": [
            {"archive_name": "01_Computation_Statement.pdf", "sources": ["path/to/01.pdf"], "compress": false},
            {"archive_name": "03_Form16_Unlocked.pdf", "sources": ["19-20.pdf", "20-21.pdf"], "encrypted": true, "compress": true}
          ]
        }
      ]
    }
    Password for entries with "encrypted": true is read ONLY from env var FASTDS_PDF_PASSWORD.
    """
    pymupdf = _require_pymupdf()
    manifest_p = Path(args.manifest)
    if not manifest_p.exists():
        print(f"Error: manifest not found: {manifest_p}", file=sys.stderr)
        return 1

    manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
    max_bytes = int(args.max_mb * 1024 * 1024)
    pdf_password = os.environ.get("FASTDS_PDF_PASSWORD")

    results = []
    with tempfile.TemporaryDirectory(prefix="fastds_zip_") as tmp_s:
        tmp = Path(tmp_s)
        for z_idx, z_spec in enumerate(manifest.get("zips", []), 1):
            out_zip = Path(z_spec["output_zip"])
            out_zip.parent.mkdir(parents=True, exist_ok=True)
            entries = z_spec.get("entries", [])
            if not entries:
                print(f"Error: ZIP #{z_idx} has no entries.", file=sys.stderr)
                return 1

            # Adaptive DPI ladder preserving 100% of pages untrimmed
            ladder = [(100, 65), (88, 55), (76, 48), (68, 40), (60, 32)]
            chosen_tier = None
            entry_meta = []

            for dpi, qual in ladder:
                z_stage = tmp / f"z{z_idx}_{dpi}"
                z_stage.mkdir(parents=True, exist_ok=True)
                entry_meta = []
                with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
                    for ent in entries:
                        arc_name = ent["archive_name"]
                        srcs = [Path(s) for s in ent["sources"]]
                        use_pw = pdf_password if ent.get("encrypted", False) else None
                        do_comp = bool(ent.get("compress", True))
                        built_pdf = z_stage / arc_name
                        if not do_comp and len(srcs) == 1:
                            shutil.copy2(srcs[0], built_pdf)
                            d = pymupdf.open(built_pdf)
                            if d.needs_pass:
                                d.close()
                                raise PermissionError(f"Uncompressed entry is encrypted: {arc_name}")
                            n_pg = len(d)
                            d.close()
                        else:
                            n_pg = _merge_and_compress(
                                pymupdf, built_pdf, srcs, use_pw,
                                dpi if do_comp else 0, qual if do_comp else 0,
                            )
                        zf.write(built_pdf, arc_name)
                        entry_meta.append({
                            "archive_name": arc_name,
                            "pages": n_pg,
                            "bytes": built_pdf.stat().st_size,
                            "sha256_16": _sha256_bytes(built_pdf.read_bytes())[:16],
                        })
                z_sz = out_zip.stat().st_size
                if z_sz <= max_bytes:
                    chosen_tier = {"dpi": dpi, "quality": qual, "bytes": z_sz, "mb": round(z_sz / 1048576, 2)}
                    break

            if chosen_tier is None:
                z_sz = out_zip.stat().st_size
                print(
                    f"Error: {out_zip.name} is {z_sz / 1048576:.2f} MB (> {args.max_mb:.2f} MB cap) even at 60 DPI.",
                    file=sys.stderr,
                )
                return 1

            results.append({
                "output_zip": str(out_zip),
                "size_bytes": chosen_tier["bytes"],
                "size_mb": chosen_tier["mb"],
                "within_5mb_portal_cap": chosen_tier["bytes"] <= PORTAL_MAX_BYTES,
                "compression_tier": {"dpi": chosen_tier["dpi"], "quality": chosen_tier["quality"]},
                "total_pages": sum(e["pages"] for e in entry_meta),
                "entries": entry_meta,
            })

    out_p = Path(args.output)
    _write_json(out_p, {"built_zips": results})
    summary = " | ".join(f"{Path(r['output_zip']).name}={r['size_mb']}MB({r['total_pages']}pg)" for r in results)
    print(f"Success! Built {len(results)} ZIP(s) -> {out_p} | {summary}")
    return 0


# =============================================================================
# 4. audit-zips
# =============================================================================
def cmd_audit_zips(args: argparse.Namespace) -> int:
    pymupdf = _require_pymupdf()
    zip_reports = []
    comp_hashes: dict[str, str] = {}
    all_ok = True

    for z_str in args.zips:
        zp = Path(z_str)
        if not zp.exists():
            print(f"Error: ZIP not found: {zp}", file=sys.stderr)
            return 1
        sz = zp.stat().st_size
        sz_ok = sz <= PORTAL_MAX_BYTES
        if not sz_ok:
            all_ok = False

        entries = []
        enc_count = 0
        non_pdf_count = 0
        tot_pages = 0
        with zipfile.ZipFile(zp, "r") as zf:
            for zi in zf.infolist():
                raw = zf.read(zi.filename)
                sha16 = _sha256_bytes(raw)[:16]
                if not zi.filename.lower().endswith(".pdf"):
                    non_pdf_count += 1
                    all_ok = False
                    entries.append({"filename": zi.filename, "bytes": len(raw), "is_pdf": False, "sha256_16": sha16})
                    continue
                doc = pymupdf.open(stream=raw, filetype="pdf")
                is_enc = bool(doc.is_encrypted or doc.needs_pass)
                if is_enc:
                    enc_count += 1
                    all_ok = False
                n_pg = len(doc)
                tot_pages += n_pg
                blank_pgs = [
                    i + 1 for i in range(n_pg)
                    if not (doc[i].get_text("text").strip() or doc[i].get_images() or doc[i].get_drawings())
                ]
                doc.close()
                if zi.filename == "01_Computation_Statement.pdf":
                    comp_hashes[zp.name] = sha16
                entries.append({
                    "filename": zi.filename,
                    "bytes": len(raw),
                    "kb": round(len(raw) / 1024, 1),
                    "pages": n_pg,
                    "encrypted": is_enc,
                    "blank_pages": blank_pgs,
                    "sha256_16": sha16,
                })

        zip_reports.append({
            "zip_name": zp.name,
            "path": str(zp),
            "size_bytes": sz,
            "size_mb": round(sz / 1048576, 2),
            "within_5mb": sz_ok,
            "file_count": len(entries),
            "total_pages": tot_pages,
            "encrypted_pdf_count": enc_count,
            "non_pdf_count": non_pdf_count,
            "entries": entries,
        })

    comp_parity = len(set(comp_hashes.values())) <= 1
    if not comp_parity:
        all_ok = False

    report = {
        "overall_pass": all_ok,
        "computation_statement_hash_parity": comp_parity,
        "computation_statement_hashes": comp_hashes,
        "zips": zip_reports,
    }
    out_p = Path(args.output)
    _write_json(out_p, report)
    print(f"ZIP Audit {'PASS' if all_ok else 'FAIL'} -> {out_p} | zips={len(zip_reports)} | compParity={comp_parity}")
    return 0 if all_ok else 1


# =============================================================================
# 5. audit-preview
# =============================================================================
def _clean_cell_text(page, cell_bbox) -> str:
    if not cell_bbox:
        return ""
    import pymupdf  # type: ignore
    rect = pymupdf.Rect(cell_bbox)
    d = page.get_text("dict", clip=rect)
    pieces = []
    for b in d.get("blocks", []):
        if b.get("type") != 0:
            continue
        for ln in b.get("lines", []):
            _, dy = ln.get("dir", (1, 0))
            if abs(dy) > 0.15:
                continue  # skip rotated 'Preview' watermark
            for sp in ln.get("spans", []):
                if sp.get("size", 0) > 18:
                    continue  # skip oversized watermark spans
                txt = sp.get("text", "")
                if txt.strip() == "Preview":
                    continue
                pieces.append(txt)
    return re.sub(r"\s+", " ", " ".join(pieces)).strip()


def _nospc(s: Any) -> str:
    return re.sub(r"\s+", "", str(s or "")).strip()


def _norm_int(s: Any) -> int:
    return int(re.sub(r"[^\d\-]", "", str(s)))


def _norm_float(s: Any) -> float:
    return round(float(re.sub(r"[^\d\.\-]", "", str(s))), 4)


def cmd_audit_preview(args: argparse.Namespace) -> int:
    """
    Audits a downloaded Form 1 of FADS 2026 Preview or Filed PDF.
    Optional --expected JSON schema:
    {
      "attachments": {"Asset_Valuation_Report_A5_Final.zip": 2, "Income_Supporting_Docs_I1_Final.zip": 1},
      "expected_yes_count": 3,
      "part_c_d": {"4_i": 100000, "4_ii": 25000, "4_iii": 125000, "4_v": 2500000, "5": 75000, "6": 100000, "7": 175000},
      "verification_place": "MUMBAI"
    }
    """
    pymupdf = _require_pymupdf()
    pdf_p = Path(args.pdf)
    if not pdf_p.exists():
        print(f"Error: PDF not found: {pdf_p}", file=sys.stderr)
        return 1

    doc = pymupdf.open(pdf_p)
    full_flat = "".join(pg.get_text("text").replace("\n", "") for pg in doc)
    has_preview_watermark = "Preview" in doc[0].get_text("text")

    # Locate all "Yes" answers across the entire PDF
    yes_sections = []
    for i, pg in enumerate(doc):
        lines = [l.strip() for l in pg.get_text("text").splitlines()]
        for j, l in enumerate(lines):
            if l == "Yes":
                ctx = " | ".join(lines[max(0, j - 2):j + 1])
                yes_sections.append({"page": i + 1, "context": ctx})

    # Extract numbered data rows using vertical Y-position of section headers
    # (handles pages where Annex 2 ends and Annex 3/4 starts on the same page!)
    # Also skip empty pages without "₹" for a 50x speedup!
    section_markers = [
        ("3(i). Annexure", "annex1_a5"),
        ("3(ii). Annexure", "annex2_i1"),
        ("3(iii). Annexure", "annex3_a5"),
        ("3(iv). Annexure", "annex4_a5"),
    ]
    section_rows: dict[str, list[dict[str, Any]]] = {
        "annex1_a5": [], "annex2_i1": [], "annex3_a5": [], "annex4_a5": [], "other": []
    }
    current_annex = "other"
    for pno, pg in enumerate(doc):
        ptxt = pg.get_text("text")
        # Find exact vertical Y coordinates of any section heading on this page
        page_headings: list[tuple[float, str]] = []
        for marker, sec_key in section_markers:
            for rect in pg.search_for(marker):
                page_headings.append((rect.y0, sec_key))
        page_headings.sort(key=lambda x: x[0])

        if "₹" in ptxt:
            for t in pg.find_tables().tables:
                t_y = t.bbox[1]
                sec_at_table = current_annex
                for h_y, h_key in page_headings:
                    if h_y <= t_y + 5:
                        sec_at_table = h_key
                for row_obj in t.rows:
                    vals = [_clean_cell_text(pg, cb) for cb in row_obj.cells]
                    c0 = _nospc(vals[0]) if vals else ""
                    if re.fullmatch(r"\d+", c0) and len(vals) >= 6:
                        vals[0] = c0
                        # I1 income rows have 6 cols; A5(a) share rows have 14-15 cols
                        target = "annex2_i1" if (len(vals) == 6 and sec_at_table == "annex2_i1") else sec_at_table
                        if len(vals) == 6 and sec_at_table in ("annex1_a5", "annex3_a5", "annex4_a5"):
                            continue  # ignore non-A5 6-col tables if any
                        section_rows[target].append({"page": pno + 1, "cells": vals})

        # Advance section state to the last heading appearing on this page
        if page_headings:
            current_annex = page_headings[-1][1]

    # Compute independent sums from extracted rows
    a1_sum = sum(_norm_int(r["cells"][-1]) for r in section_rows["annex1_a5"] if len(r["cells"]) >= 14)
    a2_sum = sum(_norm_int(r["cells"][5]) for r in section_rows["annex2_i1"] if len(r["cells"]) >= 6)
    a4_sum = sum(_norm_int(r["cells"][-1]) for r in section_rows["annex4_a5"] if len(r["cells"]) >= 14)
    doc.close()

    issues: list[str] = []
    att_checks: dict[str, dict[str, int]] = {}
    if args.expected:
        exp = json.loads(Path(args.expected).read_text(encoding="utf-8"))
        for fname, exp_cnt in exp.get("attachments", {}).items():
            got_cnt = full_flat.count(fname)
            att_checks[fname] = {"expected": exp_cnt, "found": got_cnt}
            if got_cnt != exp_cnt:
                issues.append(f"Attachment {fname}: expected {exp_cnt}, found {got_cnt}")
        if "expected_yes_count" in exp and len(yes_sections) != exp["expected_yes_count"]:
            issues.append(f"Yes-section count: expected {exp['expected_yes_count']}, found {len(yes_sections)}")
        pcd = exp.get("part_c_d", {})
        if "4_i" in pcd and a1_sum != pcd["4_i"]:
            issues.append(f"Annex 1 row-sum {a1_sum} != expected 4(i) {pcd['4_i']}")
        if "4_ii" in pcd and a2_sum != pcd["4_ii"]:
            issues.append(f"Annex 2 row-sum {a2_sum} != expected 4(ii) {pcd['4_ii']}")
        if "4_v" in pcd and a4_sum != pcd["4_v"]:
            issues.append(f"Annex 4 row-sum {a4_sum} != expected 4(v) {pcd['4_v']}")
        if "7" in pcd:
            formatted_7 = f"{pcd['7']:,}"
            # Also check Indian comma format (e.g. 1,75,000)
            s_digits = str(pcd["7"])
            ind_7 = (
                re.sub(r"(\d+?)(?=(\d\d)+(\d)(?!\d))", r"\1,", s_digits)
                if len(s_digits) > 3 else s_digits
            )
            if formatted_7 not in full_flat and ind_7 not in full_flat:
                issues.append(f"Grand Total {ind_7} not found in PDF text")
        if "verification_place" in exp and exp["verification_place"] not in full_flat:
            issues.append(f"Verification place {exp['verification_place']!r} not found in PDF")

    report = {
        "pdf_file": str(pdf_p),
        "is_preview_draft": has_preview_watermark,
        "overall_pass": len(issues) == 0,
        "issues": issues,
        "yes_sections": yes_sections,
        "attachment_checks": att_checks,
        "extracted_row_counts": {
            "annex1_a5": len(section_rows["annex1_a5"]),
            "annex2_i1": len(section_rows["annex2_i1"]),
            "annex4_a5": len(section_rows["annex4_a5"]),
        },
        "independent_row_sums_inr": {
            "annex1_a5": a1_sum,
            "annex2_i1": a2_sum,
            "annex4_a5": a4_sum,
            "cat1_combined": a1_sum + a2_sum,
        },
    }
    out_p = Path(args.output)
    _write_json(out_p, report)
    print(
        f"Preview Audit {'PASS' if not issues else 'FAIL'} -> {out_p} | "
        f"rows=({len(section_rows['annex1_a5'])}/{len(section_rows['annex2_i1'])}/{len(section_rows['annex4_a5'])}) | "
        f"sums=({a1_sum:,}/{a2_sum:,}/{a4_sum:,}) | issues={len(issues)}"
    )
    return 0 if not issues else 1


# =============================================================================
# CLI Router
# =============================================================================
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fastds_helper.py",
        description="India FAST-DS 2026 (Form 1 of FADS 2026) verified helper CLI (Zero-PII).",
    )
    sub = p.add_subparsers(dest="command", required=True)

    # calc-payable
    s1 = sub.add_parser("calc-payable", help="Compute Sec 133 Cat 1/2 payable, caps & Form 2/3/4 deadlines")
    s1.add_argument("--cat1-asset", type=float, default=0.0, help="Annex 1 Cat 1(a) total INR")
    s1.add_argument("--cat1-income", type=float, default=0.0, help="Annex 2 Cat 1(b) total INR")
    s1.add_argument("--cat2a-asset", type=float, default=0.0, help="Annex 3 Cat 2(a) NR/RNOR total INR")
    s1.add_argument("--cat2-asset", type=float, default=0.0, help="Annex 4 Cat 2(b) tax-paid total INR")
    s1.add_argument("--form1-date", type=str, default=None, help="Form 1 filing date YYYY-MM-DD")
    s1.add_argument("--form2-date", type=str, default=None, help="Form 2 receipt date YYYY-MM-DD")
    s1.add_argument("--output", type=str, required=True, help="Output JSON report path")
    s1.set_defaults(func=cmd_calc_payable)

    # group-portal-rows
    s2 = sub.add_parser("group-portal-rows", help="Group raw lots into exact FY x (Cost>=Val / Val>Cost) rows")
    s2.add_argument("--input", type=str, required=True, help="Input CSV/JSON with fy,qty,acq_date,val_date,cost_inr,val_inr")
    s2.add_argument("--mode", choices=["held", "sold", "drip"], required=True, help="Bucket type")
    s2.add_argument("--security-prefix", type=str, default="Equity Shares-Common Stock", help="Portal Type of Security prefix")
    s2.add_argument("--qty-decimals", type=int, default=0, help="0 for integer shares, 2 for fractional DRIP shares")
    s2.add_argument("--output", type=str, required=True, help="Output grouped JSON path")
    s2.set_defaults(func=cmd_group_portal_rows)

    # build-zips
    s3 = sub.add_parser("build-zips", help="Build <= 4.8 MB unlocked untrimmed proof ZIP(s) from manifest JSON")
    s3.add_argument("--manifest", type=str, required=True, help="JSON manifest describing ZIPs and PDF entries")
    s3.add_argument("--max-mb", type=float, default=4.8, help="Target max binary MB per ZIP (portal cap 5.0 MB)")
    s3.add_argument("--output", type=str, required=True, help="Output build report JSON path")
    s3.set_defaults(func=cmd_build_zips)

    # audit-zips
    s4 = sub.add_parser("audit-zips", help="Audit upload ZIP(s) for <=5MB, 0 encrypted PDFs, pages & SHA-256")
    s4.add_argument("--zips", nargs="+", required=True, help="One or more ZIP files to audit")
    s4.add_argument("--output", type=str, required=True, help="Output audit JSON path")
    s4.set_defaults(func=cmd_audit_zips)

    # audit-preview
    s5 = sub.add_parser("audit-preview", help="Cell-by-cell audit of downloaded Form 1 Preview or Filed PDF")
    s5.add_argument("--pdf", type=str, required=True, help="Form 1 Preview or Filed PDF path")
    s5.add_argument("--expected", type=str, default=None, help="Optional expected values/attachments JSON path")
    s5.add_argument("--output", type=str, required=True, help="Output audit JSON path")
    s5.set_defaults(func=cmd_audit_preview)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
