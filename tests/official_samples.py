"""Made-up emails built like genuine ones from IRCTC, the government, the stock exchange and other official senders."""

from payment_samples import _html, pdf

TICKETS = "ticketadmin@irctc.co.in"
_HEAD = ('<hr><b>This is a system generated mail. Please do not reply to this email ID. If you have a query or need any clarification you '
         'may: <br>(1) Call our 24-hour Customer Care or<br>(2) For IRCTC related queries use - https://equery.irctc.co.in </b><br><hr>'
         '<a href="https://www.irctc.co.in/nget/train-search"></a><div>From 01st July 2025, Aadhaar authentication of IRCTC user profile is '
         'mandatory to book Tatkal and Premium Tatkal tickets.</div>')
_CARE = ("<p>In case you require any further assistance, please raise your query at <b>https://equery.irctc.co.in or call us at 14646 / "
         "08044647999 / 08035734999  ( 24*7 Hrs ; Language: Hindi or English).</b></p>")


def irctc_cancel(sender=TICKETS, more="", partner="https://creditcard-rblbank.my.site.com/s/applynow?Creditcard=irctc", care=_CARE):
    return _html(sender, "Cancel Ticket", _HEAD + "<p><b>Dear Customer,</b></p><p>We wish to inform you that your ticket against PNR Number: "
                 f"<b>1234567890</b> has been cancelled successfully as per your request. Please collect <b>Rs. 500.0</b> from agent</p>{care}{more}"
                 "<p><b>Want to save payment gateway charges? Check latest offers on credit cards brought to you by IRCTC.</b></p>"
                 f'<a href="{partner}"></a><b>IRCTC SBI Platinum credit card:</b> Book Free Train tickets using Reward Points on '
                 '<a href="https://www.irctc.co.in">www.irctc.co.in</a> <a href="https://www.sbicard.com/sprint/c/irctcRuPay?CS=affiliate">'
                 "Apply Now</a><p>Enjoy zero payment gateway charge</p><p>Warm Regards,<br>Customer Care<br>Internet Ticketing<br>IRCTC</p>")


def irctc_booking(sender=TICKETS):
    return _html(sender, "Booking Confirmation on IRCTC, Train: 12345, 01-Jan-2027, SL, AAA - BBB",
                 _HEAD + "<p>Ticket Confirmation</p><p>Dear Asha Rao(User Id: asha01),</p><p>Thank you for using IRCTC's online rail "
                 "reservation facility. Your booking details are indicated below.</p><p>PNR No. : 1234567890 Train No. / Name : 12345 / EXAMPLE EXP "
                 "Quota : GENERAL</p><p>Transaction ID : 100000000000000 Date of Journey : 01-Jan-2027 Passenger Mobile No : 9812345670</p>"
                 "<p>Ticket Fare Rs. 500.00 Convenience Fee Rs. 11.80 Total Fare Rs. 511.80 *</p><p>* Payment Gateway charges as applicable.</p>"
                 '<a href="https://creditcard-rblbank.my.site.com/s/applynow?Creditcard=irctc"></a><p>You have to carry this along with any Govt. '
                 "authorized ID Card during train journey in original. Both will be examined by ticket checking staff for verification purpose. "
                 '<a href="http://contents.irctc.co.in/en/listOfGovtAuthorizedIDCards.pdf">List of Govt. authorized ID Cards</a></p>'
                 '<a href="http://contents.irctc.co.in/en/cancelYourEticketOrFileTDR.pdf">Cancel your e-ticket/ File TDR for e-ticket</a> '
                 '<a href="http://contents.irctc.co.in/en/REFUND%20RULES%20wef%2012-Nov-15.pdf">Railway Refund Rules</a>' + _CARE
                 + "<p>Just dial 139 from your landline, mobile &amp; CDMA phones for railway enquiries.</p><p>For any enquiries or information "
                 "regarding your transaction with IRCTC, do not provide your credit/debit card details by any means to IRCTC. IRCTC does not store "
                 "the credit/ debit card information in any form during the transaction.</p><p>To book and get food delivered on your train berth, "
                 "please call IRCTC Toll free No. 1323 or log in at www.ecatering.irctc.co.in</p>")


def irctc_food(sender="IRCTC eCatering <ecatering@irctc.co.in>"):
    return _html(sender, "Ready for your trip to AAA? Don't forget to order delicious restaurant food at your train seat!",
                 "Get delicious &amp; fresh restaurant food delivered to your seat!"
                 '<a href="https://www.ecatering.irctc.co.in/1234567890/outlets?utm_medium=promo_email"></a>'
                 '<a href="https://www.facebook.com/cateringIRCTC/"></a><a href="https://twitter.com/ecateringirctc"></a>')


