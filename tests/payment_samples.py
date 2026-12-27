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


def phonepe(sender="PhonePe <noreply@phonepe.com>", help_="support.phonepe.com"):
    return _html(sender, "Payment for Jio Mobile of ₹ 299 is successful",
                 "<p>PhonePe Jan 1, 2026</p><p>Payment For 90XXXX0001 ₹299</p><p>Txn. ID : NB26010112000000000000001<br>Txn. "
                 "status : Successful</p><p>Debited from Account XXXXXXXXXXXXX1234 Central Bank Of India : ₹299<br>Bank Ref. No. "
                 ": 123456789012</p><p>Bill/Recharge Amount : ₹295<br>Provider : Jio</p><p>Hi Asha</p><p>If you have not made this "
                 f'transaction or notice any error please contact us at <a href="https://{help_}">{help_}</a></p><p>Cheers! Team '
                 'PhonePe</p><a href="https://www.phonepe.com/about-us/">About us</a> <a href="https://www.phonepe.com/terms-'
                 'conditions/">Terms</a><p>* Fee charged by PhonePe for a seamless recharge/bill payment experience.</p><p>Important '
                 "Note: PhonePe or its merchant partners never ask for your PhonePe password, bank details or MPIN over email/phone. "
                 "Please do not share your PhonePe password or MPIN with anyone. For any questions write to "
                 f'<a href="https://{help_}">{help_}</a></p>')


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
