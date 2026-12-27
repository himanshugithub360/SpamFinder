"""Genuine company notices are not called scams, and imitations of them still are."""

import pytest

from advert_samples import ADVERTS, SCAMS, as_email
from job_alert_samples import linkedin, naukri, wellfound

from analyzer import Analyzer
from scam_signals import find_urls
from spam_utils import SpamDetector
from text_normalize import normalize_text

GOOGLE = '"Google Play" <googleplay-noreply@google.com>'
SUBS = "https://play.google.com/store/account/subscriptions"


@pytest.fixture(scope="module")
def check():
    analyzer = Analyzer(SpamDetector(use_transformer=True))

    def run(sender=GOOGLE, link=SUBS, extra="", headers="", threshold=0.5):
        mail = (f"From: {sender}\r\nSubject: Final reminder: WPS Office subscription suspended due to payment issue\r\n"
                f"{headers}MIME-Version: 1.0\r\nContent-Type: text/html; charset=utf-8\r\n\r\n"
                "<p>Your WPS Office subscription on Google Play needs attention. It was suspended because of a payment "
                f"issue. Update your payment method.</p><a href=\"{link}\">Update payment method</a><p>{extra}</p>"
                '<a href="https://support.google.com/googleplay">Help Center</a>')
        return analyzer.analyze(mail, threshold)
    run.analyzer = analyzer
    return run


def test_genuine_google_play_notice_is_safe(check):
    r = check()
    assert r["level"] == "safe" and r["official_notice"]
    assert not [s for s in r["signals"] if s["weight"] > 0]
    assert "forged" in r["advice"]["summary"]
    assert "job_alert" not in r and not r["advice"]["steps"]


@pytest.mark.parametrize("threshold", [0.2, 0.5, 0.8])
def test_safe_at_every_strictness(check, threshold):
    assert check(threshold=threshold)["level"] == "safe"


@pytest.mark.parametrize("change", [
    {"sender": '"Google Play" <billing@gplay-help.top>'},
    {"sender": '"Google Play" <google.play.billing@gmail.com>'},
    {"sender": '"Google Play" <noreply@google.com.billing-help.net>'},
    {"link": "http://gplay-billing.top/pay"},
    {"link": "https://wps-billing-update.example.com/pay"},
    {"link": "https://bit.ly/3xYz12"},
    {"link": "https://sites.google.com/view/play-billing"},
    {"link": "https://docs.google.com/forms/d/e/abc/viewform"},
    {"link": "https://www.google.com/url?q=https://evil.example.com/pay"},
    {"link": "https://accounts.google.com/x?continue=https%3A%2F%2Fevil.example.com"},
    {"link": "https://accounts.google.com/x?continue=%2F%2Fevil.example.com"},
    {"extra": "Call our helpline now on +1 (888) 555-0142 to cancel."},
    {"extra": "Reply with your OTP and card number to confirm."},
    {"extra": "Pay with a Google Play gift card to restore access."},
    {"extra": "Open the attached invoice."},
    {"headers": "Reply-To: billing@evil-help.com\r\n"},
    {"headers": "Authentication-Results: mx.test; dmarc=fail header.from=google.com\r\n"},
])
def test_imitations_get_no_trust(check, change):
    r = check(**change)
    assert "official_notice" not in r
    assert r["is_spam"], (r["level"], r["risk_score"])


@pytest.mark.parametrize("sender", [
    '"PayPal" <service@paypal.com>', '"Drive" <drive-shares-noreply@google.com>',
    '"Google Calendar" <calendar-notification@google.com>',
])
def test_senders_that_carry_strangers_text_get_no_trust(check, sender):
    assert "official_notice" not in check(sender=sender)


# ------------------------------------------------------------------ companies from known_companies.py
CLAUDE = '"Anthropic" <no-reply-i57wPBOiw4SRKpCRB-AL9Q@mail.anthropic.com>'


