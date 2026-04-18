import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_price_alert(
    product_name: str,
    current_price: float,
    target_price: float,
    sender_email: str,
    sender_password: str,
    recipient_email: str
):
    """Send an email alert when a product drops below its target price."""
    subject = f"Price Alert: {product_name} is now ${current_price:.2f}"
    body = f"""
Good news! A product on your shopping list has dropped below your target price.

Product: {product_name}
Current Price: ${current_price:.2f}
Your Target: ${target_price:.2f}
Savings vs Target: ${target_price - current_price:.2f}

Check ShopRite Store 573 (Metuchen, NJ) to grab this deal.
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        print(f"Alert sent for {product_name} at ${current_price:.2f}")
    except Exception as e:
        print(f"Failed to send email: {e}")

def check_and_alert(items: list, target_price: float, email_config: dict):
    """Check each item against target price and send alerts if below threshold."""
    if not email_config.get("enabled"):
        return
        
    for item in items:
        if item["price"] and item["price"] <= target_price:
            send_price_alert(
                product_name=item["name"],
                current_price=item["price"],
                target_price=target_price,
                sender_email=email_config["sender_email"],
                sender_password=email_config["sender_password"],
                recipient_email=email_config["recipient_email"]
            )