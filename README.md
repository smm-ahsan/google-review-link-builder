# Google Review Link Builder — Generate a Direct Google Review Request Link from a Place ID, with WhatsApp and Email Templates

A free, dependency-free Python command-line tool that turns a **Google Place ID** into a **direct Google review link** you can send to customers, plus ready-to-copy **WhatsApp review request** and **email review request** message templates. Built for local businesses, restaurants, clinics, salons, shops and agencies that want to **get more Google reviews** for their **Google Business Profile** without asking customers to search for the business first.

When a happy customer taps the link, Google opens the review box for your business straight away:

```text
https://search.google.com/local/writereview?placeid=YOUR_PLACE_ID
```

That one-tap review link is ideal for WhatsApp messages, email follow-ups, receipts, table cards, packaging inserts and QR codes — anywhere a shorter path to a five-star review helps your local SEO and Google Maps visibility.

> This is an independent open-source tool and is not affiliated with Google. It only builds URL strings locally; it makes no network requests and needs no API key, account or credentials.

## Features

- **Direct Google review link generator** — builds `https://search.google.com/local/writereview?placeid=PLACE_ID` from your Google Place ID.
- **Google Maps link variant** — also builds a Maps search link with `query_place_id`, so customers can view your listing, photos, hours and directions.
- **WhatsApp review request template** — a short, polite, copy-and-paste message with your business name and review link already inserted.
- **Email review request template** — a ready subject line and email body with the review link inserted.
- **Optional customer personalisation** — add `--customer-name Maria` to greet each customer by name.
- **Loose Place ID validation** — warns about spaces, unusual characters or a suspiciously short ID (a common copy-and-paste mistake), and refuses an empty Place ID. It never blocks a plausible ID.
- **Optional QR code URL** — `--qr` prints a QR-code image URL for the review link, handy for counter cards and receipts (see the external-service note below).
- **Five output formats** — full `text`, machine-readable `json`, `links` only, `whatsapp` only, or `email` only.
- **Python standard library only** — no `pip install`, no dependencies, no API key, no network calls.

## How to find your Google Place ID

Every business listed on Google Maps has a unique Place ID (it usually starts with `ChIJ`). To find yours:

1. Open Google's official [Place ID Finder](https://developers.google.com/maps/documentation/javascript/examples/places-placeid-finder).
2. Type your business name and location into the search box and select your business from the suggestions.
3. Copy the **Place ID** shown for your business (for example `ChIJ...`). That is the value to pass to `--place-id`.

Tips:

- The Place ID is **not** your business name, address, phone number or the numeric CID in some Maps URLs — if the value contains spaces, it is probably the wrong thing, and this tool will warn you.
- Your Google Business Profile dashboard may also offer its own short review link (a `g.page` link). This tool is for when you want the standard Place ID review link plus matching WhatsApp and email wording, generated consistently for one business or many client businesses.

## Install

Requires Python 3.8 or newer. There is nothing to install from PyPI and no dependencies to download:

```bash
git clone https://github.com/<your-username>/google-review-link-builder.git
cd google-review-link-builder
python3 google_review_link_builder.py --help
```

Or simply download `google_review_link_builder.py` and run it with Python 3.

## Usage

```bash
python3 google_review_link_builder.py --place-id YOUR_PLACE_ID --business-name "Your Business Name"
```

### Options

| Option | Description |
| --- | --- |
| `--place-id PLACE_ID` | Required. Google Place ID for the business, for example `ChIJ...`. |
| `--business-name NAME` | Business name used in the WhatsApp and email templates (`--name` also works). |
| `--customer-name NAME` | Optional customer first name used to personalise the greeting. |
| `--format text\|json\|links\|whatsapp\|email` | Output format (default: `text`). |
| `--qr` | Also print a QR-code image URL (external service, see below). |
| `--qr-size PIXELS` | QR code size in pixels when `--qr` is used (default: `300`). |
| `-h`, `--help` | Show help and exit. |

### Example: full output with WhatsApp and email templates

The Place ID below is clearly fictional — replace it with your real Place ID. This output was captured from a real run of the tool:

```bash
python3 google_review_link_builder.py --place-id ChIJFictionalExamplePlaceId123 --business-name "Example Bakery" --customer-name Maria --qr
```

