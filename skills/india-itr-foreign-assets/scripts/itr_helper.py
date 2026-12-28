#!/usr/bin/env python3
"""
Reusable CLI helper for Indian ITR (ITR-2 / ITR-3) + Schedule FA workflows.

Run via `uv run`:
  uv run --with openpyxl --with pypdf python scripts/itr_helper.py <subcommand> [args]

Design rules:
  - Zero hardcoded personal data (100% generic).
  - Enforces live portal template verification before generating any Schedule FA CSV.
  - Writes detailed outputs to `--output` files; keeps stdout short and scannable.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


def _write_json(path: str, payload: dict) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Subcommand 1: check-template (Mandatory Gate 0 check on fresh ITD template)
# ---------------------------------------------------------------------------
def cmd_check_template(args: argparse.Namespace) -> int:
    tpl_path = Path(args.template)
    if not tpl_path.is_file():
        print(f"ERROR: Template file not found: {tpl_path}", file=sys.stderr)
        return 1

    raw_bytes = tpl_path.read_bytes()
    raw_text = raw_bytes.decode("utf-8-sig", errors="replace").splitlines()
    if not raw_text:
        print("ERROR: Template file is empty.", file=sys.stderr)
        return 1

    header_line = raw_text[0].strip()
    has_trailing_comma = header_line.endswith(",")
    parsed_cols = next(csv.reader([header_line]))
    non_empty_cols = [c for c in parsed_cols if c != ""]

    expected_min_cols = 12
    warnings = []
    if len(non_empty_cols) != expected_min_cols:
        warnings.append(
            f"PORTAL FORMAT CHANGE DETECTED: Expected {expected_min_cols} columns, "
            f"found {len(non_empty_cols)}. Inspect live portal schema before uploading!"
        )
    if has_trailing_comma:
        warnings.append(
            "Template header has trailing comma (known ITD quirk: keep header verbatim "
            "on Line 1, but write data rows with EXACTLY 12 unquoted fields and NO trailing comma)."
        )

    report = {
        "template_file": str(tpl_path.resolve()),
        "size_bytes": len(raw_bytes),
        "line_count": len(raw_text),
        "header_verbatim": header_line,
        "has_trailing_comma": has_trailing_comma,
        "column_count_non_empty": len(non_empty_cols),
        "columns": non_empty_cols,
        "compatible_with_12col_unquoted_builder": (len(non_empty_cols) == expected_min_cols),
        "warnings": warnings,
    }
    _write_json(args.output, report)

    status = "COMPATIBLE (12 cols)" if report["compatible_with_12col_unquoted_builder"] else "FORMAT CHANGED - REVIEW REQUIRED"
    print(f"Template check [{status}] -> {args.output}")
    if not report["compatible_with_12col_unquoted_builder"]:
        print("ERROR: Portal template column count changed! Adapt script before building CSV.", file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------------------
# Subcommand 2: build-fa-csv (Requires freshly downloaded --template!)
# ---------------------------------------------------------------------------
def cmd_build_fa_csv(args: argparse.Namespace) -> int:
    tpl_path = Path(args.template)
    src_path = Path(args.input)
    if not tpl_path.is_file():
        print(f"ERROR: Fresh portal --template file required and not found: {tpl_path}", file=sys.stderr)
        return 1
    if not src_path.is_file():
        print(f"ERROR: Source --input CSV not found: {src_path}", file=sys.stderr)
        return 1

    header_line = tpl_path.read_text(encoding="utf-8-sig").splitlines()[0].strip()
    parsed_hdr = [c for c in next(csv.reader([header_line])) if c != ""]
    if len(parsed_hdr) != 12:
        print(
            f"ERROR: Portal template has {len(parsed_hdr)} columns (expected 12). "
            "ITD portal format changed — update build-fa-csv before proceeding!",
            file=sys.stderr,
        )
        return 1

    cy_cutoff = f"{args.cy_year:04d}-12-31"
    with src_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = list(csv.reader(f))
    if len(reader) < 2:
        print("ERROR: Source CSV has no data rows.", file=sys.stderr)
        return 1

    clean_rows = []
    errors = []
    sums = {"initial": 0, "peak": 0, "closing": 0, "gross_paid": 0, "proceeds": 0}

    for idx, row in enumerate(reader[1:], start=1):
        # Trim trailing empty cell if source had trailing comma
        if len(row) == 13 and row[12] == "":
            row = row[:12]
        if len(row) != 12:
            errors.append(f"Row {idx}: expected 12 columns, got {len(row)}")
            continue

        country_name = row[0].strip().upper().replace(",", " ").replace('"', "")
        country_code = row[1].strip().lstrip("0") or "0"
        entity = re.sub(r"\s+", " ", row[2].strip().replace(",", " ").replace('"', ""))
        address = re.sub(r"\s+", " ", row[3].strip().replace(",", " ").replace('"', ""))
        zipcode = row[4].strip().replace(",", "").replace('"', "")
        nature = row[5].strip().upper().replace(",", " ").replace('"', "")
        acq_date = row[6].strip().replace('"', "")

        if not re.match(r"^\d{4}-\d{2}-\d{2}$", acq_date):
            errors.append(f"Row {idx}: invalid ISO date '{acq_date}' (expected YYYY-MM-DD)")
            continue
        if acq_date > cy_cutoff:
            errors.append(f"Row {idx}: acquisition date '{acq_date}' is AFTER CY cutoff '{cy_cutoff}'!")
            continue

        try:
            nums = [int(round(float(row[c].strip().replace(",", "").replace('"', "")))) for c in range(7, 12)]
        except ValueError as e:
            errors.append(f"Row {idx}: non-numeric amount ({e})")
            continue

        init_v, peak_v, close_v, paid_v, proc_v = nums
        if any(v < 0 for v in nums):
            errors.append(f"Row {idx}: negative rupee amount {nums}")
            continue
        if peak_v < close_v:
            errors.append(f"Row {idx}: Peak ({peak_v}) < Closing ({close_v})")
            continue

        out_row = [
            country_name, country_code, entity, address, zipcode, nature, acq_date,
            str(init_v), str(peak_v), str(close_v), str(paid_v), str(proc_v),
        ]
        if any("," in field or '"' in field for field in out_row):
            errors.append(f"Row {idx}: forbidden comma or quote remained after sanitization")
            continue

        clean_rows.append(out_row)
        sums["initial"] += init_v
        sums["peak"] += peak_v
        sums["closing"] += close_v
        sums["gross_paid"] += paid_v
        sums["proceeds"] += proc_v

    if errors:
        print(f"ERROR: Validation failed with {len(errors)} error(s):", file=sys.stderr)
        for e in errors[:20]:
            print(f"  - {e}", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(header_line + "\n")
        for r in clean_rows:
            if args.quoted:
                f.write(",".join(f'"{v}"' for v in r) + "\n")
            else:
                f.write(",".join(r) + "\n")

    print(
        f"Success! Wrote {len(clean_rows)} validated rows to: {out_path} | "
        f"Init={sums['initial']:,} Peak={sums['peak']:,} Close={sums['closing']:,} "
        f"Paid={sums['gross_paid']:,} Proceeds={sums['proceeds']:,}"
    )
    return 0


# ---------------------------------------------------------------------------
# Subcommand 3: diff-itr-json (Recursive key-by-key diff for ITR-2 / ITR-3)
# ---------------------------------------------------------------------------
def _extract_itr_root(obj: dict) -> tuple[str, dict]:
    itr = obj.get("ITR", obj)
    for form_key in ("ITR2", "ITR3", "ITR1", "ITR4"):
        if form_key in itr:
            return form_key, itr[form_key]
    return "ROOT", itr


def _recursive_diff(a, b, path: str = "") -> list[dict]:
    diffs = []
    if type(a) is not type(b):
        diffs.append({"path": path, "orig": a, "rev": b})
        return diffs
    if isinstance(a, dict):
        for k in sorted(set(a.keys()) | set(b.keys())):
            p = f"{path}.{k}" if path else k
            if k not in a:
                diffs.append({"path": p, "orig": "<MISSING>", "rev": b[k]})
            elif k not in b:
                diffs.append({"path": p, "orig": a[k], "rev": "<MISSING>"})
            else:
                diffs.extend(_recursive_diff(a[k], b[k], p))
    elif isinstance(a, list):
        if len(a) != len(b):
            diffs.append({"path": f"{path}[len]", "orig": len(a), "rev": len(b)})
        for i in range(min(len(a), len(b))):
            diffs.extend(_recursive_diff(a[i], b[i], f"{path}[{i}]"))
        for i in range(len(a), len(b)):
            diffs.append({"path": f"{path}[{i}]", "orig": "<MISSING>", "rev": b[i]})
        for i in range(len(b), len(a)):
            diffs.append({"path": f"{path}[{i}]", "orig": a[i], "rev": "<MISSING>"})
    else:
        if a != b:
            diffs.append({"path": path, "orig": a, "rev": b})
    return diffs


def cmd_diff_itr_json(args: argparse.Namespace) -> int:
    orig_raw = json.loads(Path(args.orig).read_text(encoding="utf-8"))
    rev_raw = json.loads(Path(args.rev).read_text(encoding="utf-8"))
    o_form, o_data = _extract_itr_root(orig_raw)
    r_form, r_data = _extract_itr_root(rev_raw)

    identical_sections = []
    section_diffs = {}
    for sec in sorted(set(o_data.keys()) | set(r_data.keys())):
        if o_data.get(sec) == r_data.get(sec):
            identical_sections.append(sec)
        elif sec == "ScheduleFA":
            section_diffs[sec] = {
                "note": "Audit ScheduleFA row-by-row using audit-fa-tieout",
                "orig_A2_count": len((o_data.get(sec) or {}).get("DtlsForeignCustodialAcc", [])),
                "rev_A2_count": len((r_data.get(sec) or {}).get("DtlsForeignCustodialAcc", [])),
                "orig_A3_count": len((o_data.get(sec) or {}).get("DtlsForeignEquityDebtInterest", [])),
                "rev_A3_count": len((r_data.get(sec) or {}).get("DtlsForeignEquityDebtInterest", [])),
            }
        else:
            section_diffs[sec] = _recursive_diff(o_data.get(sec), r_data.get(sec), sec)

    report = {
        "orig_file": str(Path(args.orig).resolve()),
        "rev_file": str(Path(args.rev).resolve()),
        "orig_form": o_form,
        "rev_form": r_form,
        "identical_sections": identical_sections,
        "differing_sections": sorted(section_diffs.keys()),
        "diffs": section_diffs,
    }
    _write_json(args.output, report)
    print(
        f"Success! Diff written to: {args.output} | Forms: {o_form}->{r_form} | "
        f"Identical sections: {len(identical_sections)} | Differing sections: {len(section_diffs)}"
    )
    return 0


# ---------------------------------------------------------------------------
# Subcommand 4: audit-fa-tieout (Filed JSON Schedule FA vs Uploaded CSV)
# ---------------------------------------------------------------------------
def cmd_audit_fa_tieout(args: argparse.Namespace) -> int:
    j_raw = json.loads(Path(args.json).read_text(encoding="utf-8"))
    form_name, j_data = _extract_itr_root(j_raw)
    fa = j_data.get("ScheduleFA") or {}
    a2 = fa.get("DtlsForeignCustodialAcc", [])
    a3 = fa.get("DtlsForeignEquityDebtInterest", [])

    with Path(args.csv).open("r", encoding="utf-8-sig", newline="") as f:
        csv_rows = list(csv.reader(f))[1:]

    mismatches = []
    for i in range(max(len(a3), len(csv_rows))):
        if i >= len(a3) or i >= len(csv_rows):
            mismatches.append({"row": i + 1, "error": "row_count_mismatch"})
            continue
        jr = a3[i]
        cr = csv_rows[i][:12]
        j_tup = (
            str(jr.get("CountryCodeExcludingIndia", "")).lstrip("0"),
            str(jr.get("ZipCode", "")),
            str(jr.get("NatureOfEntity", "")).upper(),
            str(jr.get("InterestAcquiringDate", "")),
            int(jr.get("InitialValOfInvstmnt", 0)),
            int(jr.get("PeakBalanceDuringPeriod", 0)),
            int(jr.get("ClosingBalance", 0)),
            int(jr.get("TotGrossAmtPaidCredited", 0)),
            int(jr.get("TotGrossProceeds", 0)),
        )
        c_tup = (
            cr[1].strip().lstrip("0"),
            cr[4].strip(),
            cr[5].strip().upper(),
            cr[6].strip(),
            int(cr[7]),
            int(cr[8]),
            int(cr[9]),
            int(cr[10]),
            int(cr[11]),
        )
        if j_tup != c_tup:
            mismatches.append({"row": i + 1, "json": list(j_tup), "csv": list(c_tup)})

    sums = {
        "initial": sum(int(x.get("InitialValOfInvstmnt", 0)) for x in a3),
        "peak": sum(int(x.get("PeakBalanceDuringPeriod", 0)) for x in a3),
        "closing": sum(int(x.get("ClosingBalance", 0)) for x in a3),
        "gross_paid": sum(int(x.get("TotGrossAmtPaidCredited", 0)) for x in a3),
        "proceeds": sum(int(x.get("TotGrossProceeds", 0)) for x in a3),
    }

    report = {
        "form": form_name,
        "table_a2_count": len(a2),
        "table_a2_rows": a2,
        "json_a3_count": len(a3),
        "csv_a3_count": len(csv_rows),
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "json_a3_sums": sums,
    }
    _write_json(args.output, report)
    print(
        f"Tie-out complete ({form_name}) -> {args.output} | A2={len(a2)} | "
        f"A3={len(a3)}/{len(csv_rows)} | Mismatches={len(mismatches)} | "
        f"Close={sums['closing']:,} Proceeds={sums['proceeds']:,}"
    )
    return 1 if mismatches else 0


# ---------------------------------------------------------------------------
# Subcommand 5: check-pdf-safe (Detects encrypted / signed PDFs before reading)
# ---------------------------------------------------------------------------
def cmd_check_pdf_safe(args: argparse.Namespace) -> int:
    from pypdf import PdfReader

    target = Path(args.path)
    pdfs = [target] if target.is_file() else sorted(target.rglob("*.pdf"))
    results = []
    unsafe_count = 0

    for p in pdfs:
        raw = p.read_bytes()
        has_encrypt = b"/Encrypt" in raw
        has_sig = b"/Sig" in raw or b"/ByteRange" in raw
        eof_count = raw.count(b"%%EOF")
        pypdf_enc = None
        pages = None
        err = None
        try:
            r = PdfReader(str(p))
            pypdf_enc = bool(r.is_encrypted)
            pages = len(r.pages) if not pypdf_enc else None
        except Exception as e:
            err = str(e)

        use_pypdf_only = bool(has_encrypt or has_sig or pypdf_enc or err)
        if use_pypdf_only:
            unsafe_count += 1
        results.append({
            "file": str(p),
            "size_bytes": len(raw),
            "pypdf_encrypted": pypdf_enc,
            "has_encrypt_marker": has_encrypt,
            "has_digital_sig": has_sig,
            "eof_markers": eof_count,
            "pages": pages,
            "error": err,
            "safe_for_direct_media_read": not use_pypdf_only,
        })

    _write_json(args.output, {"checked": len(results), "pypdf_only_recommended": unsafe_count, "files": results})
    print(f"PDF safety check done -> {args.output} | Checked={len(results)} | Use-pypdf-only={unsafe_count}")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 6: clean-downloads (SHA-256 verified cleanup, dry-run by default!)
# ---------------------------------------------------------------------------
def cmd_clean_downloads(args: argparse.Namespace) -> int:
    dl = Path(args.downloads)
    arch = Path(args.archive)
    if not dl.is_dir() or not arch.is_dir():
        print("ERROR: Both --downloads and --archive must be existing directories.", file=sys.stderr)
        return 1

    since_dt = datetime.strptime(args.since, "%Y-%m-%d")

    arch_hashes: dict[str, str] = {}
    for p in arch.rglob("*"):
        if p.is_file():
            try:
                h = hashlib.sha256(p.read_bytes()).hexdigest()
                arch_hashes.setdefault(h, str(p.relative_to(arch)))
            except PermissionError:
                pass

    verified_dups = []
    unique_recent = []
    skipped_older = 0

    for p in sorted(dl.iterdir()):
        if not p.is_file():
            continue
        mt = datetime.fromtimestamp(p.stat().st_mtime)
        if mt < since_dt:
            skipped_older += 1
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h in arch_hashes:
            verified_dups.append({"file": p.name, "matched_archive": arch_hashes[h], "size_bytes": p.stat().st_size})
            if args.apply:
                p.unlink()
        else:
            unique_recent.append({"file": p.name, "modified": mt.strftime("%Y-%m-%d %H:%M"), "size_bytes": p.stat().st_size})

    report = {
        "mode": "APPLIED_DELETE" if args.apply else "DRY_RUN_ONLY",
        "since": args.since,
        "verified_duplicates_count": len(verified_dups),
        "unique_recent_files_untouched_count": len(unique_recent),
        "older_personal_files_untouched_count": skipped_older,
        "verified_duplicates": verified_dups,
        "unique_recent_files_untouched": unique_recent,
    }
    _write_json(args.output, report)
    print(
        f"Cleanup [{report['mode']}] -> {args.output} | Verified dups={len(verified_dups)} | "
        f"Unique recent untouched={len(unique_recent)} | Older personal untouched={skipped_older}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Indian ITR (ITR-2/ITR-3) + Schedule FA verified filing helper CLI"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("check-template", help="Inspect fresh IT Portal Table A3 CSV template (Gate 0)")
    p1.add_argument("--template", required=True, help="Freshly downloaded portal Table A3 CSV template")
    p1.add_argument("--output", required=True, help="Path for JSON check report")
    p1.set_defaults(func=cmd_check_template)

    p2 = sub.add_parser("build-fa-csv", help="Build validated portal-ready Table A3 CSV using fresh template")
    p2.add_argument("--input", required=True, help="12-column source Table A3 CSV")
    p2.add_argument("--template", required=True, help="Freshly downloaded portal template CSV (mandatory)")
    p2.add_argument("--cy-year", required=True, type=int, help="Calendar Year for Schedule FA (e.g. 2026)")
    p2.add_argument("--quoted", action="store_true", help="Quote data cells (default: unquoted for ITD naive split)")
    p2.add_argument("--output", required=True, help="Output portal-ready CSV path")
    p2.set_defaults(func=cmd_build_fa_csv)

    p3 = sub.add_parser("diff-itr-json", help="Deep recursive key-by-key diff between two ITR JSONs")
    p3.add_argument("--orig", required=True, help="Original or pre-filled ITR JSON")
    p3.add_argument("--rev", required=True, help="Revised or newly filed ITR JSON")
    p3.add_argument("--output", required=True, help="Output JSON diff report path")
    p3.set_defaults(func=cmd_diff_itr_json)

    p4 = sub.add_parser("audit-fa-tieout", help="Row-by-row tie-out of Filed JSON Schedule FA vs uploaded CSV")
    p4.add_argument("--json", required=True, help="Filed ITR JSON")
    p4.add_argument("--csv", required=True, help="Uploaded Table A3 CSV")
    p4.add_argument("--output", required=True, help="Output JSON tie-out report path")
    p4.set_defaults(func=cmd_audit_fa_tieout)

    p5 = sub.add_parser("check-pdf-safe", help="Detect encrypted/signed PDFs before reading")
    p5.add_argument("--path", required=True, help="PDF file or directory to scan")
    p5.add_argument("--output", required=True, help="Output JSON safety report path")
    p5.set_defaults(func=cmd_check_pdf_safe)

    p6 = sub.add_parser("clean-downloads", help="SHA-256 verified Downloads duplicate cleanup (dry-run default)")
    p6.add_argument("--downloads", required=True, help="Downloads directory")
    p6.add_argument("--archive", required=True, help="Organized tax archive directory")
    p6.add_argument("--since", required=True, help="Only consider Downloads files modified on/after YYYY-MM-DD")
    p6.add_argument("--apply", action="store_true", help="Actually delete SHA-256 verified duplicates (omit for dry-run)")
    p6.add_argument("--output", required=True, help="Output JSON cleanup report path")
    p6.set_defaults(func=cmd_clean_downloads)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
