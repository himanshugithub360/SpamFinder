"""Well-known companies and the domains only they control. Used to recognise their genuine emails (sender_trust.py).

Kept apart from BRANDS in scam_signals.py: those names are also searched for in messages, and names such as "Claude"
or "Target" are ordinary words. Left out on purpose:
* services whose emails carry text written by strangers (Slack, Zoom, Booking.com, Discord, Canva, ...)
* domains where anyone can publish a page (github.io, vercel.app, onrender.com, ...)
"""

from __future__ import annotations

KNOWN_COMPANIES: dict[str, tuple[str, ...]] = {
    # software and AI
    "Anthropic": ("anthropic.com", "claude.ai", "claude.com"), "OpenAI": ("openai.com", "chatgpt.com"),
    "GitHub": ("github.com",), "Render": ("render.com",), "Vercel": ("vercel.com",), "Netlify": ("netlify.com",),
    "Cloudflare": ("cloudflare.com",), "DigitalOcean": ("digitalocean.com",), "MongoDB": ("mongodb.com",),
    "Supabase": ("supabase.com",), "Namecheap": ("namecheap.com",), "GoDaddy": ("godaddy.com",),
    "Hostinger": ("hostinger.com",), "Mozilla": ("mozilla.org", "firefox.com"), "NVIDIA": ("nvidia.com",),
    "Samsung": ("samsung.com",), "Dell": ("dell.com",), "HP": ("hp.com",), "Lenovo": ("lenovo.com",),
    "Grammarly": ("grammarly.com",), "Bitwarden": ("bitwarden.com",), "LastPass": ("lastpass.com",),
    "ElevenLabs": ("elevenlabs.io",), "Duolingo": ("duolingo.com",), "Coursera": ("coursera.org",),
    "Udemy": ("udemy.com", "udemymail.com"), "Adobe": ("adobe.com",), "Snapchat": ("snapchat.com",),
    # job sites (see JOB_BOARDS)
    "Naukri": ("naukri.com", "ambitionbox.com"), "foundit": ("foundit.in",), "Indeed": ("indeed.com",),
    "Glassdoor": ("glassdoor.com", "glassdoor.co.in"), "Internshala": ("internshala.com",),
    "Wellfound": ("wellfound.com", "angel.co"),
    # sends receipts for other businesses (see RECEIPTS_FOR_OTHERS)
    "Razorpay": ("razorpay.com",), "Stripe": ("stripe.com",), "Cashfree": ("cashfree.com",), "PayU": ("payu.in",),
    "BillDesk": ("billdesk.com",), "Paddle": ("paddle.com",),
    # games and video
    "PlayStation": ("playstation.com", "sony.com"), "Nintendo": ("nintendo.com",), "Epic Games": ("epicgames.com",),
    "EA": ("ea.com",), "Riot Games": ("riotgames.com",), "Disney+": ("disneyplus.com",),
    "JioHotstar": ("hotstar.com", "jiohotstar.com"),
    # India: shopping, travel, telecom, money
    "Swiggy": ("swiggy.in", "swiggy.com"), "Zomato": ("zomato.com",), "BigBasket": ("bigbasket.com",),
    "Blinkit": ("blinkit.com",), "Myntra": ("myntra.com",), "Meesho": ("meesho.com",), "Nykaa": ("nykaa.com",),
    "AJIO": ("ajio.com",), "Jio": ("jio.com",), "Airtel": ("airtel.in", "airtel.com"), "Vi": ("myvi.in",),
    "IRCTC": ("irctc.co.in",), "MakeMyTrip": ("makemytrip.com",), "IndiGo": ("goindigo.in",), "Ola": ("olacabs.com",),
    "Delhivery": ("delhivery.com",), "Blue Dart": ("bluedart.com",), "Ekart": ("ekartlogistics.com",),
    "DTDC": ("dtdc.com", "dtdc.in"), "XpressBees": ("xpressbees.com",), "Ecom Express": ("ecomexpress.in",),
    "Shiprocket": ("shiprocket.in",),
    "Air India": ("airindia.com",), "SpiceJet": ("spicejet.com",), "Akasa Air": ("akasaair.com",), "redBus": ("redbus.in", "redbus.com"),
    "ixigo": ("ixigo.com",), "Goibibo": ("goibibo.com",), "Cleartrip": ("cleartrip.com",), "EaseMyTrip": ("easemytrip.com",),
    "BookMyShow": ("bookmyshow.com",), "Croma": ("croma.com",), "Reliance Digital": ("reliancedigital.in",),
    "Tata CLiQ": ("tatacliq.com",), "Tata 1mg": ("1mg.com",), "PharmEasy": ("pharmeasy.in",), "Lenskart": ("lenskart.com",),
    "FirstCry": ("firstcry.com",), "BSNL": ("bsnl.co.in",), "Policybazaar": ("policybazaar.com",),
    "NSE": ("nseindia.com", "nse.co.in"), "BSE": ("bseindia.com",), "NSDL": ("nsdl.com", "nsdl.co.in"),
    "SMART ODR": ("smartodr.in",), "RBI": ("rbi.org.in",),
    "NPCI": ("npci.org.in",), "LIC": ("licindia.in",), "CRED": ("cred.club",), "Groww": ("groww.in",),
    "Zerodha": ("zerodha.com",), "CDSL": ("cdslindia.co.in", "cdslindia.com"),
    # the last one is the file store that its own statements link to
    "Angel One": ("angelone.in", "angelbroking.com", "absite-mumbai.s3.ap-south-1.amazonaws.com"),
    "Upstox": ("upstox.com",), "Punjab National Bank": ("pnbindia.in",),
    "Bank of Baroda": ("bankofbaroda.in", "bankofbaroda.com"), "Canara Bank": ("canarabank.com",),
    "Union Bank of India": ("unionbankofindia.co.in",), "IndusInd Bank": ("indusind.com",),
    "Yes Bank": ("yesbank.in",), "IDFC FIRST Bank": ("idfcfirstbank.com",), "Federal Bank": ("federalbank.co.in",),
    # sister companies whose names contain a bank's or shop's name, which would otherwise look like imitations
    "SBI Card": ("sbicard.com",), "SBI Life": ("sbilife.co.in",), "SBI General": ("sbigeneral.in",),
    "SBI Mutual Fund": ("sbimf.com",), "HDFC Life": ("hdfclife.com",), "HDFC ERGO": ("hdfcergo.com",),
    "HDFC Mutual Fund": ("hdfcfund.com",), "HDFC Securities": ("hdfcsec.com", "hdfcsky.com"),
    "ICICI Lombard": ("icicilombard.com",), "ICICI Direct": ("icicidirect.com",),
    "ICICI Prudential": ("iciciprulife.com", "icicipruamc.com"), "Axis Direct": ("axisdirect.in",),
    "Axis Mutual Fund": ("axismf.com",), "Kotak Securities": ("kotaksecurities.com",), "Kotak Life": ("kotaklife.com",),
    "Kotak Mutual Fund": ("kotakmf.com",), "Paytm Payments Bank": ("paytmbank.com",), "Paytm Money": ("paytmmoney.com",),
    "Amazon Pay": ("amazonpay.in",), "Amazon Jobs": ("amazon.jobs",),
    # elsewhere: money, shopping, travel
    "American Express": ("americanexpress.com", "aexp.com"), "Visa": ("visa.com",), "Mastercard": ("mastercard.com",),
    "Capital One": ("capitalone.com",), "Revolut": ("revolut.com",), "Monzo": ("monzo.com",),
    "NatWest": ("natwest.com",), "Lloyds Bank": ("lloydsbank.co.uk", "lloydsbank.com"),
    "Santander": ("santander.co.uk", "santander.com"), "Walmart": ("walmart.com",), "Target": ("target.com",),
    "IKEA": ("ikea.com",), "Uber": ("uber.com",), "Expedia": ("expedia.com",),
}

