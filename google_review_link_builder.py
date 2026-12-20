#!/usr/bin/env python3
"""Google Review Link Builder.

Build a direct Google review request link from a Google Place ID, plus
ready-to-send WhatsApp and email review-request message templates.

Standard library only. This tool makes no network requests: it only
constructs URL strings locally, including an optional QR-code image URL
that points at an external QR service (see ``build_qr_url``).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import List, Optional, Sequence, Tuple
from urllib.parse import quote, quote_plus

REVIEW_LINK_BASE = "https://search.google.com/local/writereview?placeid="
MAPS_LINK_BASE = "https://www.google.com/maps/search/?api=1"
# External service: this URL is only printed as a string. Opening it in a
# browser asks api.qrserver.com to render a QR code for the review link.
# Nothing is fetched by this tool, and the review link is sent to that
# service only if you choose to open the URL.
QR_URL_BASE = "https://api.qrserver.com/v1/create-qr-code/"

# Real Place IDs are opaque strings, usually made of letters, digits,
# underscores and hyphens (for example starting with "ChIJ"). Validation
# here is deliberately loose: warn, do not hard-fail, on anything unusual.
_PLACE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


def validate_place_id(place_id: str) -> Tuple[str, List[str]]:
    """Clean a Place ID loosely and return ``(cleaned, warnings)``.

    Raises ``ValueError`` for an empty Place ID. Warns (but still returns
    a usable value) when the input contains spaces or characters that are
    unusual for a Google Place ID.
    """
    warnings: List[str] = []

    if place_id is None or not str(place_id).strip():
        raise ValueError("Place ID must not be empty.")

    raw = str(place_id)
    if raw != raw.strip():
        warnings.append("Place ID had leading or trailing spaces; they were removed.")
    cleaned = raw.strip()

    if any(char.isspace() for char in cleaned):
        warnings.append(
            "Place ID contains spaces, which is unusual. "
            "Check that you copied the Place ID, not the business name or address."
        )
        cleaned = "".join(cleaned.split())

    if not _PLACE_ID_PATTERN.match(cleaned):
        warnings.append(
            "Place ID contains characters other than letters, digits, "
            "underscores or hyphens, which is unusual for a Google Place ID."
        )

    if len(cleaned) < 10:
        warnings.append(
            "Place ID looks very short. Real Google Place IDs are usually "
            "much longer; double-check the value you copied."
        )

    return cleaned, warnings


def build_review_link(place_id: str) -> str:
    """Return the direct 'write a review' link for a Place ID."""
    cleaned, _ = validate_place_id(place_id)
    return REVIEW_LINK_BASE + quote(cleaned, safe="")


def build_maps_link(place_id: str, business_name: Optional[str] = None) -> str:
    """Return a Google Maps link that opens the place by its Place ID."""
    cleaned, _ = validate_place_id(place_id)
    query = quote_plus(business_name.strip()) if business_name and business_name.strip() else "Google"
    return f"{MAPS_LINK_BASE}&query={query}&query_place_id={quote(cleaned, safe='')}"


def build_qr_url(review_link: str, size: int = 300) -> str:
    """Return a QR-code image URL for ``review_link`` (external service).

    This only builds a string; no network request is made. Opening the
    URL in a browser sends the review link to api.qrserver.com, which
    renders the QR image. Use it only if you are comfortable with that,
    or paste the review link into any QR generator you prefer.
    """
    if size <= 0:
        raise ValueError("QR size must be a positive number of pixels.")
    return f"{QR_URL_BASE}?size={size}x{size}&data={quote(review_link, safe='')}"


def _display_name(business_name: Optional[str]) -> str:
    name = (business_name or "").strip()
    return name if name else "our business"


def whatsapp_message(
    business_name: Optional[str],
    review_link: str,
    customer_name: Optional[str] = None,
) -> str:
    """Return a short, polite WhatsApp review-request message."""
    business = _display_name(business_name)
    greeting = f"Hi {customer_name.strip()}," if customer_name and customer_name.strip() else "Hi there,"
    return (
        f"{greeting} thank you for choosing {business}. "
        "If you were happy with your experience, we would really appreciate "
        "a short Google review. It takes less than a minute and helps other "
        f"customers find us:\n{review_link}\nThank you so much for your support!"
    )


def email_template(
    business_name: Optional[str],
    review_link: str,
    customer_name: Optional[str] = None,
) -> Tuple[str, str]:
    """Return ``(subject, body)`` for a polite review-request email."""
    business = _display_name(business_name)
    greeting = f"Hi {customer_name.strip()}," if customer_name and customer_name.strip() else "Hi there,"
    subject = f"How was your experience with {business}?"
    body = (
        f"{greeting}\n\n"
        f"Thank you for choosing {business}. We hope you had a great experience.\n\n"
        "If you have a minute, we would really appreciate a short Google review. "
        "Your feedback helps us improve and helps other customers choose with "
        "confidence.\n\n"
        f"Leave a review here:\n{review_link}\n\n"
        "Thank you so much for your support.\n\n"
        f"Best regards,\nThe {business} team"
    )
    return subject, body


def build_result(
    place_id: str,
    business_name: Optional[str] = None,
    customer_name: Optional[str] = None,
    include_qr: bool = False,
    qr_size: int = 300,
) -> dict:
    """Build every link and template for one business as a dict."""
    cleaned, warnings = validate_place_id(place_id)
    review_link = build_review_link(cleaned)
    subject, body = email_template(business_name, review_link, customer_name)
    result = {
        "business_name": _display_name(business_name),
        "place_id": cleaned,
        "warnings": warnings,
        "review_link": review_link,
        "maps_link": build_maps_link(cleaned, business_name),
        "whatsapp_message": whatsapp_message(business_name, review_link, customer_name),
        "email_subject": subject,
        "email_body": body,
    }
    if include_qr:
        result["qr_code_url"] = build_qr_url(review_link, qr_size)
    return result


def format_text(result: dict, output_format: str = "text") -> str:
    """Render a result dict as plain text for the terminal."""
    if output_format == "links":
        lines = [f"Review link: {result['review_link']}", f"Maps link:   {result['maps_link']}"]
        if "qr_code_url" in result:
            lines.append(f"QR code URL (external service): {result['qr_code_url']}")
        return "\n".join(lines)
    if output_format == "whatsapp":
        return result["whatsapp_message"]
    if output_format == "email":
        return f"Subject: {result['email_subject']}\n\n{result['email_body']}"

    lines = [
        f"Business: {result['business_name']}",
        f"Place ID: {result['place_id']}",
        "",
        "Google review link (send this to customers):",
        result["review_link"],
        "",
        "Google Maps link:",
        result["maps_link"],
    ]
    if "qr_code_url" in result:
        lines += [
            "",
            "QR code URL (external service, only opened if you visit it):",
            result["qr_code_url"],
        ]
    lines += [
        "",
        "WhatsApp message:",
        result["whatsapp_message"],
        "",
        "Email subject:",
        result["email_subject"],
        "",
        "Email body:",
        result["email_body"],
    ]
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="google_review_link_builder.py",
        description=(
            "Build a direct Google review request link from a Google Place ID, "
            "plus ready WhatsApp and email review-request message templates. "
            "Standard library only; no network requests are made."
        ),
        epilog=(
            "Example:\n"
            "  python3 google_review_link_builder.py "
            "--place-id ChIJFictionalExamplePlaceId123 "
            '--business-name "Example Bakery" --qr\n\n'
            "Find your Place ID with Google's Place ID Finder: "
            "https://developers.google.com/maps/documentation/javascript/examples/places-placeid-finder"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--place-id",
        required=True,
        help="Google Place ID for the business, for example ChIJ... (see README for how to find it).",
    )
    parser.add_argument(
        "--business-name",
        "--name",
        dest="business_name",
        default=None,
        help='Business name used in the message templates, for example "Example Bakery".',
    )
    parser.add_argument(
        "--customer-name",
        default=None,
        help="Optional customer first name used to personalise the greeting.",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "links", "whatsapp", "email"],
        default="text",
        help="Output format (default: text). Use json to pipe into other tools.",
    )
    parser.add_argument(
        "--qr",
        action="store_true",
        help=(
            "Also print a QR-code image URL. The URL points at the external "
            "api.qrserver.com service and is only a string; this tool makes "
            "no network request."
        ),
    )
    parser.add_argument(
        "--qr-size",
        type=int,
        default=300,
        help="QR code size in pixels when --qr is used (default: 300).",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        result = build_result(
            place_id=args.place_id,
            business_name=args.business_name,
            customer_name=args.customer_name,
            include_qr=args.qr,
            qr_size=args.qr_size,
        )
    except ValueError as exc:
        parser.error(str(exc))
        return 2  # pragma: no cover - parser.error exits first

    for warning in result["warnings"]:
        print(f"Warning: {warning}", file=sys.stderr)

    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_text(result, args.format))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