@pytest.fixture(scope="module")
def alert():
    analyzer = Analyzer(SpamDetector(use_transformer=True))

    def run(sender=CLAUDE, link="https://claude.ai/settings/account", more=""):
        return analyzer.analyze(
            f"From: {sender}\r\nSubject: Security alert: new trusted device added to your account\r\n"
            "MIME-Version: 1.0\r\nContent-Type: text/html; charset=utf-8\r\n\r\n"
            "<h1>A new trusted device was added to your account</h1><p>If this was you, no action is needed. If you "
            "don't recognize this activity, review your devices and secure your account now.</p><p>Device: Windows"
            f"</p><a href=\"{link}\">Review devices</a>{more}")
    return run


@pytest.mark.parametrize("sender,link", [
    (CLAUDE, "https://claude.ai/settings/account"),
    ('"OpenAI" <noreply@tm.openai.com>', "https://chatgpt.com/settings/security"),
    ('"GitHub" <noreply@github.com>', "https://github.com/settings/security-log"),
    ('"Render" <no-reply@render.com>', "https://dashboard.render.com/account"),
    ('"Netflix" <info@account.netflix.com>', "https://www.netflix.com/account/devices"),
    ('"Zerodha" <no-reply@zerodha.com>', "https://kite.zerodha.com/login"),
])
def test_genuine_security_alerts_are_safe(alert, sender, link):
    r = alert(sender, link)
    assert r["level"] == "safe" and r["official_notice"]


def test_footer_icons_are_fine_but_support_on_social_media_is_not(alert):
    icons = '<a href="https://x.com/AnthropicAI"></a><a href="https://www.linkedin.com/company/anthropic">LinkedIn</a>'
    assert alert(more=icons)["level"] == "safe"
    assert "official_notice" not in alert(more='<a href="https://x.com/claude_help_desk">Message our support team</a>')
    assert "official_notice" not in alert(more="<p>Write to us: https://x.com/claude_help_desk</p>")


@pytest.mark.parametrize("sender,link", [
    ('"Anthropic" <security@claude-account-alert.com>', "https://claude-account-alert.com/login"),
    ('"Anthropic" <security@anthropic.com.verify-login.net>', "https://claude.ai/settings/account"),
    (CLAUDE, "https://claude-ai.account-verify.top/login"),
    (CLAUDE, "https://claude.ai.evil-login.com/settings/account"),
    (CLAUDE, "https://claude.ai/public/artifacts/abc"),
    (CLAUDE, "https://notclaude.ai/settings/account"),
    ('"GitHub" <noreply@github.com>', "https://github.com/someone/fix-your-account"),
    ('"GitHub" <notifications@github.com>', "https://github.com/settings/security"),
    ('"Render" <no-reply@render.com>', "https://render-login.onrender.com/account"),
])
def test_imitated_security_alerts_get_no_trust(alert, sender, link):
    r = alert(sender, link)
    assert "official_notice" not in r and r["is_spam"], (r["level"], r["risk_score"])


def test_a_person_called_claude_is_not_an_impostor(alert):
    ids = {s["id"] for s in alert('"Claude Martin" <claude.martin@example.org>', "https://example.org/photos")["signals"]}
    assert not ids & {"spoofed_sender", "lookalike_sender"}


# ------------------------------------------------------------------ details found in real emails
TRACKER = "https://url8792.mail.anthropic.com/ls/click?upn=u001." + "rFcAmKXLOm9u6wLRWHIUYc0QkMTx61-2B0V" * 5


@pytest.mark.parametrize("link,more", [
    (TRACKER, "<p>Or open https://claude.ai/settings/account</p>"),
    (TRACKER, "<p>Visit support.claude.com for help</p>"),
    (TRACKER, f'<a href="{TRACKER}2">claude.ai</a>'),
    (TRACKER.replace("https", "http"), ""),
    (TRACKER, "<p>We will never call you. Reference 1234567890</p>"),
    (TRACKER, "<p>IP address: 103.21.244.101</p><p>548 Market Street, PMB 90375, San Francisco, CA 94104</p>"),
    (TRACKER, "<p>We noticed Windows.In case of doubt, sign out.</p>"),
])
def test_details_of_real_alerts_do_not_block_trust(alert, link, more):
    r = alert(link=link, more=more)
    assert r["level"] == "safe" and r["official_notice"]


