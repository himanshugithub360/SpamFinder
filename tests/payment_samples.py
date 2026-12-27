"""Made-up payment emails built like genuine ones from Netflix, SBI, PhonePe and Razorpay."""

PAD = "&nbsp;&#847; &zwnj;" * 40


def _head(sender, subject, extra=""):
    return f"From: {sender}\r\nSubject: {subject}\r\n{extra}MIME-Version: 1.0\r\n"


def _html(sender, subject, html, extra=""):
    return _head(sender, subject, extra) + f"Content-Type: text/html; charset=utf-8\r\n\r\n{html}"


_G = "?g=11111111-2222-3333-4444-555555555555&lnktrk=EVO"
_N, _H = "https://www.netflix.com", "https://help.netflix.com"


def netflix(kind="welcome", sender="Netflix <info@account.netflix.com>", phone="Questions? Call 000-800-919-1743", more="",
            link=_N + "/browse"):
    subject, body = {
        "welcome": ("Welcome back to Netflix",
                    f"<div>Ready to press play? If you haven’t already, confirm your payment today. {PAD}</div><h1>Welcome back</h1>"
                    "<p>Hi asha.rao,</p><p>Once your payment is confirmed, you’re all set to start enjoying series and films.</p>"
                    f'<a href="{link}{_G}">Open Netflix</a><p>Your Account Information:</p><p>Email</p>'
                    '<a href="mailto:asha.rao@gmail.com">asha.rao@gmail.com</a><p>Distributor</p><p>Netflix Entertainment '
                    "Services India LLP</p><p>Plan</p><p>Basic<br>₹199/month</p><p>Payment</p><p>UPI AutoPay</p>"),
        "update": ("Please update your payment method.",
                   f"<div>Your membership is on pause. We can help. {PAD}</div><h1>Add your payment method to keep watching</h1>"
                   "<p>Hi asha.rao,</p><p>You’re no longer using your Flipkart bill to pay for your Netflix membership. Any "
                   f'remaining credit may run out soon. You can view more details in <a href="{_N}/YourAccount{_G}">your account'
                   "</a>.</p><p>Please add a new payment method to keep watching all your favourite series and films.</p>"
                   f'<a href="{link}{_G}">Add Payment</a>'),
    }[kind]
    return _html(sender, subject,
                 f"{body}{more}<p>We're here to help if you need it. Visit the <a href=\"{_H}/support/412{_G}\">Help Centre</a> "
                 f'for more info or <a href="{_H}/contactus{_G}">contact us</a>.</p><p>The Netflix team</p><p>{phone}</p>'
                 f'<a href="{_H}/legal/corpinfo{_G}">Netflix Entertainment Services India LLP</a><br>'
                 f'<a href="{_N}/TermsOfUse{_G}">Terms of Use</a><br><a href="{_N}/PrivacyPolicy{_G}">Privacy</a><br>'
                 f'<p>This message was emailed to <a href="{_N}/browse{_G}">[asha.rao@gmail.com]</a> by Netflix as part of your '
                 f'Netflix membership.<br>SRC: <a href="{_N}/browse{_G}">ABCD1234_en-GB_IN_EVO</a></p>')


def sbi(sender="SBCollect <donotreply.inb@alerts.sbi.co.in>", numbers="18001234 & 18002100", mail="sbcollect@sbi.co.in"):
    return _html(sender, "Transaction Alert from State Bank Collect",
                 "<p>भारतीय स्टेट बैंक की ओर से शुभकामनाएं ! Greetings from SBI!</p><p>Dear Sir/Madam,</p><p>Thank you for banking "
                 'with State Bank of India.</p><p>"SB Collect" Txn DUQ1234567 dated 01/01/2026 for Rs. 12000.00 credited to '
                 "EXAMPLE COLLEGE FEE ACCOUNT towards M.Tech 1st Sem.</p><p>किसी भी प्रश्न के लिए कृपया हमारे टोल फ्री नंबर "
                 f"{numbers} पर संपर्क करें या {mail} पर मेल भेजें</p><p>Please do not reply to this auto generated email. For any "
                 f"query, please contact our toll-free number {numbers} or send mail to {mail} with transaction reference number "
                 "starting with DU</p><p>Sincerely, Customer Service Team<br>State Bank Of India</p>")


