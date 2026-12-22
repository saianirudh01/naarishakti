"""Validate the candidate medical source register without loading source content."""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


REGISTER_PATH = Path(__file__).with_name("sources.json")
REQUIRED_FIELDS = {
    "source_id",
    "title",
    "publisher",
    "url",
    "topics",
    "region",
    "content_type",
    "publication_date",
    "last_updated",
    "date_accessed",
    "complete_content_accessible",
    "intended_audience",
    "review_date",
    "approval_status",
    "approved_by",
    "notes",
}
ALLOWED_TOPICS = {
    "cycle_tracking",
    "reproductive_health_visit",
    "first_prenatal_visit",
    "perimenopause_changes",
    "pcos_overview",
    "cycle_wellness",
}
ALLOWED_STATUSES = {
    "pending_review",
    "approved",
    "rejected",
    "needs_update",
}
ALLOWED_REGIONS = {"global", "india", "us", "uk"}


def approved_sources(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return only explicitly approved records; candidates never enter this set."""
    return [record for record in records if record.get("approval_status") == "approved"]


def validate(records: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(records, list):
        return ["Register root must be a JSON array."]

    seen_ids: set[str] = set()
    for index, record in enumerate(records):
        label = f"record[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{label} must be a JSON object.")
            continue

        missing = REQUIRED_FIELDS - record.keys()
        if missing:
            errors.append(f"{label} is missing fields: {', '.join(sorted(missing))}.")

        source_id = record.get("source_id")
        if not isinstance(source_id, str) or not re.fullmatch(r"SRC\d{3,}", source_id):
            errors.append(f"{label}.source_id must use the SRC### format.")
        elif source_id in seen_ids:
            errors.append(f"{label}.source_id is duplicated: {source_id}.")
        else:
            seen_ids.add(source_id)

        for field in ("title", "publisher", "content_type", "notes"):
            value = record.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}.{field} must be a non-empty string.")

        audience = record.get("intended_audience")
        if not isinstance(audience, str) or not audience.strip():
            errors.append(f"{label}.intended_audience must be a non-empty string.")

        url = record.get("url")
        parsed_url = urlparse(url) if isinstance(url, str) else None
        if (
            parsed_url is None
            or parsed_url.scheme not in {"http", "https"}
            or not parsed_url.netloc
        ):
            errors.append(f"{label}.url must be an absolute HTTP or HTTPS URL.")

        topics = record.get("topics")
        if not isinstance(topics, list) or any(
            not isinstance(topic, str) or topic not in ALLOWED_TOPICS
            for topic in topics
        ):
            errors.append(f"{label}.topics must contain only canonical topic IDs.")

        status = record.get("approval_status")
        if not isinstance(status, str) or status not in ALLOWED_STATUSES:
            errors.append(f"{label}.approval_status is not an allowed value.")
        if status == "approved":
            if not record.get("review_date") or not record.get("approved_by"):
                errors.append(
                    f"{label} cannot be approved without review_date and approved_by."
                )

        region = record.get("region")
        if not isinstance(region, str) or region not in ALLOWED_REGIONS:
            errors.append(f"{label}.region is not an allowed region value.")

        review_date = record.get("review_date")
        if review_date is not None:
            try:
                if not isinstance(review_date, str):
                    raise ValueError
                date.fromisoformat(review_date)
            except ValueError:
                errors.append(f"{label}.review_date must be null or an ISO date.")

        for field in ("publication_date", "last_updated"):
            value = record.get(field)
            if value is None:
                continue
            try:
                if not isinstance(value, str):
                    raise ValueError
                if re.fullmatch(r"\d{4}-\d{2}", value):
                    date.fromisoformat(f"{value}-01")
                else:
                    date.fromisoformat(value)
            except ValueError:
                errors.append(
                    f"{label}.{field} must be null, YYYY-MM, or an ISO date."
                )

        accessed = record.get("date_accessed")
        try:
            if not isinstance(accessed, str):
                raise ValueError
            date.fromisoformat(accessed)
        except ValueError:
            errors.append(f"{label}.date_accessed must be an ISO date.")

        accessible = record.get("complete_content_accessible")
        if accessible is not None and not isinstance(accessible, bool):
            errors.append(
                f"{label}.complete_content_accessible must be true, false, or null."
            )

        approved_by = record.get("approved_by")
        if approved_by is not None and (
            not isinstance(approved_by, str) or not approved_by.strip()
        ):
            errors.append(f"{label}.approved_by must be null or a non-empty string.")

    selected = approved_sources(records)
    if any(record.get("approval_status") != "approved" for record in selected):
        errors.append("Non-approved records were included in approved_sources().")
    if any(
        record.get("approval_status") == "pending_review" for record in selected
    ):
        errors.append("A pending_review source was treated as approved.")

    return errors


def main() -> int:
    try:
        records = json.loads(REGISTER_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: Could not read {REGISTER_PATH}: {exc}", file=sys.stderr)
        return 1

    errors = validate(records)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1

    pending_count = sum(
        record["approval_status"] == "pending_review" for record in records
    )
    print(
        f"PASS: {len(records)} source records valid; "
        f"{pending_count} pending_review; "
        f"{len(approved_sources(records))} approved source(s) eligible."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