@pytest.mark.parametrize("more,why", [
    ("<p>Help is at claude-help-center.com</p>", "claude-help-center.com"),
    ("<p>Call us now on +1 (888) 555-0142</p>", "phone number"),
    ("<p>See the attached form</p>", "attachment"),
])
def test_the_reason_for_not_trusting_is_shown(alert, more, why):
    r = alert(more=more)
    assert "official_notice" not in r and r["is_spam"]
    assert why in r["advice"]["steps"][0] and "Anthropic" in r["advice"]["steps"][0]


@pytest.mark.parametrize("label,link", [
    ("claude.ai", "https://evil-tracker.com/ls/click"),
    ("claude.ai", "https://mail.anthropic.com.evil.net/ls/click"),
])
def test_a_link_that_only_looks_like_the_company_stays_flagged(alert, label, link):
    r = alert(more=f'<a href="{link}">{label}</a>')
    assert "official_notice" not in r and r["is_spam"]


def test_neighbouring_links_and_cells_do_not_run_together():
    from email_tools import html_to_text

    text, _ = html_to_text('<a href="https://a.com">Review devices</a><a href="https://b.com">claude.ai</a>'
                           "<table><tr><td>Device</td><td>Windows</td></tr></table>Open <a href='#'>this</a>.")
    assert "devices claude.ai" in text and "Device Windows" in text and "Open this." in text


# ------------------------------------------------------------------ links that Gmail adds itself
MAP = "https://www.google.com/maps/search/548+Market+Street,+PMB+90375,+San+Francisco,+CA+94104?entry=gmail&amp;source=g"
ADDRESS = "548 Market Street, PMB 90375, San Francisco, CA 94104"


@pytest.mark.parametrize("more", [
    f'<p>Anthropic, PBC <a href="{MAP}">{ADDRESS}</a></p>',
    f'<p>Anthropic, PBC <a href="{MAP}">548 Market Street, PMB 90375,<br>San Francisco</a>, CA 94104</p>',
    f'<p><a href="{MAP.replace(",", "%2C")}">{ADDRESS}</a></p>',
])
def test_gmails_own_map_link_does_not_block_trust(alert, more):
    r = alert(more=more)
    assert r["level"] == "safe" and r["official_notice"]


@pytest.mark.parametrize("link", [
    MAP.replace("548+Market+Street", "Claude+Support+Helpdesk"),  # not the address in the email
    "https://www.google.com/maps/d/viewer?mid=abc",               # a map anyone can make
    "https://www.google.com/url?q=https://evil.example/login",
    "https://www.google.com/search?q=claude+support+number",
    MAP + "&amp;continue=https://evil.example",
    MAP.replace("www.google.com", "www.google.com.evil.net"),
    MAP.replace("www.google.com", "evil@www.google.com"),
])
def test_other_google_links_still_block_trust(alert, link):
    r = alert(more=f'<p><a href="{link}">{ADDRESS}</a></p>')
    assert "official_notice" not in r and r["is_spam"]


def test_a_map_link_does_not_help_a_fake(alert):
    footer = f'<p><a href="{MAP}">{ADDRESS}</a></p>'
    assert alert(sender='"Anthropic" <no-reply@anthropic-security.com>', more=footer)["is_spam"]
    assert alert(link="https://claude.ai.login-check.top/account", more=footer)["is_spam"]


# ------------------------------------------------------------------ advertising: spam, not a scam
CGLE = "https://c.gle/AOA7T2VvdXaIiaT7pusN1aQqqK9dEsNMptzpylBnA0KA2gSOsjuMhZyhQzk9Bj49WdQU8SgvP1KabT"
FLIGHTS = ("<p>Hello,</p><p>We've found the best prices available for one way trips in March, from Imphal to Kolkata."
           "</p><h2>One way trips in March</h2><p>One way · 1 adult · Economy</p><p>Nonstop</p><p>Mon, Mar 1</p>"
           "<p>From ₹6,779</p>")


# Copies of three kinds of genuine Google Play notice whose links all go through c.gle.
_FOOT = (f'<p>See your Google Play <a href="{CGLE}2">Order History</a>. View the Google Play <a href="{CGLE}3">Refund '
         f'Policy</a> and the <a href="{CGLE}4">Terms of Service</a>.</p><p>Please do not reply to this message.</p>'
         '<p>Google Asia Pacific Pte. Limited, <a href="https://www.google.com/maps/search/70+Pasir+Panjang+Road,+%HASH%03'
         '?entry=gmail&amp;source=g">70 Pasir Panjang Road, #03</a>-71, Mapletree Business City, Singapore 117371</p>')
