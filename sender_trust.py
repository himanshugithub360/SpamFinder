"""Recognise genuine company emails, such as a real "payment problem" notice from Google Play.

A sender's address can be forged, so the address alone proves nothing. But when every link also goes to that same
company's own website, a forger would gain nothing. Only that combination is trusted, and never when the message
asks for something that works without a link: a code, a phone call, gift cards, a remote-control app or a file.
"""

from __future__ import annotations

import re
from dataclasses import replace
from urllib.parse import parse_qs, unquote, unquote_plus

from email_tools import ParsedEmail
from known_companies import JOB_BOARDS, RECEIPTS_FOR_OTHERS, SUPPORT_NUMBERS, known_company
from scam_signals import BRANDS, FREE_MAIL, LinkReport, Signal, analyze_url, brand_label, find_urls, is_official, registrable_domain
from text_normalize import split_url

# These companies' own emails can carry a stranger's text (invoices, shared files, messages), so they get no trust.
_CARRIES_STRANGERS_TEXT = {"paypal", "docusign", "dropbox", "facebook", "instagram", "whatsapp", "linkedin", "steam",
                           "gmail", "outlook"}
_STRANGER_SENDERS = re.compile(
    r"(?i)(^|[.@+_-])(drive|docs|sheets|slides|forms|calendar|comments|meetings?|groups|photos|sites|classroom|chat"
    r"|marketplace|invites?|shares?|sharing)([.@+_-]|$)")
# Known companies whose emails can carry a member's text and links: their adverts are recognised, but never "safe".
_MEMBERS_WRITE = {"Udemy"}
# LinkedIn's automatic emails (job alerts, suggestions, security). Private messages come from other addresses.
_LINKEDIN_AUTOMATIC = re.compile(
    r"(?i)^(jobalerts-noreply|jobs-noreply|jobs-listings|messages-noreply|updates-noreply|notifications-noreply"
    r"|invitations|security-noreply)@linkedin\.com$")
# A fake job inside a genuine alert still has to lead the reader away from the site, or ask for money.
_LEADS_AWAY = re.compile(
    r"(?i)\b(whats ?app|telegram|t\.me|wa\.me|gpay|phonepe|paytm|upi)\b"
    r"|\b(registration|joining|security|training|processing|application) (fees?|deposits?|charges?)\b")