def phonepe(sender="PhonePe <noreply@phonepe.com>", help_="support.phonepe.com", icon="http://bit.ly/2b5M9WB"):
    return _html(sender, "Payment for Jio Mobile of ₹ 299 is successful",
                 "<p>PhonePe Jan 1, 2026</p><p>Payment For 90XXXX0001 ₹299</p><p>Txn. ID : NB26010112000000000000001<br>Txn. "
                 "status : Successful</p><p>Debited from Account XXXXXXXXXXXXX1234 Central Bank Of India : ₹299<br>Bank Ref. No. "
                 ": 123456789012</p><p>Bill/Recharge Amount : ₹295<br>Provider : Jio</p><p>Hi Asha</p><p>If you have not made this "
                 f'transaction or notice any error please contact us at <a href="https://{help_}">{help_}</a></p><p>Cheers! Team '
                 'PhonePe</p><a href="https://www.phonepe.com/about-us/">About us</a> <a href="https://www.phonepe.com/terms-'
                 'conditions/">Terms</a><p>* Fee charged by PhonePe for a seamless recharge/bill payment experience.</p><p>Important '
                 "Note: PhonePe or its merchant partners never ask for your PhonePe password, bank details or MPIN over email/phone. "
                 "Please do not share your PhonePe password or MPIN with anyone. For any questions write to "
                 f'<a href="https://{help_}">{help_}</a></p><p>You can also raise a dispute directly with Bharat Connect by clicking '
                 f'<a href="https://phon.pe/bbpsGrivencePhonePe">here</a>.</p><a href="{icon}"></a><a href="http://bit.ly/2beGhXP"></a>')


def phonepe_invoice(sender="PhonePe Reports <reports@phonepe.com>", filename="invoice.pdf"):
    return (_head(sender, "GST invoice from PhonePe - NB26010112000000000000001")
            + 'Content-Type: multipart/mixed; boundary="b1"\r\n\r\n--b1\r\nContent-Type: text/html; charset=utf-8\r\n\r\n'
            "<p>Hi, Asha</p><p>Please find attached the GST invoice for the payment NB26010112000000000000001 made on 01/01/26, "
            "12:00 PM.</p><p>Here are the invoice details:<br>Invoice amount: Rs 299.00<br>Invoice date: 01/01/2026</p>"
            '<a href="https://www.phonepe.com/">PhonePe</a>\r\n--b1\r\nContent-Type: application/octet-stream\r\n'
            f'Content-Disposition: attachment; filename="{filename}"\r\n\r\n\r\n--b1--\r\n')


def razorpay(sender="Payments <no-reply@razorpay.com>"):
    return _html(sender, "Payment successful for Example Store",
                 "<p>Example Store</p><p>₹499.00 Paid Successfully</p><p>Payment Id pay_AbCdEf123456<br>Method UPI asha@axl<br>Paid On "
                 "1st Jan, 2026 12:00:00 PM IST</p><p>Email asha.rao@gmail.com<br>Mobile Number +919812345670</p><p>For any order "
                 "related queries please reach out to Example Store</p><p>Please report this payment if you find it to be suspicious or "
                 'fraudulent <a href="https://razorpay.com/support/payments/report-merchant/?e=abc">Report Payment</a></p>')


def pdf(sender, subject, html, filename="invoice.pdf"):
    return (_head(sender, subject) + 'Content-Type: multipart/mixed; boundary="b1"\r\n\r\n--b1\r\nContent-Type: text/html; '
            f"charset=utf-8\r\n\r\n{html}\r\n--b1\r\nContent-Type: application/octet-stream\r\n"
            f'Content-Disposition: attachment; filename="{filename}"\r\n\r\n\r\n--b1--\r\n')