PLAY = {
    "cancelled": ("Your WPS Office-PDF,Word,Sheet,PPT subscription has been cancelled",
                  f'<a href="{CGLE}1"></a><p>Your WPS Office-PDF,Word,Sheet,PPT subscription from WPS SOFTWARE PTE. LTD. on '
                  "Google Play has been cancelled.</p><p>Order number: GPA.1234-5678-9012-34567<br>Order date: 24 Oct 2026 "
                  "7:41:44 PM IST</p>"),
    "declined": ("Final reminder: WPS Office-PDF, Word, Sheet subscription suspended due to payment issue",
                 "<p>Your WPS Office-PDF, Word, Sheet subscription needs attention</p><p>Hello Asha,<br>Your payment from UPI: "
                 "PhonePe was declined.</p><p>To keep your Yearly Plan subscription active, update your payment method or use a "
                 f'different one.</p><a href="{CGLE}5">Cancel subscription</a> <a href="{CGLE}6">Update payment</a>'
                 "<p>SUMMARY<br>Amount Due ₹2,950.00</p>"),
    "settings": ("Upcoming changes to Google Play purchase verification",
                 "<p>Biometrics (face or fingerprint) will become the default purchase verification method on Play instead of "
                 "Google Account password.</p><p>You can change your purchase verification method anytime in Settings in Google "
                 f'Play. <a href="{CGLE}7">Learn more</a></p><p>All biometrics stored on your device can be used to verify '
                 "purchases made through this Google Account: 123456789012.</p>"),
}


def play(name="cancelled", sender=GOOGLE, more="", hash_="%23"):
    subject, body = PLAY[name]
    return (f"From: {sender}\r\nSubject: {subject}\r\nMIME-Version: 1.0\r\nContent-Type: text/html; charset=utf-8\r\n\r\n"
            f"{body}{more}{_FOOT.replace('%HASH%', hash_)}")


@pytest.mark.parametrize("hash_", ["%23", "#"])
@pytest.mark.parametrize("name", PLAY)
def test_google_notices_with_tracked_links_are_safe(check, name, hash_):
    r = check.analyzer.analyze(play(name, hash_=hash_))
    assert r["level"] == "safe" and r["official_notice"], (r["risk_score"], r["advice"])


@pytest.mark.parametrize("change", [
    {"sender": '"Google Play" <googleplay-noreply@google-billing.top>'},
    {"sender": '"Google Play" <google.play.help@gmail.com>'},
    {"more": '<a href="https://c.gle.evil.net/AOA7T2">Update payment</a>'},
    {"more": '<a href="https://evil@c.gle/AOA7T2">Update payment</a>'},
    {"more": '<a href="https://play-refund.example/form">Get a refund</a>'},
    {"more": "<p>If you did not cancel, call us on +1 (888) 555-0142.</p>"},
    {"more": "<p>Reply with your OTP and card number to get a refund.</p>"},
    {"more": f'<p>To get a refund, <a href="{CGLE}9">open the document</a>.</p>'},
    {"more": f'<p>Support shared a file with you. <a href="{CGLE}9">Open</a></p>'},
])
def test_tracked_links_do_not_help_a_fake(check, change):
    r = check.analyzer.analyze(play(**change))
    assert "official_notice" not in r and r["is_spam"], (r["level"], r["risk_score"])


@pytest.fixture(scope="module")
def scan():
    return Analyzer(SpamDetector(use_transformer=True)).analyze


@pytest.fixture(scope="module")
def flights():
    analyzer = Analyzer(SpamDetector(use_transformer=True))

    def run(sender='"Google Flights" <noreply-travel@google.com>', link=CGLE, more="", body=FLIGHTS):
        return analyzer.analyze(
            f"From: {sender}\r\nSubject: Your tracked route: Imphal to Kolkata flights from ₹6,469\r\n"
            "MIME-Version: 1.0\r\nContent-Type: text/html; charset=utf-8\r\n\r\n"
            f'{body}<a href="{link}">View</a><a href="{link}2">View</a>{more}')
    return run


