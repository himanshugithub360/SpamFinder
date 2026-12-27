"""Genuine payment emails are never called scams, and fakes built from them are still caught."""

import pytest

from payment_samples import _html, netflix, phonepe, phonepe_invoice, razorpay, sbi

from analyzer import Analyzer
from spam_utils import SpamDetector

SBI = "SBCollect <donotreply.inb@alerts.sbi.co.in>"
US_NUMBER = "+1 (888) 555-0142"


@pytest.fixture(scope="module")
def check():
    return Analyzer(SpamDetector(use_transformer=True)).analyze


@pytest.mark.parametrize("mail", [netflix(), netflix("update"), sbi(), phonepe()], ids=["welcome", "update", "sbi", "phonepe"])
def test_genuine_payment_emails_are_safe(check, mail):
    report = check(mail)
    assert report["level"] == "safe" and not report["is_spam"]
    assert any(s["id"] == "official_notice" for s in report["signals"])


@pytest.mark.parametrize("mail, advice", [
    (netflix(phone="Questions? Call 1-866-579-7172"), "phone number"),
    (sbi(numbers="1800 555 0142"), "phone number"),
    (phonepe_invoice(), "PDF"),
    (razorpay(), "other businesses"),
], ids=["other-number", "other-tollfree", "pdf-invoice", "razorpay"])
def test_one_unconfirmed_detail_means_be_careful(check, mail, advice):
    report = check(mail)
    assert report["level"] == "caution" and not report["is_spam"]
    assert advice in report["advice"]["steps"][0]


@pytest.mark.parametrize("mail", [
    netflix(sender="Netflix <info@netflix-billing.top>"),
    netflix(sender="Netflix <netflix.help@gmail.com>"),
    netflix(link="https://netflix-pay.top/login"),
    netflix("update", link="https://billing-secure.example.com/pay"),
    netflix(phone=f"If you did not make this payment, call {US_NUMBER} now."),
    netflix(phone=f"Questions? Call {US_NUMBER} to cancel this charge."),
    netflix(more=f"<p>Call us now on {US_NUMBER} to get a refund.</p>"),
    netflix(more="<p>Your account was charged Rs 49,999. If this was not you, act immediately.</p>",
            phone=f"Questions? Call {US_NUMBER}"),
    netflix(more="<p>WhatsApp our support team on +91 98123 45670 for a refund</p>"),
    sbi(sender="SBI <alerts@sbi-kyc.top>"),
    sbi(mail="sbicollect.help@gmail.com"),
    _html(SBI, "KYC", "<p>Your account will be blocked today. Send your OTP and PIN to 9812345670.</p>"),
    _html(SBI, "KYC", "<p>Your account will be blocked today. Reply with your card number and OTP.</p>"),
    _html(SBI, "KYC", "<p>Your account will be blocked today. Visit sbi-kyc.top to update.</p>"),
    _html(SBI, "Refund", "<p>Dear customer, pay Rs 500 processing fee to UPI refund@ybl to release your refund today.</p>"),
    _html(SBI, "Refund", "<p>Dear customer, send Rs 500 to refund@ybl today to release your refund.</p>"),
    phonepe(sender="PhonePe <noreply@phonepe-support.top>"),
    phonepe(help_="support-phonepe.top"),
    phonepe_invoice(filename="invoice.exe"),
    phonepe_invoice(filename="invoice.pdf.exe"),
    phonepe_invoice(filename="invoice.html"),
    phonepe_invoice(sender="PhonePe <reports@phonepe-gst.top>"),
    razorpay(sender="Payments <no-reply@razorpay-pay.top>"),
    _html("Payments <no-reply@razorpay.com>", "Payment request", "<p>Prize Dept requested a payment of Rs 4,999. Pay now to "
          'claim your prize.</p><a href="https://razorpay.com/pay/x">Pay now</a>'),
])
def test_fakes_are_still_flagged(check, mail):
    assert check(mail)["is_spam"]


def test_never_ask_exemption_stops_at_but(check):
    """"We never ask ... but send your card details" is still a request for card details."""
    report = check("We never ask for passwords but send your bank details to continue with the refund.")
    assert any(s["id"] == "personal_info" for s in report["signals"])
