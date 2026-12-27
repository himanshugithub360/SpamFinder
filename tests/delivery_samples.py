"""Made-up order and delivery emails built like genuine ones from Flipkart, Amazon, couriers and small shops."""

from urllib.parse import quote

from payment_samples import _html

FLIPKART = "Flipkart.com <no-reply@rmt.flipkart.com>"


def sendclean(target, host="fpktrans.SendClean.net"):
    """The mailing service writes the real address with every character moved up by one."""
    return f"https://{host}/c/?u={quote(''.join(chr(ord(c) + 1) for c in target))}&p=example.1&e=s1"


def flipkart(sender=FLIPKART, target="http://l.flipkart.com/t/click/EXAMPLE-token_123==?e=true", more="", host="fpktrans.SendClean.net"):
    link = sendclean(target, host)
    return _html(sender, "EXAMPLE 003 B... from your order has been shipped",
                 f'<a href="{link}"><img alt="Flipkart.com"></a><p>Item Shipped</p><p>Hi Asha Rao,</p><p>An item from your order has been '
                 "shipped.</p><p>Order placed on Jan 1, 2026</p><p>Order ID OD123456789012345678</p><p>Delivery by Sunday, Jan 4, 2026</p>"
                 f'<a href="{link}">Track your Shipment</a><p>Item has been shipped via Ekart Logistics.</p><p>Delivery Address<br>Asha Rao<br>'
                 "12 Example Road, 800001, Bihar</p><p>SMS updates sent to 9812345670</p><p>Important Scam Advisory: Beware of any fake "
                 "offers and fraudulent sites. Flipkart’s representatives do not demand money or ask for any personal details like your "
                 "password/PIN/CVV by contacting you. Your bank account details may be requested only in case a refund is due for your "
                 f'order. <a href="{link}">Read More</a></p><p>Your Rewards with this order</p><p>10 SuperCoins On The Way. Will be credited '
                 "after return period is over.</p><p>₨. 10 Saved Using SuperCoins</p><p>Early access to Flipkart Plus Members</p>"
                 f'<a href="{link}">EXAMPLE 003 Boots For Men</a><p>Seller: Example Official<br>Qty: 1</p><p>Item(s) total ₨. 2330 + 10</p>'
                 f"<p>Shipment total ₨. 2330 + 10</p>{more}<p>Thank you for shopping with Flipkart!</p><p>Got Questions? Please get in touch "
                 f'with our <a href="{link}">24x7 Customer Care</a></p><p>This email was sent from a notification-only address that cannot '
                 "accept incoming email. Please do not reply to this message.</p>")


def amazon(sender="Amazon.in <shipment-tracking@amazon.in>", link="https://www.amazon.in/progress-tracker/package?orderId=407-1234567-1234567"):
    return _html(sender, 'Out for delivery: "EXAMPLE Night Driving Glasses..."',
                 '<a href="https://www.amazon.in/gp/css/order-history?ref_=x">Your Orders</a><p>Your package is out for delivery!</p><p>Arriving '
                 f'today</p><p>Asha – BENGALURU, KARNATAKA</p><p>Order # 407-1234567-1234567</p><a href="{link}">Track package</a><p>EXAMPLE '
                 "Night Driving Glasses | UV Protection<br>Quantity: 1</p><p>If you would like to tell us where to leave your package, please add "
                 "delivery instructions</p><p>©2026 Amazon.com, Inc. or its affiliates. All rights reserved.</p>")


def small_shop_parcel(sender="Leaf Tea <orders@leaftea.in>", link="https://leaftea.in/track/1024", more=""):
    return _html(sender, "Your order #1024 has been shipped", "<p>Hi Asha,</p><p>Good news! Your order #1024 has been shipped and will arrive in "
                 f'3 days.</p><a href="{link}">Track your order</a>{more}<p>Leaf Tea</p>')


def courier(sender="Delhivery <noreply@delhivery.com>", link="https://www.delhivery.com/track/package/1234567890"):
    return _html(sender, "Your shipment is out for delivery", "<p>Dear Asha, your shipment 1234567890 from Example Store is out for delivery and "
                 f'will reach you today.</p><a href="{link}">Track shipment</a>')


def mailing_service(sender="Myntra <updates@myntra.com>", text="Your order 1234567 has been delivered. Tell us how it went.",
                    link="https://u123.ct.sendgrid.net/ls/click?upn=u001.Example"):
    """A genuine sender whose links go through a mailing service that hides the destination."""
    return _html(sender, "Your order has been delivered", f'<p>Hi Asha,</p><p>{text}</p><a href="{link}">View order</a>')