FOOTER = ("<p>Prices won't include bag fees. Sign in to manage your tracked flights.</p><p>Google LLC "
          '<a href="https://www.google.com/maps/search/1600+Amphitheatre+Parkway,+Mountain+View?entry=gmail&amp;source=g">'
          f'1600 Amphitheatre Parkway, Mountain View</a>, CA 94043</p><a href="{CGLE}3">Unsubscribe</a>')


@pytest.mark.parametrize("more", ["", FOOTER])
def test_company_advertising_is_safe_and_promotional(flights, more):
    r = flights(more=more)
    assert r["level"] == "safe" and not r["is_spam"]
    assert r["category"]["id"] == "promotional" and "not a scam" in r["advice"]["summary"]
    assert "scam" not in r["level_label"].lower() and not r["advice"]["report"]


@pytest.mark.parametrize("change", [
    {"sender": '"Google Flights" <noreply@google-flights-deals.com>'},
    {"link": "https://google-flights.top/pay"},
    {"link": "https://c.gle.evil.net/AOA7T2"},
    {"link": "https://evil@c.gle/AOA7T2"},
    {"more": '<a href="https://cheap-trips.example/pay">Pay</a>'},
    {"more": "<p>Sign in to verify your account to keep these prices</p>"},
    {"more": "<p>Call us now on +1 (888) 555-0142</p>"},
])
def test_fake_advertising_is_not_called_a_promotion(flights, change):
    r = flights(**change)
    assert all(s["id"] != "company_promotion" for s in r["signals"]) and r["is_spam"]


def test_a_tracking_link_alone_never_makes_an_email_safe(alert):
    r = alert(sender='"Google" <no-reply@accounts.google.com>', link=CGLE)
    assert "official_notice" not in r and r["is_spam"]


XMAS = ("<h3>New Promotional Announcement</h3><p>Hi, an announcement has been made from PsychologyClass Org.</p>"
        "<p>Xmas Sale! 80% off!</p><p>Get any of the below courses for upto 80% off</p><p>Just click the title &amp; "
        "coupon will be applied automatically.</p><p>Happy Christmas!</p>")
UDEMY = '"Udemy Instructor: PsychologyClass Org" <no-reply@e.udemymail.com>'
UDEMY_LINK = "https://e2.udemymail.com/ls/click?upn=u001.TtzRjPf63yUg9yrAxgqE78WDKTn6A2iSo8JCeA5RUg8eX9X"


def test_udemy_sale_is_a_promotion(flights):
    r = flights(sender=UDEMY, link=UDEMY_LINK, body=XMAS)
    assert r["level"] == "safe" and r["category"]["id"] == "promotional"
    assert any(s["id"] == "company_promotion" for s in r["signals"])


def test_a_members_message_through_udemy_is_never_vouched_for(alert):
    assert "official_notice" not in alert(sender=UDEMY, link=UDEMY_LINK)


def test_an_unknown_shops_advert_is_spam_but_not_vouched_for(flights):
    r = flights(sender='"Candle Barn" <news@candlebarn.example>', link="https://candlebarn.example/sale", body=XMAS)
    assert r["level"] == "spam" and r["scam_type"]["label"] == "Promotional email"
    assert all(s["id"] != "company_promotion" for s in r["signals"])


@pytest.mark.parametrize("change", [
    {"sender": '"Candle Barn" <candlebarn@gmail.com>'},
    {"sender": '"Udemy" <no-reply@udemymail-offers.top>', "link": "https://udemymail-offers.top/x"},
    {"link": "https://bit.ly/3xyz"},
    {"more": "<p>Verify your payment details to claim your prize</p>"},
    {"more": "<p>Call us now on +1 (888) 555-0142</p>"},
])
def test_suspicious_adverts_are_not_softened(flights, change):
    r = flights(**{"sender": '"Candle Barn" <news@candlebarn.example>', "link": "https://candlebarn.example/sale",
                   "body": XMAS, **change})
    assert r["is_spam"] and r["scam_type"]["label"] != "Promotional email"


