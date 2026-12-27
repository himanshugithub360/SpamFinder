"""Genuine order and delivery emails are not called scams, and fake parcel messages still are."""

import pytest

from delivery_samples import amazon, courier, flipkart, mailing_service, small_shop_parcel

from analyzer import Analyzer
from spam_utils import SpamDetector
from text_normalize import normalize_text


@pytest.fixture(scope="module")
def check():
    return Analyzer(SpamDetector(use_transformer=True)).analyze


@pytest.mark.parametrize("mail", [flipkart(), amazon(), courier(), small_shop_parcel(), mailing_service()],
                         ids=["flipkart", "amazon", "courier", "small-shop", "mailing-service"])
def test_genuine_delivery_emails_are_safe(check, mail):
    report = check(mail)
    assert report["level"] == "safe"
    assert not any(s["severity"] == "high" for s in report["signals"])


def test_flipkart_links_are_shown_where_they_really_go(check):
    assert {lk["domain"] for lk in check(flipkart())["links"]} == {"l.flipkart.com"}


@pytest.mark.parametrize("mail", [
    flipkart(sender="Flipkart <no-reply@flipkart-orders.top>"),
    flipkart(target="https://flipkart-track.top/login"),
    flipkart(target="https://example-parcel.example/x"),
    flipkart(host="x.sendclean.net.evil.top"),
    flipkart(more="<p>Pay Rs 49 customs fee to UPI parcel@ybl</p>"),
    flipkart(more="<p>Call +91 98123 45671 now to confirm your OTP</p>"),
    amazon(link="https://amazon-track.top/x"),
    amazon(sender="Amazon <track@amazon-parcel.top>"),
    small_shop_parcel(more="<p>Your parcel is on hold. Pay a small delivery fee of Rs 25.</p>"),
    courier(sender="Delhivery <track@delhivery-parcel.top>"),
    courier(link="https://delhivery-kyc.top/pay"),
    mailing_service(text="Your account is suspended. Verify your account and update your payment method today."),
    mailing_service(text="Your order 1234567 is on hold. Pay the customs fee to release it."),
], ids=["sender", "wrapped-link", "wrapped-link-2", "fake-wrapper", "fee", "otp-call", "amazon-link", "amazon-sender", "shop-fee",
        "courier-sender", "courier-link", "hidden-link-account", "hidden-link-fee"])
def test_fake_delivery_emails_are_still_flagged(check, mail):
    assert check(mail)["is_spam"]


@pytest.mark.parametrize("mail", [
    small_shop_parcel(more="<p>Please confirm your delivery address.</p>"),
    small_shop_parcel(link="https://parcel-redelivery.example/x"),
    small_shop_parcel(sender="Leaf Tea <leaftea.orders@gmail.com>"),
    mailing_service(sender="Order Desk <info@orderdesk.example>"),
])
def test_doubtful_order_updates_get_no_trust(check, mail):
    assert not any(s["id"] in ("payment_receipt", "official_partly", "official_notice") for s in check(mail)["signals"])


def test_rupee_sign_is_not_a_disguise(check):
    assert normalize_text("Total ₨. 2330, Example™, № 5").tricks == []
    assert "fancy_letters" in normalize_text("𝐅𝐑𝐄𝐄 prize").tricks


def test_a_request_for_bank_details_still_counts(check):
    def asks(text):
        return any(s["id"] == "personal_info" for s in check(text)["signals"])
    assert not asks("Your bank account details may be requested only in case a refund is due for your order.")
    assert asks("Send your bank account details. They may be requested only once.")
    assert asks("We need your bank account details to refund your order.")
