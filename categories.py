"""What kind of message is this? One plain category for every message, next to the safety verdict.

    categorize(mail, text, "safe")  ->  {"id": "travel", "label": "Tickets & travel", "about": "..."}

The verdict decides first: a scam is always "Scam", whatever it pretends to be. Only then do the words decide.
"""

from __future__ import annotations

import re

from email_tools import ParsedEmail
from known_companies import JOB_BOARDS
from scam_signals import FREE_MAIL

CATEGORIES: dict[str, tuple[str, str]] = {
    "scam": ("Scam", "Tries to trick you into giving away money or personal details."),
    "spam": ("Spam", "Unwanted or suspicious bulk email."),
    "suspicious": ("Suspicious", "Something here doesn't add up. Check before you act on it."),
    "security": ("Account & security", "A code, sign-in notice or change to one of your accounts."),
    "delivery": ("Order & delivery", "An update about something you ordered."),
    "travel": ("Tickets & travel", "A ticket, booking, cancellation or trip update."),
    "payment": ("Payments & bills", "A receipt, bill, refund or subscription notice."),
    "bank": ("Banking & investments", "A statement or alert about your bank, card or investments."),
    "jobs": ("Jobs", "Job openings, applications or interviews."),
    "social": ("Social", "Activity from a social network."),
    "government": ("Government", "A notice from a government office."),
    "learning": ("Learning & events", "A course, class, webinar or event."),
    "newsletter": ("Newsletter", "News and articles you may have signed up for."),
    "promotional": ("Promotional", "Advertising and offers."),
    "official": ("Official notice", "An automatic email from a real company."),
    "personal": ("Personal", "An ordinary message from a person."),
    "other": ("General", "No particular kind of message."),
}


def _rx(*parts: str) -> re.Pattern:
    return re.compile("|".join(parts), re.I)


# (category, words). A match in the subject counts three times. On a tie, the first one listed wins.
_WORDS: list[tuple[str, re.Pattern]] = [
    ("security", _rx(
        r"\b(otp|one[- ]time (password|passcode|code)|(verification|security|authentication|login|sign-?in) code)\b",
        r"\b(new|unusual|suspicious) (device|sign-?in|log-?in|activity)\b|\bsecurity alert\b",
        r"\b((reset|change|forgot|recover)\w*) (your )?password\b|\bpassword (reset|recovery|was changed|changed)\b",
        r"\b(verify|confirm) your (email|account|identity)\b|\btwo[- ]?(step|factor)\b", r"\bis your [^\n]{0,30}code\b")),
    ("travel", _rx(
        r"\b(pnr|e-?ticket|boarding pass|itinerary|web check-?in|tatkal)\b",
        r"\b(train|flight|bus|hotel|trip|cab|railway?) (no\b|number|ticket|booking|reservation|status|details)",
        r"\b(ticket|booking|reservation)s? (has been |is |was |are )?(cancel\w*|confirm\w*)|\b(cancel|book)\w* (your )?(e-?)?tickets?\b",
        r"\b(your|upcoming) (trip|journey|flight|stay)\b|\b(date of journey|departure|check-?in date)\b")),
    ("delivery", _rx(
        r"\b(shipped|dispatched|out for delivery|delivered|shipment|courier|tracking (id|number|link)|track (your |the )?(\w+ )?"
        r"(order|package|parcel|shipment))\b", r"\b(your |the )?(order|package|parcel) (#|no\b|id\b|number|is|has|was|from|confirm\w*|placed)",
        r"\b(delivery (by|address|date|partner)|order (summary|details)|return (request|pickup))\b")),
    ("bank", _rx(
        r"\b(account|card|bank|holding|demat|contract|funds?) (statement|note|balance)\b|\be-?statement\b",
        r"\b(debited|credited|net ?banking|a/c|minimum (amount )?due|credit limit|available balance|total amount due)\b",
        r"\b(demat|mutual funds?|sip|portfolio|securities|stock ?broker|ledger|dividend|shares?holder|nav)\b")),
    ("payment", _rx(
        r"\b(receipt|invoice|refund\w*|billing|bill|recharge|subscription|membership|auto-?pay|renew(s|al|ed)?)\b",
        r"\b(payment|paid|amount due|due date|transaction id|you (paid|sent)|charged)\b")),
    ("jobs", _rx(
        r"\b(jobs?|hiring|internships?|vacanc(y|ies)|recruit\w*|job alert|your application|interview (invite|invitation|scheduled|call)"
        r"|shortlisted|openings?)\b")),
    ("social", _rx(
        r"\b(friend request|followers?|following you|tagged you|mentioned you|connection request|want(s)? to connect|new connection"
        r"|(commented|reacted|replied) (on|to)|people you may know|you may know|memories)\b")),
    ("learning", _rx(
        r"\b(webinar|workshop|courses?|lessons?|lectures?|enrol\w*|certificate|hackathon|conference|meetup|bootcamp|assignment|exam"
        r"|you'?re invited|semester|class(es|room)?)\b")),
    ("newsletter", _rx(r"\b(newsletter|weekly digest|daily digest|digest|this week in|top stories|issue #?\d+|weekly roundup)\b")),
    ("promotional", _rx(
        r"\b(\d+ ?% (off|discount|cashback)|discounts?|coupons?|promo\w*|offers?|deals?|sale|cashback|reward points|free (trial|shipping|delivery))\b",
        r"\b(shop|buy|book|order|explore|apply|upgrade|start) now\b|\blimited[- ]time\b|\b(don'?t|do not) (miss|forget to order)\b"
        r"|\b(best|lowest|special) (prices?|fares?)\b", r"ऑफर|सेल|छूट")),
]
# What a company's emails are usually about, used only when the words don't decide.
_USUAL = {
    "travel": {"IRCTC", "MakeMyTrip", "IndiGo", "Ola", "uber", "Uber", "Expedia", "Air India", "redBus", "ixigo", "Goibibo", "Cleartrip"},
    "delivery": {"Delhivery", "Blue Dart", "Ekart", "DTDC", "XpressBees", "Ecom Express", "Shiprocket", "dhl", "fedex", "ups", "usps",
                 "royalmail", "indiapost"},
    "bank": {"CDSL", "NSDL", "NSE", "BSE", "SEBI", "Zerodha", "Groww", "Upstox", "Angel One", "sbi", "hdfc", "icici", "axis", "kotak"},
    "payment": {"Razorpay", "Stripe", "Cashfree", "PayU", "BillDesk", "Paddle", "paypal", "phonepe", "paytm"},
    "social": {"facebook", "instagram", "whatsapp", "linkedin", "Snapchat"},
}
# Words in the small print that say nothing about what the email is for.
_SMALL_PRINT = re.compile(
    r"(?i)[^.\n]*\b(unsubscribe|privacy policy|terms (of|and|&)|all rights reserved|do not reply|don'?t share|never share|scam advisory)\b[^.\n]*")