# Their job alerts are genuine, but employers and members write part of the text.
JOB_BOARDS = {"linkedin", "Naukri", "foundit", "Indeed", "Glassdoor", "Internshala", "Wellfound"}

# Their receipts are genuine, but the business that was paid can be anyone: "be careful", never "safe".
RECEIPTS_FOR_OTHERS = {"Razorpay", "Stripe", "Cashfree", "PayU", "BillDesk", "Paddle", "paypal"}
# Support numbers, digits only. SBI, HDFC and ICICI publish theirs on their own websites (checked December 2026);
# Netflix India prints its number at the bottom of its genuine emails.
SUPPORT_NUMBERS = {
    "netflix": {"0008009191743"}, "sbi": {"18001234", "18002100", "1800112211", "18004253800"},
    "hdfc": {"18001600", "18002600"}, "icici": {"18001080"},
    # printed in their genuine emails
    "IRCTC": {"08044647999", "08035734999"}, "NSE": {"18002660050"},
}


def known_company(host: str) -> str | None:
    host = (host or "").lower().rstrip(".")
    for name, domains in KNOWN_COMPANIES.items():
        if any(host == d or host.endswith("." + d) for d in domains):
            return name
    # Only government offices can register a name ending in .gov.in or .nic.in.
    if host.endswith((".gov.in", ".nic.in")):
        return "Government of India"
    # Only banks licensed in India can register a name ending in .bank.in (RBI circular, April 2025).
    if host.endswith(".bank.in"):
        return host.removesuffix(".bank.in").rsplit(".", 1)[-1].upper() + " Bank"
    return None