@pytest.mark.parametrize("name,mail", [(n, as_email(*m)) for n, *m in ADVERTS], ids=[a[0] for a in ADVERTS])
def test_many_kinds_of_adverts_are_promotional_not_scams(scan, name, mail):
    r = scan(mail)
    assert r["category"]["id"] == "promotional"
    # A known company's advert is safe. One from a sender we don't know is spam.
    if any(s["id"] == "company_promotion" for s in r["signals"]):
        assert r["level"] == "safe" and r["scam_type"] is None
    else:
        assert r["level"] == "spam" and r["promotion"] and r["scam_type"]["label"] == "Promotional email"


@pytest.mark.parametrize("name,mail", [(n, as_email(*m)) for n, *m in SCAMS], ids=[s[0] for s in SCAMS])
def test_scams_dressed_up_as_adverts_are_not_softened(scan, name, mail):
    r = scan(mail)
    assert r["is_spam"] and "promotion" not in r and "rather than a scam" not in r["advice"]["summary"]


@pytest.mark.parametrize("sender,subject,body,link", [
    ("Amazon.in <order-update@amazon.in>", "Your order has shipped", "Your order has shipped and arrives on Monday. Track your package.", "https://www.amazon.in/orders"),
    ("Coursera <no-reply@coursera.org>", "Your certificate is ready", "Well done! Your course certificate is ready to view.", "https://www.coursera.org/certificates"),
    ("GitHub <noreply@github.com>", "A new SSH key was added", "A new SSH key was added to your account.", "https://github.com/settings/keys"),
])
def test_ordinary_company_emails_are_not_called_adverts(scan, sender, subject, body, link):
    r = scan(as_email(sender, subject, body, link))
    assert "promotion" not in r and r["level"] == "safe"


def test_headline_and_advice_never_contradict(flights):
    from scam_signals import build_advice
    advice = build_advice("danger", {"id": "marketing"}, [])
    assert "rather than a scam" not in advice["summary"] and advice["report"]


JOB_ALERTS = {
    "linkedin job alert": linkedin(), "naukri": naukri(), "wellfound": wellfound(),
    "linkedin recommendations": linkedin("LinkedIn <jobs-noreply@linkedin.com>"),
    "linkedin network": linkedin("LinkedIn <messages-noreply@linkedin.com>"),
}


@pytest.mark.parametrize("name", JOB_ALERTS)
def test_job_alerts_are_safe(check, name):
    r = check.analyzer.analyze(JOB_ALERTS[name])
    assert r["level"] == "safe" and r.get("official_notice"), (r["level"], r["risk_score"], r["advice"])
    assert not [s for s in r["signals"] if s["weight"] > 0]
    assert r["job_alert"] and "Never pay" in r["advice"]["steps"][0]
    assert "tech" not in [lk["domain"].lower().rsplit(".", 1)[-1] for lk in r["links"]]


FAKE_ALERTS = {
    "lookalike sender": linkedin("LinkedIn Job Alerts <jobalerts-noreply@linkedin-jobs.top>"),
    "gmail sender": linkedin("LinkedIn Job Alerts <linkedin.jobalerts@gmail.com>"),
    "link elsewhere": linkedin(link="https://cigna-careers.example/apply"),
    "whatsapp contact": linkedin(extra="Earn ₹5,000 daily from home. Message HR on WhatsApp 98123 45670"),
    "joining fee": naukri(extra="Pay a refundable registration fee of ₹999 to confirm your seat.<br>"),
    "private message": linkedin("Ravi via LinkedIn <messaging-digest-noreply@linkedin.com>"),
}


@pytest.mark.parametrize("name", FAKE_ALERTS)
def test_fake_job_alerts_get_no_trust(check, name):
    r = check.analyzer.analyze(FAKE_ALERTS[name])
    assert "official_notice" not in r and "job_alert" not in r and r["level"] != "safe", (r["level"], r["risk_score"])


def test_degrees_are_not_links_but_websites_are():
    assert find_urls("M.Tech @ NIT, B.Com, ASP.NET and Sr.Dev") == []
    assert find_urls("see evil.tech or m.tech/login") == ["evil.tech", "m.tech/login"]


def test_padding_is_no_trick_but_split_words_are():
    assert normalize_text("Hi \u034f \u00ad \u200c 1\u200c000 West").tricks == []
    assert normalize_text("Hindi क्\u200dष").tricks == []
    assert normalize_text("cl\u200bick here").tricks == ["hidden_characters"]