def small_shop(sender="Example Studio <mail@examplestudio.io>", link="https://app.examplestudio.io/login", more="",
               filename="invoice-pay_AbC.pdf"):
    """A receipt from a small company that SpamFinder has never heard of."""
    return pdf(sender, "Your Example Studio payment receipt",
               "<div>Your payment went through successfully.</div><p>RECEIPT</p><h1>Thank you for your payment</h1><p>Hi Asha Rao,</p>"
               "<p>We received your payment. Your receipt is below.</p><p>Amount paid: ₹499.00</p><p>Plan: Creator</p><p>Access: "
               f'Lifetime</p><p>Payment reference: pay_AbCdEf123456</p>{more}<a href="{link}">Open my workspace</a><p>Example Studio</p>',
               filename)


def stripe(sender="Eleven Labs Inc. <invoice+statements+acct_1AbCdEf@stripe.com>", site="https://elevenlabs.io", more=""):
    return pdf(sender, "Your receipt from Eleven Labs Inc. #1234-5678-9012",
               f'<div>{PAD}</div><a href="{site}">Eleven Labs Inc.</a><p>Receipt from Eleven Labs Inc.</p><p>₹199.00</p><p>Paid on '
               "January 1, 2026 with UPI</p><p>Receipt #1234-5678-9012<br>Starter (per subscription) Qty 1 ₹199.00<br>Total ₹199.00"
               f"<br>Amount paid ₹199.00</p>{more}"
               '<a href="https://dashboard.stripe.com/receipts/invoices/EXAMPLE/pdf?s=em">Download receipt</a> '
               '<a href="https://pay.stripe.com/invoice/acct_1AbCdEf/live_EXAMPLE/pdf?s=em">Download invoice</a>'
               f'<p>Questions? Visit our <a href="{site}/help">support site</a> or contact us at '
               '<a href="mailto:team@elevenlabs.io">team@elevenlabs.io</a>.</p><a href="https://stripe.com">Powered by stripe</a>',
               "Receipt-1234-5678-9012.pdf")


def angel_one(sender="Angel One <donotreply@angelone.in>", to="www.angelone.in%2Fknowledge-center%2Fledger-narration"):
    aws = "https://abcd1234.r.ap-south-1.awstrack.me/L0/https:%2F%2F"
    return pdf(sender, "Quarterly Ledger Statement: Jan 01 2026 To Mar 31 2026",
               "<p>Dear ASHA RAO,</p><p>Here is your Quarterly Ledger Statement for all segments. This report helps you to understand "
               "and review: Any Transactions done in your Account: Payin/Payout, Buy/Sell Transactions, Dividend credited. Charges "
               "levied against various transactions: DP Charges, AMC charges.</p><p>Please follow the steps given below for opening the "
               "attachment: 1. Click on the attachment provided with this mail 2. You will be prompted for your password. 3. The "
               "password is your PAN number in upper case. 4. Type the password and view the report.</p>"
               f'<a href="{aws}{to}/1/0109-000000/abc=258">Know more on Ledger Entries</a><p>If you have any queries, you can always '
               "reach out to us at support@angelone.in</p><p>Warm Regards, Team Angel One</p><p>Disclaimer: Investments in securities "
               "market are subject to market risks.</p>", "statement.pdf")