def irctc_password(sender=TICKETS, link="https://www.irctc.co.in/nget/profile/reset?token=abc123"):
    return _html(sender, "IRCTC: Forgot password recovery", _HEAD + "<p>Dear Customer,</p><p>We received a request to reset your password. "
                 f'<a href="{link}">Reset your password</a></p>' + _CARE)


def nse_balance(sender="nse_alerts <nse_alerts@nse.co.in>"):
    return pdf(sender, "Funds/Securities Balance",
               "<p>Dear Investor,</p><p>Information pertaining to your fund and securities balance along with the details of securities ISIN wise is "
               "attached.</p><p>You will be prompted for your password. The password is your PAN number in upper case.</p><p>In case of non-resolution "
               'you may intimate the same to the Exchange at <a href="mailto:ignse@nse.co.in">ignse@nse.co.in</a> or 18002660050 or register an online '
               'complaint at <a href="https://smartodr.in/login">https://smartodr.in/login.</a></p><p>Do not share your login ID, password, OTP, TPIN '
               'with any person.</p><p>Visit <a href="https://investor.sebi.gov.in">https://investor.sebi.gov.in</a> or '
               '<a href="https://www.nseindia.com">www.nseindia.com</a>.</p><p>In case you need any clarification, please feel free to call on our '
               "toll-free number 1800 266 0050.</p><p>National Stock Exchange of India Limited</p>", "H000000_00000.pdf")


def government(sender="Prime Minister's Office <no-reply@sampark.gov.in>", link="https://www.pmindia.gov.in/en/mann-ki-baat/"):
    return _html(sender, "Tune in to the radio address, LIVE on Sunday", f'<p>Dear citizen, listen to the radio address this Sunday at 11 AM.</p>'
                 f'<a href="{link}">Read more</a><p>This message was sent by a government office.</p>')


OFFICIAL = [
    ("irctc cancel", irctc_cancel(), "travel"), ("irctc booking", irctc_booking(), "travel"), ("irctc food", irctc_food(), "promotional"),
    ("irctc password", irctc_password(), "security"), ("nse", nse_balance(), "bank"), ("government", government(), "government"),
    ("flight", _html("IndiGo <reservations@customer.goindigo.in>", "Your IndiGo itinerary - ABC123", "<p>Dear Asha, your booking is confirmed. PNR "
                     "ABC123, Delhi to Patna.</p><a href='https://www.goindigo.in/web-check-in.html'>Web check-in</a>"), "travel"),
    ("contest", _html("Swiggy <no-reply@swiggy.in>", "Win a prize every day this week", "<p>Order today for a chance to win. One lucky winner every "
                      "day gets free dinner.</p><a href='https://www.swiggy.com/contest'>See the rules</a>"), None),
    ("shop invoice", pdf("Croma <no-reply@croma.com>", "Your tax invoice", "<p>Hi Asha, thank you for shopping with Croma. Your invoice for bill no. "
                         "12345 is attached.</p><a href='https://www.croma.com/my-orders'>View order</a>"), "payment"),
]

FAKES = [
    ("sender", irctc_cancel(sender="IRCTC <ticketadmin@irctc-refund.top>")),
    ("sender, booking", irctc_booking(sender="IRCTC <ticketadmin@irctc.co.in.tickets.top>")),
    ("asks for bank details", irctc_cancel(more="<p>To get your refund, send your bank account details and Aadhaar number to refund@example.com.</p>")),
    ("reply with card", irctc_cancel(more="<p>Reply with your card details and OTP to get your refund today.</p>")),
    ("refund link", irctc_cancel(more='<p>Your refund is pending. <a href="https://irctc-refund.example/claim">Claim refund</a></p>')),
    ("other partner page", irctc_cancel(partner="https://irctc-kyc.my.site.com/s/login")),
    ("other phone", irctc_cancel(care="<p>Refund not received? Call us now at 09812345670 to verify your card.</p>")),
    ("pay by upi", irctc_cancel(more="<p>Pay Rs 20 processing fee to refund@ybl to release your refund.</p>")),
    ("password link", irctc_password(link="https://irctc-login.example/reset")),
    ("government look-alike", _html("Income Tax Department <refund@incometax-gov.in.top>", "Tax refund", "<p>Your tax refund of Rs 15,400 is approved. "
                                    "Update your bank account details within 24 hours.</p><a href='https://incometax-refund.top/kyc'>Claim</a>")),
    ("nse sender", nse_balance(sender="NSE Alerts <alerts@nse-balance.top>")),
]
