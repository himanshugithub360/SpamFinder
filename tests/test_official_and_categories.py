"""Official emails (IRCTC, government, banks) are safe, fakes of them are not, and every message gets a category."""

import re
from pathlib import Path

import pytest

import delivery_samples as delivery
import payment_samples as payment
from job_alert_samples import linkedin
from official_samples import FAKES, OFFICIAL, irctc_cancel
from payment_samples import _html

from analyzer import Analyzer
from categories import CATEGORIES
from spam_utils import SpamDetector

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def analyzer():
    return Analyzer(SpamDetector(use_transformer=True))


@pytest.fixture(scope="module")
def check(analyzer):
    return analyzer.analyze


@pytest.mark.parametrize("mail, category", [o[1:] for o in OFFICIAL], ids=[o[0] for o in OFFICIAL])
def test_official_emails_are_safe(check, mail, category):
    report = check(mail)
    assert report["level"] == "safe" and not report["is_spam"]
    assert not any(s["weight"] > 0 for s in report["signals"])
    assert category in (None, report["category"]["id"])


@pytest.mark.parametrize("mail", [f[1] for f in FAKES], ids=[f[0] for f in FAKES])
def test_fake_official_emails_are_still_flagged(check, mail):
    report = check(mail)
    assert report["is_spam"] and report["category"]["id"] in ("scam", "spam")


def test_an_unknown_link_in_an_official_email_is_never_safe(check):
    mail = _html("IRCTC <info@irctc.co.in>", "Station news", "<p>Hello, new lounges are open at three stations.</p>"
                 "<a href='https://www.irctc.co.in/lounge'>See lounges</a> <a href='https://travel-blog.example/lounges'>Read a review</a>")
    report = check(mail)
    assert report["level"] != "safe" and "travel-blog.example" in report["advice"]["steps"][0]


@pytest.mark.parametrize("host", ["my-gov.in", "gov.in.refund.top", "nic.in.example"])
def test_government_look_alikes_are_not_government(check, host):
    report = check(_html(f"Office <no-reply@{host}>", "Notice", f"<p>Read the notice.</p><a href='https://{host}/n'>Notice</a>"))
    assert not any(s["id"].startswith("official") for s in report["signals"]) and report["category"]["id"] != "government"


@pytest.mark.parametrize("mail, category", [
    (delivery.flipkart(), "delivery"), (delivery.amazon(), "delivery"), (payment.netflix(), "payment"), (payment.sbi(), "bank"),
    (linkedin(), "jobs"), (irctc_cancel(sender="IRCTC <x@irctc-refund.top>"), "scam"),
    ("Your OTP is 482913. Do not share it with anyone.", "security"),
    ("From: Ravi <ravi@gmail.com>\nSubject: Hello\n\nHi, are we meeting on Sunday? Bring the book.", "personal"),
    ("From: TechBytes <hi@techbytes.example>\nSubject: This week in tech\n\nTop stories of the week. Unsubscribe", "newsletter"),
    ("Hey, are we still on for lunch tomorrow?", "other"),
])
def test_the_category_says_what_the_message_is(check, mail, category):
    assert check(mail)["category"]["id"] == category


def test_every_report_has_a_category(analyzer):
    texts = ["hello", "", "WIN a FREE prize now!!! Call 09061234567", irctc_cancel()]
    for report in analyzer.analyze_many(texts):
        assert report["category"]["id"] in CATEGORIES and report["category"]["label"]


def test_the_screens_show_the_category():
    for name in ("extension/render.js", "extension/background.js", "web/outlook/taskpane.js", "web/app/app.js", "addons/gmail/Code.gs"):
        assert "r.category" in (ROOT / name).read_text(encoding="utf-8"), name
    assert re.search(r'id="catLabel"', (ROOT / "web/app/index.html").read_text(encoding="utf-8"))
