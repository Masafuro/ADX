#!/usr/bin/env python3
"""
JLCPCB Parts No. to Data (Milestone 1-2)

Given one or more JLCPCB/LCSC part numbers (e.g. C89347, C507118), fetches:
  - JLCPCB PCBA (SMT) real-time stock, Basic/Preferred/Extended class, and tiered USD prices
  - Structured electrical/mechanical attributes and parsed operating temperature range
  - Original datasheet PDF URL (canonical + official) and optional verified local PDF cache
  - Explicit missing/unavailable flags whenever any item or the part itself does not exist

Standard-library only (Python 3.10+). Designed both as a standalone CLI and as a library module
for Our Basic Parts DB (Stage 2).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

JLCPCB_API_URL = (
    "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/"
    "smtGood/selectSmtComponentList/v2"
)
LCSC_DETAIL_URL = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={cid}"

USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) ADX-PartsTool/1.0"
CID_RE = re.compile(r"^C[0-9]+$")
TEMP_RANGE_RE = re.compile(
    r"([+-]?\d+(?:\.\d+)?)\s*(?:℃|°C|C)\s*(?:~|-|to)\s*([+-]?\d+(?:\.\d+)?)\s*(?:℃|°C|C)",
    re.IGNORECASE,
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_cid(raw: str) -> str:
    return raw.strip().upper()


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip())
    return cleaned.strip("._") or "part"


def parse_temp_range(raw: str | None) -> tuple[float | None, float | None]:
    if not raw:
        return None, None
    m = TEMP_RANGE_RE.search(raw)
    if not m:
        return None, None
    try:
        t_min = float(m.group(1))
        t_max = float(m.group(2))
        if t_min > t_max:
            t_min, t_max = t_max, t_min
        return t_min, t_max
    except ValueError:
        return None, None


def compute_unit_price(prices: list[dict[str, Any]], qty: int) -> float | None:
    if not prices:
        return None
    ordered = sorted(prices, key=lambda p: p.get("min_qty") or 0)
    matched: float | None = None
    for tier in ordered:
        lo = tier.get("min_qty") or 0
        hi = tier.get("max_qty")
        price = tier.get("unit_price")
        if price is None:
            continue
        if qty >= lo and (hi is None or hi < 0 or qty <= hi):
            return float(price)
        if qty >= lo:
            matched = float(price)
    if matched is not None:
        return matched
    first = ordered[0].get("unit_price")
    return float(first) if first is not None else None


def _http_json(
    url: str,
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 15.0,
) -> tuple[dict[str, Any] | None, str | None]:
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    data = None
    method = "GET"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
        method = "POST"

    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None, f"HTTP {resp.status}"
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}: {e.reason}"
    except Exception as e:
        return None, str(e)


def query_jlcpcb(cid: str, timeout: float = 15.0) -> tuple[dict[str, Any] | None, str | None]:
    payload = {
        "currentPage": 1,
        "pageSize": 5,
        "keyword": cid,
        "searchType": 2,
    }
    headers = {
        "Origin": "https://jlcpcb.com",
        "Referer": "https://jlcpcb.com/parts",
    }
    body, err = _http_json(JLCPCB_API_URL, payload=payload, headers=headers, timeout=timeout)
    if err:
        return None, err
    if not isinstance(body, dict) or body.get("code") != 200:
        return None, f"JLCPCB API returned code={body.get('code') if isinstance(body, dict) else 'invalid'}"
    data = body.get("data") or {}
    cpi = data.get("componentPageInfo") or {}
    items = cpi.get("list") or data.get("list") or []
    for item in items:
        if str(item.get("componentCode") or "").upper() == cid:
            return item, None
    return None, None


def query_lcsc(cid: str, timeout: float = 15.0) -> tuple[dict[str, Any] | None, str | None]:
    body, err = _http_json(LCSC_DETAIL_URL.format(cid=cid), timeout=timeout)
    if err:
        return None, err
    if not isinstance(body, dict) or body.get("code") != 200:
        return None, f"LCSC API returned code={body.get('code') if isinstance(body, dict) else 'invalid'}"
    res = body.get("result")
    if isinstance(res, dict) and str(res.get("productCode") or "").upper() == cid:
        return res, None
    return None, None


def _download_pdf_verified(url: str, dest: Path, timeout: float = 25.0) -> tuple[bool, int | None, str | None, str | None]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False, None, None, f"HTTP {resp.status}"
            data = resp.read()
    except Exception as e:
        return False, None, None, str(e)

    if len(data) < 8 or not data.startswith(b"%PDF-"):
        magic = repr(data[:16])
        return False, None, None, f"Response is not a PDF (magic={magic})"

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(dest)
    sha256 = hashlib.sha256(data).hexdigest()
    return True, len(data), sha256, None


def _check_cached_pdf(dest: Path) -> tuple[bool, int | None, str | None]:
    if not dest.is_file():
        return False, None, None
    try:
        data = dest.read_bytes()
    except OSError:
        return False, None, None
    if len(data) < 8 or not data.startswith(b"%PDF-"):
        return False, None, None
    return True, len(data), hashlib.sha256(data).hexdigest()


def fetch_part(
    raw_cid: str,
    *,
    download_pdf: bool = False,
    pdf_dir: Path | None = None,
    with_lcsc: bool = False,
    timeout: float = 15.0,
) -> dict[str, Any]:
    fetched_at = utc_now_iso()
    cid = normalize_cid(raw_cid)

    if not CID_RE.match(cid):
        return {
            "lcsc_id": cid,
            "status": "error",
            "fetched_at": fetched_at,
            "missing_fields": ["valid_part_number"],
            "errors": [f"Invalid JLCPCB/LCSC part number format: {raw_cid!r} (expected e.g. C89347)"],
            "source": {"jlcpcb_found": False, "lcsc_found": False},
            "basic_info": None,
            "supply": None,
            "specs": None,
            "datasheet": None,
        }

    errors: list[str] = []
    jlc, jlc_err = query_jlcpcb(cid, timeout=timeout)
    if jlc_err:
        errors.append(f"jlcpcb: {jlc_err}")

    # Query LCSC if explicitly requested, if JLCPCB didn't find the part, or if JLCPCB lacks a direct PDF URL
    need_lcsc = (
        with_lcsc
        or jlc is None
        or (not jlc.get("dataManualFileAccessIdUrl"))
    )
    lcsc: dict[str, Any] | None = None
    if need_lcsc:
        lcsc, lcsc_err = query_lcsc(cid, timeout=timeout)
        if lcsc_err:
            errors.append(f"lcsc: {lcsc_err}")

    if jlc is None and lcsc is None:
        return {
            "lcsc_id": cid,
            "status": "error" if errors else "not_found",
            "fetched_at": fetched_at,
            "missing_fields": ["part_record"],
            "errors": errors,
            "source": {"jlcpcb_found": False, "lcsc_found": False},
            "basic_info": None,
            "supply": None,
            "specs": None,
            "datasheet": None,
        }

    # --- Basic Info ---
    mpn = (jlc or {}).get("componentModelEn") or (lcsc or {}).get("productModel")
    manufacturer = (jlc or {}).get("componentBrandEn") or (lcsc or {}).get("brandNameEn")
    package = (jlc or {}).get("componentSpecificationEn") or (lcsc or {}).get("encapStandard")
    cat_major = (jlc or {}).get("secondSortName")
    cat_minor = (jlc or {}).get("firstSortName")
    if not cat_major and lcsc:
        parents = lcsc.get("parentCatalogList") or []
        if len(parents) >= 1:
            cat_major = parents[0].get("catalogNameEn")
        if len(parents) >= 2:
            cat_minor = parents[1].get("catalogNameEn")
    description = (jlc or {}).get("describe") or (lcsc or {}).get("productIntroEn") or (lcsc or {}).get("productNameEn")
    rohs_val = (jlc or {}).get("rohsFlag")
    rohs = bool(rohs_val) if rohs_val is not None else None
    lcsc_url = (jlc or {}).get("lcscGoodsUrl") or (f"https://www.lcsc.com/product-detail/{cid}.html" if lcsc else None)

    basic_info = {
        "mpn": mpn,
        "manufacturer": manufacturer,
        "package": package,
        "category_major": cat_major,
        "category_minor": cat_minor,
        "description": description,
        "rohs": rohs,
        "lcsc_product_url": lcsc_url,
    }

    # --- Supply (JLCPCB PCBA vs LCSC retail strictly separated) ---
    jlc_stock = (jlc or {}).get("stockCount")
    lcsc_stock = (lcsc or {}).get("stockNumber")
    lib_raw = (jlc or {}).get("componentLibraryType")
    is_basic = (lib_raw == "base") if lib_raw is not None else None
    is_preferred = bool(jlc.get("preferredComponentFlag")) if jlc is not None else None
    if is_basic is True:
        part_class = "Basic"
    elif is_preferred is True:
        part_class = "Preferred"
    elif lib_raw == "expand":
        part_class = "Extended"
    else:
        part_class = None

    raw_prices = (jlc or {}).get("componentPrices") or []
    prices_usd = []
    for p in raw_prices:
        if p.get("productPrice") is None:
            continue
        prices_usd.append(
            {
                "min_qty": p.get("startNumber"),
                "max_qty": p.get("endNumber"),
                "unit_price": float(p["productPrice"]),
            }
        )
    prices_usd.sort(key=lambda t: t["min_qty"] or 0)

    is_buy_raw = (jlc or {}).get("isBuyComponent")
    is_buyable = (str(is_buy_raw) == "1") if is_buy_raw is not None else None

    supply = {
        "jlcpcb_stock": int(jlc_stock) if jlc_stock is not None else None,
        "lcsc_stock": int(lcsc_stock) if lcsc_stock is not None else None,
        "part_class": part_class,
        "library_type_raw": lib_raw,
        "is_basic": is_basic,
        "is_preferred": is_preferred,
        "is_buyable": is_buyable,
        "no_buy_reason": (jlc or {}).get("noBuyReason"),
        "least_patch_number": (jlc or {}).get("leastPatchNumber"),
        "loss_number": (jlc or {}).get("lossNumber"),
        "min_purchase_num": (jlc or {}).get("minPurchaseNum"),
        "prices_usd": prices_usd,
        "unit_price_1pc": compute_unit_price(prices_usd, 1),
        "unit_price_100pc": compute_unit_price(prices_usd, 100),
    }

    # --- Specs & Operating Temperature ---
    attrs: dict[str, str] = {}
    if jlc:
        for a in jlc.get("attributes") or []:
            k = a.get("attribute_name_en")
            v = a.get("attribute_value_name")
            if k and v is not None and str(v).strip() not in ("", "-"):
                attrs[str(k)] = str(v)
    if lcsc:
        for a in lcsc.get("paramVOList") or []:
            k = a.get("paramNameEn")
            v = a.get("paramValueEn")
            if k and v is not None and str(v).strip() not in ("", "-") and str(k) not in attrs:
                attrs[str(k)] = str(v)

    temp_raw = None
    for tk in ("Operating Temperature", "Working Temperature", "working temperature", "Temperature"):
        if tk in attrs:
            temp_raw = attrs[tk]
            break
    if not temp_raw and description:
        m = TEMP_RANGE_RE.search(description)
        if m:
            temp_raw = m.group(0)
    temp_min_c, temp_max_c = parse_temp_range(temp_raw)

    specs = {
        "operating_temp_raw": temp_raw,
        "temp_min_c": temp_min_c,
        "temp_max_c": temp_max_c,
        "attributes": attrs,
    }

    # --- Datasheet PDF ---
    canonical_url = (jlc or {}).get("dataManualUrl") or None
    if canonical_url == "":
        canonical_url = None
    official_url = (jlc or {}).get("dataManualOfficialLink") or None
    if official_url == "":
        official_url = None
    jlc_oss_pdf = (jlc or {}).get("dataManualFileAccessIdUrl") or None
    lcsc_pdf = (lcsc or {}).get("pdfUrl") or None

    pdf_candidates: list[tuple[str, str]] = []
    if jlc_oss_pdf:
        pdf_candidates.append(("jlcpcb_oss", jlc_oss_pdf))
    if lcsc_pdf:
        pdf_candidates.append(("lcsc_pdf", lcsc_pdf))

    # Note: canonical_url may be null even when JLCPCB OSS or LCSC has a PDF (e.g. C2902350).
    # Prefer a stable reference URL for DB storage.
    ref_pdf_url = canonical_url or lcsc_pdf or official_url

    ds_available = bool(pdf_candidates or canonical_url or official_url)
    download_source = pdf_candidates[0][0] if pdf_candidates else None
    download_status = "unavailable" if not ds_available else "skipped"
    local_path: str | None = None
    file_size_bytes: int | None = None
    sha256: str | None = None
    dl_errors: list[str] = []

    if download_pdf and pdf_dir is not None:
        safe_mpn = sanitize_filename(mpn or "unknown")
        dest = pdf_dir / f"{cid}_{safe_mpn}.pdf"
        cached_ok, c_size, c_sha = _check_cached_pdf(dest)
        if cached_ok:
            download_status = "cached"
            local_path = str(dest)
            file_size_bytes = c_size
            sha256 = c_sha
            ds_available = True
        elif pdf_candidates:
            ok = False
            for src_name, purl in pdf_candidates:
                ok, fsize, fsha, perr = _download_pdf_verified(purl, dest, timeout=25.0)
                if ok:
                    download_source = src_name
                    download_status = "downloaded"
                    local_path = str(dest)
                    file_size_bytes = fsize
                    sha256 = fsha
                    break
                dl_errors.append(f"{src_name}: {perr}")
            if not ok:
                download_status = "failed"
                errors.extend([f"pdf_download({e})" for e in dl_errors])
        else:
            download_status = "unavailable"

    datasheet = {
        "available": ds_available,
        "canonical_url": ref_pdf_url,
        "official_url": official_url,
        "download_source": download_source,
        "download_status": download_status,
        "local_path": local_path,
        "file_size_bytes": file_size_bytes,
        "sha256": sha256,
    }

    # --- Explicit Missing Fields Assessment ---
    missing_fields: list[str] = []
    if jlc is None:
        missing_fields.append("jlcpcb_catalog_entry")
    if supply["jlcpcb_stock"] is None:
        missing_fields.append("jlcpcb_stock")
    if not supply["prices_usd"]:
        missing_fields.append("jlcpcb_prices")
    if not basic_info["mpn"]:
        missing_fields.append("mpn")
    if not basic_info["package"]:
        missing_fields.append("package")
    if not specs["attributes"]:
        missing_fields.append("attributes")
    if specs["temp_min_c"] is None or specs["temp_max_c"] is None:
        missing_fields.append("operating_temp_range")
    if not datasheet["available"] or datasheet["download_status"] == "failed":
        missing_fields.append("datasheet_pdf")

    core_missing = {
        "jlcpcb_catalog_entry",
        "jlcpcb_stock",
        "jlcpcb_prices",
        "attributes",
        "datasheet_pdf",
    }
    has_core_missing = any(f in core_missing for f in missing_fields)
    status = "partial" if (has_core_missing or errors) else "ok"

    return {
        "lcsc_id": cid,
        "status": status,
        "fetched_at": fetched_at,
        "missing_fields": missing_fields,
        "errors": errors,
        "source": {
            "jlcpcb_found": jlc is not None,
            "lcsc_found": lcsc is not None,
        },
        "basic_info": basic_info,
        "supply": supply,
        "specs": specs,
        "datasheet": datasheet,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch JLCPCB PCBA stock, specs, pricing, and datasheet PDF by JLCPCB/LCSC Part No."
    )
    parser.add_argument("parts", nargs="+", help="One or more JLCPCB/LCSC part numbers (e.g. C89347 C507118)")
    parser.add_argument("--download-pdf", action="store_true", help="Download and verify original datasheet PDF")
    parser.add_argument(
        "--pdf-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "parts_db" / "datasheets",
        help="Directory to cache downloaded PDFs",
    )
    parser.add_argument("--with-lcsc", action="store_true", help="Always query LCSC detail API too (for LCSC stock)")
    parser.add_argument("--delay", type=float, default=0.35, help="Polite delay between requests in seconds")
    parser.add_argument("--json-out", type=Path, help="Optional file path to write JSON output")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args(argv)

    results = []
    for idx, cid in enumerate(args.parts):
        if idx > 0 and args.delay > 0:
            time.sleep(args.delay)
        res = fetch_part(
            cid,
            download_pdf=args.download_pdf,
            pdf_dir=args.pdf_dir,
            with_lcsc=args.with_lcsc,
        )
        results.append(res)

    output: Any = results[0] if len(results) == 1 else {"fetched_at": utc_now_iso(), "count": len(results), "results": results}
    text = json.dumps(output, ensure_ascii=False, indent=2 if args.pretty else None)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text + "\n", encoding="utf-8")
    print(text)

    if any(r["status"] == "error" for r in results):
        return 2
    if all(r["status"] == "not_found" for r in results):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