_ADVERT_SENDER = re.compile(r"(?i)^[^@]*\b(offers?|promo\w*|deals?|marketing|ecatering|sales?|store-news)\b")
_UNSUBSCRIBE = re.compile(r"(?i)\bunsubscribe\b|\bview (this (email|message) )?in (your )?browser\b")


def category(cid: str) -> dict:
    label, about = CATEGORIES[cid]
    return {"id": cid, "label": label, "about": about}


def categorize(mail: ParsedEmail | None, text: str, level: str, *, company: str | None = None, promotion: bool = False,
               job_alert: bool = False, warned: bool = False) -> dict:
    """The category of a message. `company` is the known company whose address it came from, `warned` = has red flags."""
    if promotion:
        return category("promotional")
    if level == "danger":
        return category("scam")
    if level == "spam":
        return category("spam")
    if level == "caution" and warned:
        return category("suspicious")
    if job_alert:
        return category("jobs")

    subject = mail.subject if mail else ""
    body = _SMALL_PRINT.sub(" ", text)
    scores = {}
    for cid, pattern in _WORDS:
        in_subject = bool(pattern.search(subject))
        hits = {m.group(0).lower() for m in pattern.finditer(body)}
        if hits:
            scores[cid] = min(len(hits), 4) + 3 * in_subject
    if company in JOB_BOARDS and "jobs" in scores:
        scores["jobs"] += 2
    for cid, names in _USUAL.items():
        if company in names:
            scores[cid] = scores.get(cid, 0) + 1.5
    if "promotional" in scores:
        scores["promotional"] += 1.5 * bool(_UNSUBSCRIBE.search(text)) + 3 * bool(mail and _ADVERT_SENDER.search(mail.from_address))
    domain = mail.from_domain if mail else ""
    from_person = domain in FREE_MAIL
    best = max(scores, key=scores.get) if scores else None
    # One stray word ("bill", "class") in a note from a person doesn't make it a bill. "Your OTP is" is clear enough.
    if best and scores[best] >= (1 if best == "security" else 3 if from_person else 2 if not mail else 1):
        return category(best)
    if company == "Government of India":
        return category("government")
    if company:
        return category("official")
    if from_person:
        return category("personal")
    if mail and _UNSUBSCRIBE.search(text):
        return category("newsletter")
    return category("other")
