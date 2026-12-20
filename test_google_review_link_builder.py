"""Unit tests for google_review_link_builder (standard library only)."""

import contextlib
import io
import json
import unittest

from google_review_link_builder import (
    build_maps_link,
    build_qr_url,
    build_result,
    build_review_link,
    email_template,
    main,
    validate_place_id,
    whatsapp_message,
)

# Clearly fictional sample Place ID used across the tests and README.
FICTIONAL_PLACE_ID = "ChIJFictionalExamplePlaceId123"
EXPECTED_REVIEW_LINK = (
    "https://search.google.com/local/writereview?placeid=" + FICTIONAL_PLACE_ID
)


class ReviewLinkTests(unittest.TestCase):
    def test_direct_review_link(self):
        self.assertEqual(build_review_link(FICTIONAL_PLACE_ID), EXPECTED_REVIEW_LINK)

    def test_review_link_strips_surrounding_spaces(self):
        self.assertEqual(
            build_review_link(f"  {FICTIONAL_PLACE_ID}  "), EXPECTED_REVIEW_LINK
        )

    def test_maps_link_contains_place_id_and_business_name(self):
        link = build_maps_link(FICTIONAL_PLACE_ID, "Example Bakery")
        self.assertTrue(link.startswith("https://www.google.com/maps/search/?api=1"))
        self.assertIn("query=Example+Bakery", link)
        self.assertIn(f"query_place_id={FICTIONAL_PLACE_ID}", link)

    def test_maps_link_without_business_name(self):
        link = build_maps_link(FICTIONAL_PLACE_ID)
        self.assertIn(f"query_place_id={FICTIONAL_PLACE_ID}", link)


class ValidationTests(unittest.TestCase):
    def test_empty_place_id_raises(self):
        for value in ("", "   ", None):
            with self.assertRaises(ValueError):
                validate_place_id(value)

    def test_spaces_produce_warning(self):
        cleaned, warnings = validate_place_id("ChIJ Fictional Example")
        self.assertEqual(cleaned, "ChIJFictionalExample")
        self.assertTrue(any("spaces" in warning for warning in warnings))

    def test_unusual_characters_produce_warning(self):
        _, warnings = validate_place_id("ChIJFictional!Example#123456")
        self.assertTrue(any("characters" in warning for warning in warnings))

    def test_short_place_id_produces_warning(self):
        _, warnings = validate_place_id("ChIJ123")
        self.assertTrue(any("short" in warning for warning in warnings))

    def test_typical_place_id_has_no_warnings(self):
        cleaned, warnings = validate_place_id(FICTIONAL_PLACE_ID)
        self.assertEqual(cleaned, FICTIONAL_PLACE_ID)
        self.assertEqual(warnings, [])


class TemplateTests(unittest.TestCase):
    def test_whatsapp_message_contains_business_and_link(self):
        message = whatsapp_message("Example Bakery", EXPECTED_REVIEW_LINK)
        self.assertIn("Example Bakery", message)
        self.assertIn(EXPECTED_REVIEW_LINK, message)

    def test_whatsapp_message_personalised_greeting(self):
        message = whatsapp_message("Example Bakery", EXPECTED_REVIEW_LINK, "Maria")
        self.assertTrue(message.startswith("Hi Maria,"))

    def test_email_template_subject_and_body(self):
        subject, body = email_template("Example Bakery", EXPECTED_REVIEW_LINK, "Maria")
        self.assertIn("Example Bakery", subject)
        self.assertIn("Hi Maria,", body)
        self.assertIn(EXPECTED_REVIEW_LINK, body)

    def test_templates_fall_back_without_business_name(self):
        message = whatsapp_message(None, EXPECTED_REVIEW_LINK)
        self.assertIn("our business", message)
        subject, _ = email_template("", EXPECTED_REVIEW_LINK)
        self.assertIn("our business", subject)


class QrUrlTests(unittest.TestCase):
    def test_qr_url_encodes_review_link(self):
        url = build_qr_url(EXPECTED_REVIEW_LINK, size=300)
        self.assertTrue(url.startswith("https://api.qrserver.com/v1/create-qr-code/"))
        self.assertIn("size=300x300", url)
        # The review link must be percent-encoded inside the data parameter.
        self.assertIn("data=https%3A%2F%2Fsearch.google.com", url)

    def test_qr_url_rejects_non_positive_size(self):
        with self.assertRaises(ValueError):
            build_qr_url(EXPECTED_REVIEW_LINK, size=0)


class ResultAndCliTests(unittest.TestCase):
    def test_build_result_shape(self):
        result = build_result(FICTIONAL_PLACE_ID, "Example Bakery", include_qr=True)
        self.assertEqual(result["review_link"], EXPECTED_REVIEW_LINK)
        self.assertEqual(result["warnings"], [])
        self.assertIn("qr_code_url", result)
        self.assertIn(EXPECTED_REVIEW_LINK, result["whatsapp_message"])
        self.assertIn(EXPECTED_REVIEW_LINK, result["email_body"])

    def test_build_result_without_qr_omits_qr_url(self):
        result = build_result(FICTIONAL_PLACE_ID, "Example Bakery")
        self.assertNotIn("qr_code_url", result)

    def run_cli(self, argv):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            exit_code = main(argv)
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def test_cli_text_output(self):
        exit_code, stdout, _ = self.run_cli(
            [
                "--place-id",
                FICTIONAL_PLACE_ID,
                "--business-name",
                "Example Bakery",
                "--qr",
            ]
        )
        self.assertEqual(exit_code, 0)
        self.assertIn(EXPECTED_REVIEW_LINK, stdout)
        self.assertIn("WhatsApp message:", stdout)
        self.assertIn("Email subject:", stdout)
        self.assertIn("api.qrserver.com", stdout)

    def test_cli_json_output(self):
        exit_code, stdout, _ = self.run_cli(
            [
                "--place-id",
                FICTIONAL_PLACE_ID,
                "--business-name",
                "Example Bakery",
                "--format",
                "json",
            ]
        )
        self.assertEqual(exit_code, 0)
        data = json.loads(stdout)
        self.assertEqual(data["review_link"], EXPECTED_REVIEW_LINK)
        self.assertEqual(data["business_name"], "Example Bakery")

    def test_cli_whatsapp_format_only(self):
        exit_code, stdout, _ = self.run_cli(
            [
                "--place-id",
                FICTIONAL_PLACE_ID,
                "--business-name",
                "Example Bakery",
                "--format",
                "whatsapp",
            ]
        )
        self.assertEqual(exit_code, 0)
        self.assertIn(EXPECTED_REVIEW_LINK, stdout)
        self.assertNotIn("Email subject:", stdout)

    def test_cli_warns_on_spaces_but_succeeds(self):
        exit_code, stdout, stderr = self.run_cli(
            ["--place-id", "ChIJ Fictional Example Place Id 123", "--format", "links"]
        )
        self.assertEqual(exit_code, 0)
        self.assertIn("Warning:", stderr)
        self.assertIn("writereview?placeid=ChIJFictionalExamplePlaceId123", stdout)

    def test_cli_empty_place_id_exits_with_error(self):
        with self.assertRaises(SystemExit) as caught:
            with contextlib.redirect_stderr(io.StringIO()):
                main(["--place-id", "   "])
        self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
