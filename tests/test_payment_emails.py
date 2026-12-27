"""Genuine payment emails are never called scams, and fakes built from them are still caught."""

import pytest

from payment_samples import EVERYDAY, _html, angel_one, netflix, pdf, phonepe, phonepe_invoice, razorpay, sbi, small_shop, stripe

from analyzer import Analyzer
from scam_signals import analyze_url, is_official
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
    (razorpay(), "other businesses"),
], ids=["other-number", "other-tollfree", "razorpay"])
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


UNKNOWN = {"electricity board", "small shop order", "college fee"}
SHOP = "Example Store <mail@examplestore.io>"


@pytest.mark.parametrize("name, mail", [(n, _html(*m)) for n, *m in EVERYDAY], ids=[e[0] for e in EVERYDAY])
def test_everyday_payment_emails_are_not_scams(check, name, mail):
    assert check(mail)["level"] == ("caution" if name in UNKNOWN else "safe")


@pytest.mark.parametrize("mail", [phonepe_invoice(), angel_one()], ids=["phonepe", "angel-one"])
def test_an_official_email_with_a_pdf_is_safe_but_says_so(check, mail):
    report = check(mail)
    assert report["level"] == "safe" and "PDF" in report["advice"]["steps"][0]


@pytest.mark.parametrize("mail", [small_shop(), stripe()], ids=["small-shop", "stripe"])
def test_receipts_and_statements_with_a_pdf_are_not_scams(check, mail):
    assert check(mail)["level"] == "caution"


@pytest.mark.parametrize("mail", [
    # a fake receipt that wants a call, a click to cancel, a payment, a password or a code
    small_shop(more=f"<p>Didn't make this payment? Call {US_NUMBER} to cancel.</p>"),
    small_shop(more="<p>If you did not make this payment, cancel it here.</p>"),
    small_shop(more="<p>To confirm your payment, verify your card details.</p>"),
    small_shop(more="<p>Reply with your OTP to complete the order.</p>"),
    small_shop(link="https://examplestudio-login.example/login"),
    small_shop(filename="invoice.exe"),
    small_shop(filename="invoice.html"),
    small_shop(sender="Example Studio <examplestudio.pay@gmail.com>"),
    small_shop(sender="Example Studio <mail@examplestudio.top>", link="https://examplestudio.top/login"),
    _html(SHOP, "Order confirmed", "<p>Thank you for your order. Norton 360 renewed for $399.99. Amount paid: $399.99.</p>"),
    _html(SHOP, "Payment receipt", "<p>Your PayPal payment of $499.99 was successful. Amount paid $499.99.</p>"
          '<a href="https://examplestore.io/x">View transaction</a>'),
    # receipts sent through a payment company
    stripe(sender="Eleven Labs <invoice@stripe-billing.top>"),
    stripe(more=f"<p>Questions? Call {US_NUMBER}</p>"),
    stripe(more="<p>To cancel this charge, visit our site.</p>", site="https://refund-desk.example"),
    # a click counter that leads somewhere else
    angel_one(to="angelone-kyc.top%2Flogin"),
    angel_one(sender="Angel One <donotreply@angelone-in.top>"),
    # a short link that isn't PhonePe's own
    phonepe(icon="http://bit.ly/3xYzAbC"),
], ids=str.__len__)
def test_fake_receipts_are_still_flagged(check, mail):
    assert check(mail)["is_spam"]


def test_phonepe_short_links_are_only_trusted_from_phonepe(check):
    report = check(_html(SHOP, "Hello", '<p>See this</p><a href="http://bit.ly/2b5M9WB">Open</a>'))
    assert report["links"][0]["level"] != "safe"


def test_indian_banks_new_addresses(check):
    assert analyze_url("https://www.axis.bank.in/pay").level == "safe"
    assert not is_official("other.bank.in", "hdfc")  # every bank has its own name in front of .bank.in
    body = "<p>Your credit card payment of Rs 4,500 was received. Thank you.</p><a href='https://{0}/cards'>View</a>"
    assert check(_html("PNB <alerts@pnb.bank.in>", "Payment received", body.format("www.pnb.bank.in")))["level"] == "safe"
    assert check(_html("PNB <alerts@pnb.bank.in>", "Payment received", body.format("pnb-bank.in.net")))["level"] != "safe"
    fake = "<p>Your credit card payment is due today. Pay now to avoid a penalty.</p><a href='https://axis-bank.in.net/pay'>Pay</a>"
    assert check(_html("Axis Bank <alerts@axis-bank.in.net>", "Payment due", fake))["is_spam"]


@pytest.mark.parametrize("site", ["sbicard.com", "hdfclife.com", "icicidirect.com", "paytmmoney.com", "amazonpay.in", "upstox.com"])
def test_real_companies_with_a_brand_in_their_name(check, site):
    assert analyze_url(f"https://www.{site}/pay").level == "safe"
    body = "<p>Your payment of Rs 4,500 is due on 5 January. Please pay to avoid a late fee.</p><a href='https://www.{0}/pay'>Pay now</a>"
    assert check(_html(f"Billing <noreply@{site}>", "Payment due", body.format(site)))["level"] == "safe"
    fake = site.replace(".", "-pay.", 1)
    assert check(_html(f"Billing <noreply@{fake}>", "Payment due", body.format(fake)))["level"] != "safe"
    assert check(_html(f"Billing <noreply@{site}>", "Payment due", body.format(fake)))["level"] != "safe"


@pytest.mark.parametrize("name, site, level", [
    ("SBI Card", "sbicard.com", "safe"), ("HDFC Life", "hdfclife.com", "safe"), ("ICICI Direct", "icicidirect.com", "safe"),
    ("Paytm Money", "paytmmoney.com", "safe"), ("Amazon Pay", "amazonpay.in", "safe"),
    ("SBI Card", "sbicard-pay.com", "spam"), ("Netflix", "sbicard.com", "caution"), ("SBI", "upstox.com", "caution"),
])
def test_sister_company_names_are_not_impersonation(check, name, site, level):
    report = check(_html(f"{name} <statements@{site}>", "Payment due", "<p>Your payment of Rs 4,500 is due on 5 January.</p>"
                         f"<a href='https://www.{site}/pay'>Pay now</a>"))
    assert report["level"] == level
    assert any(s["id"] == "spoofed_sender" for s in report["signals"]) == (level != "safe")