_EMAIL = re.compile(r"(?i)[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
_ALERT_WORDS = re.compile(r"(?i)\b((apply|register|explore|join) now|unsubscribe|(recommended|picked|just) for you|newsletter)\b")
# Pages on official domains that anyone can make, or that forward to any address.
_OPEN_HOSTS = {"docs.google.com", "drive.google.com", "sites.google.com", "forms.google.com", "script.google.com",
               "groups.google.com", "calendar.google.com", "photos.google.com", "translate.google.com",
               "colab.research.google.com", "storage.cloud.google.com", "forms.office.com", "sway.office.com",
               "onedrive.live.com", "youtube.com", "www.youtube.com", "gmail.com", "adservice.google.com"}
# Pages that other people make on these sites; on GitHub only the listed pages are GitHub's own.
_OPEN_PATHS = {"Anthropic": re.compile(r"(?i)^/(public|share|artifacts?)(/|$)"),
               "OpenAI": re.compile(r"(?i)^/(share|g|gpts|canvas|s)(/|$)"),
               "GitHub": re.compile(r"(?i)^/(?!(settings|login|sessions?|password_reset|account|security|contact|support"
                                    r"|site|about|pricing|features)?(/|$))")}
# Footer icons: a link with no text, or only the network's name, to a profile or app-store page.
_FOOTER_HOSTS = {"x.com", "twitter.com", "facebook.com", "instagram.com", "linkedin.com", "youtube.com", "tiktok.com",
                 "threads.net", "apps.apple.com", "play.google.com"}
_FOOTER_TEXT = re.compile(r"(?i)^\W*(x|twitter|facebook|instagram|linkedin|youtube|tiktok|threads|app store|google play)?\W*$")
_FORWARDERS = re.compile(r"(?i)^/(url|amp|imgres|aclk|redirect|gp/redirect\.html)(/|$)")

# The only warnings that genuine account and billing notices also trigger. Any other warning blocks the trust.
WORDING_ONLY = {"urgency", "threat", "account_verify", "payment", "generic_greeting", "shouting", "brand_pressure"}
_CALL = re.compile(r"(?i)\b(call|dial|ring|helpline|toll[- ]?free|whats ?app|telegram)\b|कॉल|फोन कर")
_PHONE = re.compile(r"(?<![\w.])(?:\+?\(?\d(?:[\s().-]{0,2}\d){8,13}|1800[\s-]?\d{2}[\s-]?\d{2})(?!\w)")
# "Questions? Call ..." at the bottom is an ordinary support line. "Call now to cancel" is how phone scams work.
_SUPPORT_LINE = re.compile(r"(?i)\b(questions?|quer(y|ies)|help|support|customer (care|service)|toll[- ]?free|assistance)\b|टोल फ्री")
_CALL_DEMAND = re.compile(
    r"(?i)\b(cancel\w*|refunds?|disputes?|charged?|did(n['’]?t| not)|not you|wasn['’]?t you|unauthori\w+|unrecogni\w+|immediately"
    r"|urgent\w*|now|today|within|verify|unlock|suspend\w*|block\w*|fraud\w*|hacked|infected|expir\w+)\b|तुरंत|अभी")
# Alarm anywhere in the email makes an unknown "support" number a trap, however far apart the two are.
_ALARM = re.compile(r"(?i)\b(not you|wasn['’]?t you|unauthori\w+|did(n['’]?t| not) (make|authori\w+|recogni\w+|request|place)"
                    r"|immediately|refunds?|suspicious|hacked|infected)\b|तुरंत")
# "Pay Rs 500 to refund@ybl": money sent to a UPI ID.
_PAY_TO_UPI = re.compile(r"(?i)\b(pay|send|transfer|deposit)\b[^\n]{0,80}?[\w.-]+@[a-z]{2,}\b(?!\.\w)")
_RECEIPT = re.compile(
    r"(?i)\b(paid successfully|amount paid|(payment|recharge) (is |was |has been |went through )?(successful(ly)?|received|confirmed)"
    r"|payment of [^\n.]{0,20}[\d,.]+ (is |was |has been )?(successful|received)|receipt from|you (paid|sent a payment)"
    r"|received your [^\n.]{0,25}payment|thank(s| you) for your (payment|order|purchase)|order (is |has been )?confirmed)\b")
# A fake receipt frightens the reader into cancelling a charge, or names a product that phone scams like to use.
_SHIPPED = re.compile(
    r"(?i)\border\b[^\n]{0,40}\b(has been |is |was )?(shipped|dispatched|delivered|out for delivery|on (its|the) way)\b")
_ORDER_NUMBER = re.compile(r"(?i)\border (id|no\.?|number)?\s*[:#]?\s*[A-Z]{0,4}\d{3,}")
# Fake parcel messages always want something: a fee, an address or a new date.
_PARCEL_TRAP = re.compile(
    r"(?i)\b(fees?|customs|dut(y|ies)|charges?|pay|payable|unpaid|redeliver\w*|re-?schedul\w*|failed|unable|unsuccessful|on hold|held"
    r"|incomplete|incorrect|(confirm|update|verify) (your |the )?(delivery |shipping )?(address|details|information)|return to sender)\b")
_RECEIPT_TRAP = re.compile(
    r"(?i)\b(cancel\w*|disput\w+|refund\w*|renew\w*|charge(d|back)|fraud\w*|verify|verification|confirm your|update your|log ?in to (stop|avoid)"
    r"|suspend\w*|locked|blocked|expir\w+|not (made|recogni[sz]e|you)|norton|mcafee|geek squad|antivirus|bitcoin|btc|crypto\w*|usdt"
    r"|gift ?cards?|prize|winner|lottery|otp|pin|cvv|password|kyc|whats ?app|telegram)\b")
# "The password is your PAN number": how banks and brokers lock the PDF statement they send.
_PDF_PASSWORD = re.compile(r"(?i)\bpassword\b[^\n]{0,60}\b(pan|date of birth|dob|ddmmyyyy|customer id)\b")
_PAY_REQUEST = re.compile(r"(?i)\b(pay now|requests? (a )?payment|requested|payment link|due|overdue|kyc)\b")
# "Write to help@elsewhere.example": the reader's own address in "emailed to you@gmail.com" doesn't count.
# "Send us your Aadhaar number" asks for it. "Aadhaar authentication is mandatory to book" only mentions it.
_ASKS_DETAILS = re.compile(
    r"(?i)\b(send|share|repl(y|ies)|provide|submit|e-?mail|mail|forward|tell|give|fill|enter|text|whats ?app|call|upload|quote)\b[^.\n]{0,60}"
    r"\b(date of birth|maiden name|social security|ssn|aadhaa?r|pan (card|number)|passport|(bank|card|account) (account )?(details|number)"
    r"|routing number|sort code|iban|expiry date|national insurance)\b")
# What a link outside the company would need to be tempting: money, an account problem or a deadline.
_BAIT = re.compile(r"(?i)\b(refund\w*|claim|kyc|verif\w*|suspend\w*|block(ed)?|lock(ed)?|unlock|expir\w+|overdue|unpaid|penalt\w+|fine|prize|won"
                   r"|winner|password|log ?in|sign ?in|update your|confirm your|urgent\w*|immediately|within \d+"
                   r"|secur\w*|accounts?|devices?|pay|gift|free|offer\w*|deals?)\b")
_CHARGE = re.compile(r"(?i)\b(payments?|charged?|invoice|purchase|receipt|subscription|renew\w*|debited|amount|paid|bill\w*|membership|plan)\b")
# A partner's page on a shared site, linked in the company's genuine emails. Only the exact address counts.
_PARTNER_PAGES = {"IRCTC": {"creditcard-rblbank.my.site.com"}}
_WRITE_TO = re.compile(r"(?i)\b(write to|e-?mail us|mail us|contact( us)?|repl(y|ies) to|reach( us)?|send\w*( an?)? (e-?)?mail)\b[^.\n]{0,40}?"
                       r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
_REPLY = re.compile(r"(?i)\b(repl(y|ies|ying)|respond|write back|get back to)\b")
_NEVER = re.compile(r"(?i)\b(never|not|won'?t|don'?t|n't|n’t)\b[^.,;:!?\n]{0,25}$")
_IMAGES = {"png", "jpg", "jpeg", "gif", "webp"}  # logos; images in the text aren't readable either way
_FILE = re.compile(r"(?i)\b(attached|attachment|enclosed)\b")

# A company's own link trackers: only Google can make c.gle links. They hide the destination, and one copied from a
# genuine "shared with you" email could open a stranger's document, so an email about shared files gets no trust.
_TRACKERS = {"google": {"c.gle"}}
# Short links in the footer of PhonePe's own receipts (Facebook, Twitter, complaints). A short link can't be changed by
# anyone but the person who made it, so these exact addresses are safe; any other one is judged as usual.
_OWN_SHORT_LINKS = {"phonepe": {"bit.ly/2b5M9WB", "bit.ly/2beGhXP", "phon.pe/bbpsGrivencePhonePe"}}
# Amazon's click counter writes the real destination inside the link.
_AWS_CLICK = re.compile(r"(?i)^https://[\w-]+\.r\.[\w-]+\.awstrack\.me/L0/([^/]+)/")
_SHARED_FILE = re.compile(
    r"(?i)\bshared\b[^.\n]{0,40}\b(with you|files?|documents?|folders?|spreadsheets?|forms?)\b"
    r"|\b(open|view|review|sign|see|download|fill (in|out)) (the |this |your |a )?(shared |secure )?"
    r"(files?|documents?|docs?|folders?|spreadsheets?|forms?|pdf)\b|\bgoogle (docs?|drive|forms?|sheets?|sites?)\b")
# Advertising: at least two different kinds of these phrases...
_PROMO = [re.compile(p, re.I) for p in (
    r"\b(best|lowest|great|low|special) (prices?|fares?|deals?|rates?)\b", r"\b\d+ ?% (off|discount|cashback)",
    r"\b(from|starting at|just|only|under) ?(₹|rs\.?|inr|\$|€|£) ?\d", r"\b(discounts?|coupons?|promo(tion|tional)?s?)\b",
    r"\b(offers?|deals?|sale)\b|ऑफर|सेल", r"\b(limited[- ]time|today only|last chance|(ends|expires?) (tonight|today|soon|in \d+))\b",
    r"\b(shop|book|buy|order|explore|enrol+|join|register|apply|start|upgrade) now\b|अभी खरीदें", r"छूट|\bfree (trial|shipping|delivery|webinar)\b",
    r"\bfree for \d+ (days|weeks|months)\b|\b(limited|few) (seats|spots|places|stock)\b|\bseats are limited\b",
    r"\b(use|with) (the )?(code|coupon)\b|\bcashback\b|\breward points\b", r"\bup ?to \d+ ?%", r"\b(price (drop|alert)s?|tracked (route|flight|price)s?)\b",
    r"\b(unsubscribe|opt[- ]out|marketing emails?|newsletter)\b", r"\b(recommended|picked|just) for you\b")]
# ...and nothing about the reader's own account, money or orders.
_PERSONAL = re.compile(
    r"(?i)\b(passwords?|passcode|otp|security|verify|verification|suspend\w*|locked|unusual"
    r"|invoice|receipt|refund|payment|billing|past due|overdue|your (order|account|card|bank)|kyc|claim(?! (your |this |the )?(\d+ ?% )?(discount|offer|deal|coupon))|winner|won(?!['’]t)"
    r"|prize|gift ?cards?|bitcoin|crypto\w*|booking (id|confirm\w*)|pnr|e-?ticket|(account|card|bank) statement|shipped|dispatched"
    r"|out for delivery|appointment|interview)\b")
# Things that scams sell. An unknown sender's advert for these keeps its full warning.
_RISKY_GOODS = re.compile(
    r"(?i)\b(viagra|cialis|pharmacy|prescriptions?|pills|weight loss|casino|betting|gambl\w+|jackpot|lottery|loans?"
    r"|pre-?approved|processing fee|credit score|guaranteed|invest\w*|trading|forex|returns|profits?|earn (up to )?[₹$€£\d]"
    r"|earn money|work from home|whats ?app|telegram|upi|bank details|in advance|grants?|eligible|infected|virus|antivirus"
    r"|at risk|expired|government|replica|dating|singles|stock (tips?|market)|shares|intraday|sure[- ]?shot|multiply|\d+x every"
    r"|visas?(?! (card|credit|debit))|immigration|passport|ielts|parcel|customs|inheritance|cure)\b")
_SALES_PRESSURE = {"urgency", "generic_greeting", "shouting", "brand_pressure"}

# SendClean, used by Flipkart, writes the real address with every character moved up by one ("iuuq" is "http").
_SENDCLEAN = re.compile(r"(?i)^https://[\w-]+\.sendclean\.net/c/\?")
# Mailing services whose click links hide the destination. Anyone can open an account there.
_MAIL_SERVICE = re.compile(r"(?i)^https?://[\w.-]+\.(ct\.sendgrid\.net|awstrack\.me|sendclean\.net|list-manage\.com)/")

# A sign-in or security request must show where its link goes; Google's own alerts link to accounts.google.com.
_ACCOUNT_ACTION = re.compile(
    r"(?i)\b(sign|log)[- ]?in (to|now|and|here|again)\b|\b(verify|confirm|secure|recover|unlock|restore) (your |the |this )?"
    r"(google )?(account|identity|password)\b|\bsecurity alert\b|\bnew (trusted )?(device|sign-?in|log-?in)\b"
    r"|\b(reset|change) your password\b")


def _promo_words(text: str) -> int:
    return sum(bool(p.search(text)) for p in _PROMO)


def _company(host: str) -> str | None:
    """The company a host belongs to: a key of BRANDS, or a name from known_companies.py."""
    known = known_company(host)
    if known == "Government of India":  # not "Income Tax", which also covers gov.in
        return known
    return next((b for b in BRANDS if is_official(host, b)), None) or known


def _belongs(host: str, company: str) -> bool:
    return is_official(host, company) if company in BRANDS else known_company(host) == company


def _footer_icon(link: LinkReport, shown: dict[str, str]) -> bool:
    host = (split_url(link.url).hostname or "").lower().removeprefix("www.")
    text = shown.get(link.url.lower())
    return host in _FOOTER_HOSTS and link.level == "safe" and text is not None and bool(_FOOTER_TEXT.match(text))


def _gmail_map(link: LinkReport, text: str) -> bool:
    """Gmail turns a street address, such as the one in a footer, into a Google Maps search for that same address."""
    # In "Panjang Road, #03" the # may arrive unescaped and would hide the rest of the link.
    parts = split_url(re.sub(r"#(?=[^/#?&=]*\?entry=gmail&source=g$)", "%23", link.url))
    if link.level != "safe" or parts.scheme.lower() != "https" or parts.netloc.lower() != "www.google.com" \
            or not parts.path.startswith("/maps/search/"):
        return False
    query = parse_qs(parts.query)
    if set(query) != {"entry", "source"} or query["entry"] != ["gmail"] or query["source"] != ["g"]:
        return False
    searched = set(re.findall(r"\w+", unquote_plus(parts.path.removeprefix("/maps/search/")).lower()))
    return bool(searched) and searched <= set(re.findall(r"\w+", text.lower()))


def _where(link: LinkReport) -> str:
    """The website and the first part of the path, enough to tell which link is meant."""
    parts = split_url(link.url if "://" in link.url else "https://" + link.url)
    first = (parts.path or "").strip("/").split("/")[0]
    return f"{link.domain}/{first[:20]}" if first else link.domain


def _own_page(link: LinkReport, brand: str) -> bool:
    """True for a page that only the company itself controls."""
    if link.level != "safe":
        return False
    # Plain text such as "support.claude.com" has no https:// in front.
    parts = split_url(link.url if "://" in link.url else "https://" + link.url)
    host = (parts.hostname or "").lower()
    if brand in _OPEN_PATHS and host not in ("docs.github.com", "support.github.com") \
            and _OPEN_PATHS[brand].match(parts.path or "/"):
        return False
    if not _belongs(host, brand) or host in _OPEN_HOSTS or _FORWARDERS.match(parts.path or ""):
        return False
    # An address hidden inside the link (…?continue=https://evil.example) must be the company's too.
    rest = unquote(unquote(f"{parts.path}?{parts.query}#{parts.fragment}"))
    for m in re.finditer(r"(?i)(?:https?:)?//+([^/?#&\s]+)", rest):
        if not _belongs(m.group(1).rsplit("@", 1)[-1].split(":")[0].lower(), brand):
            return False
    return True


def _other_company(link: LinkReport, brand: str) -> bool:
    """True for a page of another known company, such as the bank behind IRCTC's credit card."""
    host = (split_url(link.url if "://" in link.url else "https://" + link.url).hostname or "").lower()
    if link.level == "safe" and host in _PARTNER_PAGES.get(brand, ()):
        return True
    other = _company(host)
    if other is None or other in _CARRIES_STRANGERS_TEXT or other in _MEMBERS_WRITE or other in RECEIPTS_FOR_OTHERS:
        return False
    return other not in ("google", "microsoft") and _own_page(link, other)


def _asks_for_details(text: str) -> bool:
    return any(not _NEVER.search(text[max(0, m.start() - 30):m.start()]) for m in _ASKS_DETAILS.finditer(text))


def _tracker(link: LinkReport, brand: str) -> bool:
    if re.sub(r"^https?://", "", link.url) in _OWN_SHORT_LINKS.get(brand, ()):
        return link.level == "safe"
    parts = split_url(link.url)
    return link.level == "safe" and parts.scheme.lower() == "https" and parts.netloc.lower() in _TRACKERS.get(brand, ())


def real_links(mail: ParsedEmail | None, links: list[LinkReport]) -> list[LinkReport]:
    """The links judged by where they really go: Amazon's click counter, and a company's own known short links."""
    own = _OWN_SHORT_LINKS.get(_company(mail.from_domain) or "", ()) if mail and mail.from_domain else ()
    out = []
    for lk in links:
        counted = _AWS_CLICK.match(lk.url)
        if counted:
            target = unquote(counted.group(1))
            if target.lower().startswith(("http://", "https://")):
                lk = analyze_url(target, shown_as=lk.shown_as)
        elif _SENDCLEAN.match(lk.url):
            query = parse_qs(split_url(lk.url).query)
            target = "".join(chr(ord(c) - 1) for c in query.get("u", [""])[0] if ord(c) > 32)
            if query.get("e") == ["s1"] and target.lower().startswith(("http://", "https://")):
                lk = analyze_url(target, shown_as=lk.shown_as)
        elif re.sub(r"^https?://", "", lk.url) in own:
            lk = replace(lk, level="safe", score=0.0, reasons=[])
        out.append(lk)
    return out


def payment_receipt(mail: ParsedEmail | None, text: str, links: list[LinkReport], signals: list[Signal],
                    brands: list[str]) -> Signal | None:
    """A receipt from a business we don't know, which asks for nothing: "be careful", not a scam.

    Fake receipts want something: a call, a "cancel" click, a payment or a password. Any of those stops this.
    """
    domain = mail.from_domain if mail else ""
    if not domain or domain in FREE_MAIL or _company(domain):
        return None
    shipped = bool(_SHIPPED.search(text) and _ORDER_NUMBER.search(text) and not _PARCEL_TRAP.search(text))
    if not shipped and (not _RECEIPT.search(text) or _PARCEL_TRAP.search(text) and re.search(r"(?i)\b(parcel|package|courier)\b", text)):
        return None
    if any(s.weight > 0 and s.id not in {"generic_greeting", "payment", "risky_link"} for s in signals):
        return None
    if {a.extension for a in mail.attachments} - _IMAGES - {"pdf"} or set(brands) - {"phonepe", "paytm", "google", "gmail"}:
        return None
    if any(p.search(text) for p in (_PAY_REQUEST, _PAY_TO_UPI, _RECEIPT_TRAP, _ALARM, _REPLY)) or _call_request(text):
        return None
    home = registrable_domain(domain)
    if any(registrable_domain(m.groups()[-1].lower()) != home for m in _WRITE_TO.finditer(text)):
        return None
    shown = {(href or "").lower(): (label or "") for href, label in mail.html_links}
    for lk in links:
        host = (split_url(lk.url if "://" in lk.url else "https://" + lk.url).hostname or "").lower()
        # "login" in the address is normal for the shop's own site; any other warning is not.
        own = registrable_domain(host) == home and all(r.startswith("Address contains") for r in lk.reasons)
        if not own and not _footer_icon(lk, shown):
            return None
    if len(find_urls(text)) >= 25:
        return None
    return Signal("payment_receipt", "Looks like an ordinary receipt or order update",
                  f"It asks for nothing, and any links stay on the sender's own website ({home}).", -0.2, "good",
                  [mail.from_address])


def plain_advert(mail: ParsedEmail | None, text: str, signals: list[Signal]) -> bool:
    """An advert by email from a sender we don't know, with no warning signs: spam, but nothing points to a scam."""
    return bool(mail and mail.from_domain and mail.from_domain not in FREE_MAIL and not mail.attachments
                and not any(s.weight > 0 and s.id not in _SALES_PRESSURE for s in signals)
                and not _PERSONAL.search(text) and not _RISKY_GOODS.search(text)
                and not _call_request(text) and _promo_words(text) >= 2)


def company_promotion(mail: ParsedEmail | None, text: str, links: list[LinkReport],
                      signals: list[Signal]) -> Signal | None:
    """A "good" signal when the email is a known company's own advertising: unwanted perhaps, but not a scam."""
    domain = mail.from_domain if mail else ""
    if not domain or domain in FREE_MAIL or _STRANGER_SENDERS.search(mail.from_address) or mail.attachments:
        return None
    brand = _company(domain)
    if brand is None or brand == "GitHub" or brand in RECEIPTS_FOR_OTHERS \
            or any(is_official(domain, b) for b in _CARRIES_STRANGERS_TEXT - {"gmail", "outlook"}):
        return None
    if any(s.weight > 0 and s.id not in _SALES_PRESSURE for s in signals):
        return None
    # "Apply now" and "recommended for you" are normal in a job alert, so they don't make it an advert.
    if _PERSONAL.search(text) or _call_request(text, brand) == "ask" \
            or _promo_words(_ALERT_WORDS.sub(" ", text) if brand in JOB_BOARDS else text) < (1 if brand in JOB_BOARDS else 2):
        return None
    links = [lk for lk in links if not _sentence_break(lk)]
    if not links or len(find_urls(text)) >= 25:
        return None
    shown = {(href or "").lower(): (label or "") for href, label in mail.html_links}

    company = [_own_page(lk, brand) or _tracker(lk, brand) for lk in links]
    if not any(company) or not all(ok or _footer_icon(lk, shown) or _gmail_map(lk, text)
                                   for ok, lk in zip(company, links)):
        return None
    name = brand_label(brand) if brand in BRANDS else brand
    return Signal("company_promotion", f"Advertising from {name}",
                  f"Sent from {mail.from_address}, and the links go through {name}'s own website.", -0.2, "good",
                  [mail.from_address])


def is_job_alert(mail: ParsedEmail, text: str) -> bool:
    """True for a job site's email about jobs. Call it only for an email that official_notice() trusts."""
    return _company(mail.from_domain) in JOB_BOARDS and bool(re.search(r"(?i)\b(jobs?|hiring|internships?|vacanc(y|ies))\b", text))


def _call_request(text: str, brand: str | None = None) -> str | None:
    """How the text uses a phone number: "ask" (call us now), "support" (an ordinary support line) or None.

    The company's own published numbers and "we will never call you" don't count.
    """
    found = None
    for m in _CALL.finditer(text):
        if _NEVER.search(text[max(0, m.start() - 30):m.start()]):
            continue
        around = text[max(0, m.start() - 120):m.end() + 120]
        numbers = {re.sub(r"\D", "", p.group(0)) for p in _PHONE.finditer(around)} - SUPPORT_NUMBERS.get(brand, set())
        if not numbers:
            continue
        if _CALL_DEMAND.search(around) or not _SUPPORT_LINE.search(around):
            return "ask"
        found = "support"
    return found


def _sentence_break(link: LinkReport) -> bool:
    """ "…your account.If" and "…Windows.In" look like web addresses when a space is missing."""
    return bool(re.fullmatch(r"[A-Za-z]+\.[A-Z][a-z]", link.url))


def official_notice(mail: ParsedEmail | None, text: str, links: list[LinkReport],
                    signals: list[Signal]) -> tuple[Signal | None, str | None]:
    """(good signal, None) when the email is safe to treat as the company's own notice.

    (an "official_mostly" signal, advice) when it is safe too, but with one everyday detail to check, such as a PDF.
    (an "official_partly" signal, advice) when a detail can't be confirmed that fakes also use: "be careful", not a scam.
    (None, reason) when the address is a known company's but something else stops that, and (None, None) otherwise.
    """
    domain = mail.from_domain if mail else ""
    if not domain or domain in FREE_MAIL or _STRANGER_SENDERS.search(mail.from_address):
        return None, None
    brand = _company(domain)
    if brand == "GitHub" and mail.from_address != "noreply@github.com":  # the others carry people's comments
        return None, None
    automatic = bool(_LINKEDIN_AUTOMATIC.match(mail.from_address))
    if brand is None or not automatic and brand not in RECEIPTS_FOR_OTHERS \
            and any(is_official(domain, b) for b in _CARRIES_STRANGERS_TEXT - {"gmail", "outlook"}):
        return None, None
    if brand in _MEMBERS_WRITE:
        return None, None
    files = {a.extension for a in mail.attachments} - _IMAGES
    allowed = set(WORDING_ONLY)
    if files == {"pdf"} and _PDF_PASSWORD.search(text):
        for s in signals:  # only the password of the PDF, not a code or a card number
            if s.id in ("credentials", "personal_info") and all(re.search(r"(?i)password|\bpan\b", e) for e in s.evidence):
                allowed.add(s.id)
    if not _asks_for_details(text):
        allowed.add("personal_info")
    if links and all(_own_page(lk, brand) for lk in links) and not _call_request(text, brand):
        allowed |= {"prize", "too_good"}  # a real shop's contest, with nowhere to go but the shop itself
    if any(s.weight > 0 and s.id not in allowed for s in signals):
        return None, None  # the warnings themselves say why
    name = brand_label(brand) if brand in BRANDS else brand

    def blocked(why: str) -> tuple[None, str]:
        return None, f"The address is {name}'s, but {why}. Check in {name}'s own app or website."

    unsure = []  # everyday details that a scammer could also use
    careful = brand in RECEIPTS_FOR_OTHERS  # one of them is a real worry, so "be careful"
    if files - {"pdf"} or (not files and _FILE.search(text)):
        return blocked("the email has or mentions an attachment")
    if files:
        unsure.append(f"Open the PDF only if you were expecting it. You can also find it in {name}'s own app or website.")
    call = _call_request(text, brand)
    if call == "ask" or (call and (brand in RECEIPTS_FOR_OTHERS or _ALARM.search(text))):
        return blocked("it asks you to call a phone number")
    if call:
        # A made-up charge, or a name that scammers often borrow, with a phone number: how phone scams start.
        careful = careful or brand in BRANDS or bool(_CHARGE.search(text))
        unsure.append(f"We couldn't confirm the phone number. If you need help, use the number on {name}'s own website.")
    if _PAY_TO_UPI.search(text) or (not links and any(s.id == "payment" for s in signals)):
        return blocked("it asks you to send money")
    writes_to = [m.groups()[-1].lower() for m in _WRITE_TO.finditer(text)]
    if any(d in FREE_MAIL if brand in RECEIPTS_FOR_OTHERS else not _belongs(d, brand) for d in writes_to):
        return blocked("it asks you to write to an address outside the company")
    if brand in RECEIPTS_FOR_OTHERS:
        if not _RECEIPT.search(text) or _PAY_REQUEST.search(text):
            return blocked("it was sent for another business, which could be anyone")
        unsure.append(f"{name} sends receipts for other businesses. If you don't recognise this payment, report it to {name}.")
    if brand in JOB_BOARDS and (_LEADS_AWAY.search(text) or any(not _belongs(d.lower(), brand)
                                                                for d in _EMAIL.findall(text))):
        return blocked("the text asks for a fee or gives contact details outside the site, as fake jobs do")
    shown: dict[str, str] = {}
    for href, label in mail.html_links:  # the same address used twice: keep any real text
        shown[(href or "").lower()] = (shown.get((href or "").lower(), "") + " " + (label or "")).strip()
    links = [lk for lk in links if not _sentence_break(lk)]
    tracked = [_tracker(lk, brand) for lk in links]
    if any(tracked) and _SHARED_FILE.search(text):
        return blocked("it points to a shared file, which could be anyone's")
    if any(tracked) and _ACCOUNT_ACTION.search(text):
        return blocked("it asks you to sign in or secure your account through a link that hides where it goes")
    own = [_own_page(lk, brand) or via for lk, via in zip(links, tracked)]
    if not links and _REPLY.search(re.sub(r"(?i)\b(do not|don['’]?t|please do not|cannot) (reply|respond)", " ", text)):
        return blocked("it asks for a reply, which could go to someone else")
    # An ordinary update sent through a mailing service: the links hide where they go, but nothing else is wrong.
    hidden = [lk for lk, is_own in zip(links, own) if not is_own and lk.level == "safe" and _MAIL_SERVICE.match(lk.url)]
    if hidden and not any(s.weight > 0 for s in signals) and not any(
            p.search(text) for p in (_ACCOUNT_ACTION, _SHARED_FILE, _RECEIPT_TRAP, _PARCEL_TRAP, _PAY_REQUEST, _ALARM)):
        unsure.append(f"The links go through a mailing service that hides where they lead. Open {name}'s own app or website instead.")
        own = [is_own or lk in hidden for lk, is_own in zip(links, own)]
    if links and not any(own):
        return blocked("no link goes to its own website")
    for lk, is_own in zip(links, own):
        # A receipt links to the shop that was paid as well.
        shop = brand in RECEIPTS_FOR_OTHERS and lk.level == "safe" and lk.url.lower().startswith("https://") \
            and (split_url(lk.url).hostname or "").lower() not in _OPEN_HOSTS and not _RECEIPT_TRAP.search(text)
        if is_own or shop or _footer_icon(lk, shown) or _gmail_map(lk, text) or _other_company(lk, brand):
            continue
        host = (split_url(lk.url if "://" in lk.url else "https://" + lk.url).hostname or "").lower()
        imitates = re.sub(r"\W", "", name.lower()) in re.sub(r"\W", "", host)
        if lk.level == "safe" and _company(host) is None and not imitates and brand not in JOB_BOARDS \
                and brand not in RECEIPTS_FOR_OTHERS and not _BAIT.search(text) and not _CHARGE.search(text) \
                and not any(s.weight > 0 and s.id != "generic_greeting" for s in signals):
            careful = True
            unsure.insert(0, f"One link goes to {_where(lk)}, which isn't {name}'s own website. Open it only if you expected it.")
        else:
            return blocked(f"it also points to {_where(lk)}, which could be anyone's page")
    if len(find_urls(text)) >= 25:  # find_urls stops there, so some were not checked
        return blocked("it has too many links to check them all")
    where = "it has no links" if not links else "its links go through a mailing service" if hidden else f"all links go to {name}'s own website" \
        + ("" if all(own) else ", apart from links to partners, social networks, app stores or maps")
    title = f"The address {'and links belong' if links else 'belongs'} to {name}"
    detail = f"Sent from {mail.from_address}, and {where}."
    if unsure:
        return Signal("official_partly" if careful else "official_mostly", title, detail, -0.2, "good", [mail.from_address]), unsure[0]
    return Signal("official_notice", title, detail, -0.4, "good", [mail.from_address]), None