```text
Business: Example Bakery
Place ID: ChIJFictionalExamplePlaceId123

Google review link (send this to customers):
https://search.google.com/local/writereview?placeid=ChIJFictionalExamplePlaceId123

Google Maps link:
https://www.google.com/maps/search/?api=1&query=Example+Bakery&query_place_id=ChIJFictionalExamplePlaceId123

QR code URL (external service, only opened if you visit it):
https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=https%3A%2F%2Fsearch.google.com%2Flocal%2Fwritereview%3Fplaceid%3DChIJFictionalExamplePlaceId123

WhatsApp message:
Hi Maria, thank you for choosing Example Bakery. If you were happy with your experience, we would really appreciate a short Google review. It takes less than a minute and helps other customers find us:
https://search.google.com/local/writereview?placeid=ChIJFictionalExamplePlaceId123
Thank you so much for your support!

Email subject:
How was your experience with Example Bakery?

Email body:
Hi Maria,

Thank you for choosing Example Bakery. We hope you had a great experience.

If you have a minute, we would really appreciate a short Google review. Your feedback helps us improve and helps other customers choose with confidence.

Leave a review here:
https://search.google.com/local/writereview?placeid=ChIJFictionalExamplePlaceId123

Thank you so much for your support.

Best regards,
The Example Bakery team
```

### Example: links only

```bash
python3 google_review_link_builder.py --place-id ChIJFictionalExamplePlaceId123 --business-name "Example Bakery" --format links
```

```text
Review link: https://search.google.com/local/writereview?placeid=ChIJFictionalExamplePlaceId123
Maps link:   https://www.google.com/maps/search/?api=1&query=Example+Bakery&query_place_id=ChIJFictionalExamplePlaceId123
```

### Example: JSON output for scripts

```bash
python3 google_review_link_builder.py --place-id ChIJFictionalExamplePlaceId123 --business-name "Example Bakery" --format json
```

```json
{
  "business_name": "Example Bakery",
  "place_id": "ChIJFictionalExamplePlaceId123",
  "warnings": [],
  "review_link": "https://search.google.com/local/writereview?placeid=ChIJFictionalExamplePlaceId123",
  "maps_link": "https://www.google.com/maps/search/?api=1&query=Example+Bakery&query_place_id=ChIJFictionalExamplePlaceId123",
  "whatsapp_message": "Hi there, thank you for choosing Example Bakery. If you were happy with your experience, we would really appreciate a short Google review. It takes less than a minute and helps other customers find us:\nhttps://search.google.com/local/writereview?placeid=ChIJFictionalExamplePlaceId123\nThank you so much for your support!",
  "email_subject": "How was your experience with Example Bakery?",
  "email_body": "Hi there,\n\nThank you for choosing Example Bakery. We hope you had a great experience.\n\nIf you have a minute, we would really appreciate a short Google review. Your feedback helps us improve and helps other customers choose with confidence.\n\nLeave a review here:\nhttps://search.google.com/local/writereview?placeid=ChIJFictionalExamplePlaceId123\n\nThank you so much for your support.\n\nBest regards,\nThe Example Bakery team"
}
```

More ready-made commands are in [`examples/sample-commands.txt`](examples/sample-commands.txt).

## QR code note (external service)

With `--qr`, the tool prints a QR-code image URL pointing at the external `api.qrserver.com` service. The tool itself makes **no network request** — it only builds the URL string locally. The review link is sent to that external service only if you choose to open the URL in a browser to download the QR image. If you prefer, paste the review link into any QR code generator you trust instead; the link works the same either way.

## Good practice when asking for Google reviews

- Ask every happy customer the same polite way; do not offer discounts or gifts in exchange for reviews, and do not only ask customers you expect to leave five stars — that breaks Google's review policies.
- Send the request soon after the visit or delivery, while the experience is fresh.
- Keep the message short on WhatsApp, and make the review link the only link in the message.

## Running the tests

The test suite uses Python's built-in `unittest` and needs no extra packages:

```bash
python3 -m unittest -v
```

## Project layout

```text
google-review-link-builder/
├── google_review_link_builder.py        # the CLI tool (standard library only)
├── test_google_review_link_builder.py   # unittest test suite
├── examples/
│   └── sample-commands.txt              # sample input and ready-made commands
├── README.md
└── LICENSE                              # MIT
```

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 SMM Ahsan.