# Everyday genuine payment emails: (name, sender, subject, html)
EVERYDAY = [
    ("jio recharge", "Jio <noreply@jio.com>", "Recharge successful", "<p>Dear Customer, your recharge of Rs. 299 for Jio number "
     "90XXXX0001 is successful. Validity: 28 days.</p><a href='https://www.jio.com/selfcare/'>View plan</a>"),
    ("airtel bill", "Airtel <ebill@airtel.com>", "Your Airtel bill is due", "<p>Hi Asha, your Airtel postpaid bill of Rs 589 is due on "
     "15 Jan 2026. Pay now to avoid late payment charges.</p><a href='https://www.airtel.in/pay-bill'>Pay now</a>"),
    ("amazon order", "Amazon.in <auto-confirm@amazon.in>", "Your Amazon.in order", "<p>Hello Asha, thank you for your order. Order total: "
     "₹1,299.00. Payment method: UPI.</p><a href='https://www.amazon.in/gp/css/order-history'>View order</a>"),
    ("flipkart refund", "Flipkart <no-reply@flipkart.com>", "Refund processed", "<p>Your refund of ₹799 has been processed to your bank "
     "account. It will be credited in 3-5 days.</p><a href='https://www.flipkart.com/account/orders'>View details</a>"),
    ("hdfc debit", "HDFC Bank <alerts@hdfcbank.net>", "Debit alert", "<p>Dear Customer, Rs.500.00 has been debited from account 1234 to VPA "
     "shop@ybl on 01-01-26. Your UPI transaction reference number is 123456789012. If you did not authorize this transaction, please "
     "report it immediately by calling 1800 1600.</p>"),
    ("icici card due", "ICICI Bank <credit_cards@icicibank.com>", "Credit card payment due", "<p>Your ICICI Bank Credit Card payment of "
     "Rs 4,500 is due on 05-Jan-26. Please pay the total amount due to avoid late fee.</p><a href='https://www.icicibank.com/pay'>Pay "
     "now</a>"),
    ("spotify receipt", "Spotify <no-reply@spotify.com>", "Your Spotify Premium receipt", "<p>Thanks for your payment. Premium Individual "
     "₹119.00. Your next bill is on 1 Feb 2026.</p><a href='https://www.spotify.com/account'>View account</a>"),
    ("apple receipt", "Apple <no_reply@email.apple.com>", "Your receipt from Apple", "<p>Receipt. iCloud+ with 50 GB of storage ₹75.00. "
     "TOTAL ₹75.00. UPI.</p><a href='https://support.apple.com/billing'>Get help with subscriptions</a>"),
    ("irctc ticket", "IRCTC <ticketadmin@irctc.co.in>", "Booking Confirmation", "<p>Dear User, your ticket is booked. PNR 1234567890. Total "
     "fare Rs 1,245.00 paid.</p><a href='https://www.irctc.co.in/nget/train-search'>IRCTC</a>"),
    ("claude receipt", "Anthropic <invoice@anthropic.com>", "Your receipt from Anthropic", "<p>Receipt from Anthropic. Amount paid $20.00. "
     "Claude Pro.</p><a href='https://claude.ai/settings/billing'>Manage billing</a>"),
    ("openai failed", "OpenAI <noreply@tm.openai.com>", "Your payment failed", "<p>We couldn't process your ChatGPT Plus payment. Please "
     "update your payment method to keep your plan.</p><a href='https://chatgpt.com/settings'>Update payment method</a>"),
    ("cdsl otp", "edis@cdslindia.co.in", "OTP for transaction", "<p>Dear Sir / Madam, Your One Time Password(OTP) is : 123456. Your OTP will "
     "expire in 15 min. Warm Regards, Webmaster (e-mail ID : services@cdslindia.com) Central Depository Services (India) Limited Visit "
     "www.cdslindia.com</p>"),
    ("electricity board", "Example Power <noreply@examplepower.co.in>", "Payment received", "<p>Dear Consumer, payment of Rs 500.00 received "
     "for consumer number 123456. Thank you for your payment. Receipt no. 998877.</p>"),
    ("small shop order", "Leaf Tea <orders@leaftea.in>", "Order #1024 confirmed", "<p>Thank you for your order! Amount paid: ₹850. Your order "
     "will be shipped in 2 days.</p><a href='https://leaftea.in/orders/1024'>View your order</a>"),
    ("college fee", "Example College <fees@examplecollege.ac.in>", "Fee payment receipt", "<p>Dear Student, we have received your semester fee "
     "payment of Rs 12,000. Transaction ID 123456789. Status: Successful.</p><a href='https://fees.examplecollege.ac.in/receipt/1'>Download "
     "receipt</a>"),
]
