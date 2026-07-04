"""
Email notification service using the Resend API.
"""

import os
import requests
from flask import current_app

def _send_via_resend(api_key: str, from_email: str, to_email: str, subject: str, body_text: str, body_html: str = None):
    """Call the Resend HTTP API to send an email."""
    url = "https://api.resend.com/emails"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    body_html_fallback = f"<div style='font-family: sans-serif; line-height: 1.6; color: #333;'>{body_text.replace(chr(10), '<br/>')}</div>"
    payload = {
        "from": from_email,
        "to": [to_email],
        "subject": subject,
        "text": body_text,
        "html": body_html or body_html_fallback
    }
    
    response = requests.post(url, headers=headers, json=payload, timeout=10)
    if response.status_code not in (200, 201):
        raise Exception(f"Resend API error ({response.status_code}): {response.text}")
    return response.json()

def _send(to: str, subject: str, body: str, html: str = None):
    """
    Core send method.
    If FLASK_ENV/ENV is production, send using Resend API.
    Otherwise, log a dev preview to the console.
    """
    env = current_app.config.get('ENV', 'development')
    api_key = os.environ.get('RESEND_API_KEY')
    from_email = os.environ.get('MAIL_SENDER', 'Kurv Kreatives <contact@dev-gera.tech>')

    if env == 'production' and api_key:
        try:
            _send_via_resend(api_key, from_email, to, subject, body, html)
            current_app.logger.info(f'[email] Sent "{subject}" to {to} via Resend')
            return
        except Exception as exc:
            current_app.logger.error(f'[email] Resend sending failed: {exc}. Falling back to console logging.')

    # Dev/Fallback preview
    print('\n' + '═' * 60)
    print(f'[EMAIL — DEV/FALLBACK PREVIEW]')
    print(f'  From   : {from_email}')
    print(f'  To     : {to}')
    print(f'  Subject: {subject}')
    print('─' * 60)
    print(body)
    if html:
        print('─' * 60)
        print('[HTML Content Generated for Resend]')
    print('═' * 60 + '\n')

# ─── Email HTML Wrapper ───────────────────────────────────────────────────────

def _build_html_template(headline: str, content_html: str) -> str:
    """Build a premium, centered HTML email wrapper matching Kurv aesthetics."""
    frontend_url = current_app.config.get('FRONTEND_URL', 'http://localhost:5173')
    logo_url = f"{frontend_url}/logo.png"
    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Kurv Kreatives</title>
</head>
<body style="margin: 0; padding: 0; background-color: #f7f6f4; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; -webkit-font-smoothing: antialiased;">
  <table border="0" cellpadding="0" cellspacing="0" width="100%" style="background-color: #f7f6f4; padding: 24px 0;">
    <tr>
      <td align="center">
        <table border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; background-color: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 24px rgba(0,0,0,0.04); border: 1px solid #e2e8f0;">
          
          <!-- Header -->
          <tr style="background-color: #1a1a2e; text-align: center;">
            <td style="padding: 32px 24px;">
              <table border="0" cellpadding="0" cellspacing="0" width="100%">
                <tr>
                  <td align="center">
                    <a href="{frontend_url}" style="text-decoration: none; display: inline-block;">
                      <img src="{logo_url}" alt="Kurv Kreatives Logo" style="width: 64px; height: 64px; border-radius: 50%; object-fit: contain; border: 2px solid #e8703a; display: block; margin-bottom: 12px;" />
                    </a>
                    <a href="{frontend_url}" style="text-decoration: none; color: #ffffff; display: block;">
                      <span style="font-size: 24px; font-weight: 800; color: #ffffff; letter-spacing: 0.08em; display: block; line-height: 1;">KURV KREATIVES</span>
                    </a>
                    <span style="font-size: 11px; font-weight: 500; color: #e8703a; letter-spacing: 0.15em; display: block; margin-top: 6px; text-transform: uppercase;">Handcrafted Art & Sneaker Studio</span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Hero Headline -->
          <tr>
            <td style="padding: 32px 32px 16px; text-align: center;">
              <h1 style="font-size: 22px; font-weight: 800; color: #1e293b; margin: 0; line-height: 1.3;">{headline}</h1>
            </td>
          </tr>

          <!-- Main Content Body -->
          <tr>
            <td style="padding: 16px 32px 32px; color: #334155; font-size: 15px; line-height: 1.6;">
              {content_html}
            </td>
          </tr>

          <!-- Footer -->
          <tr style="background-color: #f8fafc; border-top: 1px solid #f1f5f9; text-align: center;">
            <td style="padding: 32px 24px;">
              <p style="margin: 0 0 16px;">
                <a href="{frontend_url}" style="display: inline-block; padding: 10px 20px; font-size: 13px; font-weight: 600; color: #ffffff; background-color: #e8703a; border-radius: 8px; text-decoration: none; letter-spacing: 0.05em; box-shadow: 0 2px 4px rgba(232, 112, 58, 0.2);">Visit Our Website</a>
              </p>
              <p style="font-size: 13px; color: #64748b; margin: 0 0 12px; line-height: 1.5;">Kya Haal Hai? — Est. 2026</p>
              <p style="font-size: 11px; color: #94a3b8; margin: 0; line-height: 1.5;">© 2026 Kurv Kreatives. All rights reserved.<br>Made with 🎨 in India</p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""

# ─── Order Email Triggers ───────────────────────────────────────────────────

def send_order_confirmed(order) -> None:
    """Notify the customer that the admin has confirmed their order."""
    items_str = ", ".join(f"{i.product_name} × {i.quantity}" for i in order.items)
    total_formatted = f"₹{float(order.total_amount):,.2f}"
    payment_method_str = order.payment_method.upper()

    # Plain text version
    body_text = f"""Hi {order.customer_name},

Great news! Your order has been confirmed by our team and is now being prepared.

Order Reference : {order.order_ref}
Items           : {items_str}
Total           : {total_formatted}
Payment         : {payment_method_str}

We'll send you another update once your order is dispatched.

Thank you for choosing Kurv Kreatives 🎨
— The Kurv Team"""

    # 1. Payment Box based on COD vs Online
    is_cod = order.payment_method.lower() == 'cod'
    if is_cod:
        payment_box_html = f"""
        <div style="background-color: #fef3c7; border: 1.5px solid #fcd34d; border-radius: 12px; padding: 18px; margin: 24px 0; color: #78350f;">
          <strong style="display: block; font-size: 15px; margin-bottom: 6px; color: #92400e;">⚠️ Cash on Delivery (COD) Details</strong>
          This is a Cash on Delivery order. You will need to pay <strong style="font-size: 16px; color: #b45309;">{total_formatted}</strong> in cash to our delivery partner when they deliver your package.
        </div>
        """
    else:
        payment_box_html = f"""
        <div style="background-color: #dcfce7; border: 1.5px solid #86efac; border-radius: 12px; padding: 18px; margin: 24px 0; color: #14532d;">
          <strong style="display: block; font-size: 15px; margin-bottom: 6px; color: #166534;">✅ Payment Received Successfully</strong>
          Your order has been paid online, so <strong style="color: #15803d;">no payment is required</strong> to be made to the delivery agent upon arrival.
        </div>
        """

    # 2. Items List with Images
    items_rows_html = ""
    for item in order.items:
        image_url = None
        if item.product and item.product.images:
            image_url = item.product.images[0].url
        if not image_url:
            image_url = "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=150&auto=format&fit=crop" # sneaker fallback
            
        variant_str = f"Size: {item.size} | Color: {item.color}" if item.size or item.color else ""
        msg_str = f"<div style='font-size: 12px; color: #e8703a; font-style: italic; margin-top: 4px;'>Custom Msg: \"{item.custom_message}\"</div>" if item.custom_message else ""
        
        items_rows_html += f"""
        <tr style="border-bottom: 1px solid #f1f5f9;">
          <td style="padding: 16px 0; width: 64px; vertical-align: top;">
            <img src="{image_url}" alt="{item.product_name}" style="width: 56px; height: 56px; object-fit: cover; border-radius: 8px; border: 1px solid #e2e8f0; display: block;" />
          </td>
          <td style="padding: 16px 12px; vertical-align: top;">
            <strong style="color: #1e293b; font-size: 14px; display: block;">{item.product_name}</strong>
            <span style="font-size: 12px; color: #64748b; display: block; margin-top: 2px;">Qty: {item.quantity} {f" &bull; {variant_str}" if variant_str else ""}</span>
            {msg_str}
          </td>
          <td style="padding: 16px 0; vertical-align: top; text-align: right; font-weight: 700; color: #1e293b; font-size: 14px;">
            ₹{float(item.unit_price * item.quantity):,.2f}
          </td>
        </tr>
        """

    items_table_html = f"""
    <table border="0" cellpadding="0" cellspacing="0" width="100%" style="margin-top: 24px; border-top: 1px solid #e2e8f0;">
      {items_rows_html}
      <!-- Total Row -->
      <tr>
        <td colspan="2" style="padding: 20px 0 0; font-weight: 700; color: #64748b; font-size: 14px;">{"Total Collectable" if order.payment_method.lower() == "cod" else "Total Paid"}</td>
        <td style="padding: 20px 0 0; text-align: right; font-weight: 800; color: #1e293b; font-size: 18px;">{total_formatted}</td>
      </tr>
    </table>
    """

    order_details_html = f"""
    <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px; margin-top: 28px;">
      <table border="0" cellpadding="0" cellspacing="0" width="100%" style="font-size: 13px; color: #475569;">
        <tr>
          <td style="padding-bottom: 8px; width: 120px; font-weight: 600;">Order Reference</td>
          <td style="padding-bottom: 8px; font-family: monospace; font-size: 14px; font-weight: 700; color: #1e293b;">#{order.order_ref}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Delivery Address</td>
          <td style="padding-bottom: 8px; line-height: 1.4;">{order.delivery_address}</td>
        </tr>
      </table>
    </div>
    """

    content_html = f"""
    <p style="margin-top: 0;">Hi {order.customer_name},</p>
    <p>Great news! Your custom order has been confirmed by our team and is now being prepared in our studio.</p>
    {payment_box_html}
    <h3 style="font-size: 16px; font-weight: 700; color: #1e293b; margin: 32px 0 0;">Items in Your Order</h3>
    {items_table_html}
    {order_details_html}
    <p style="margin-top: 32px; margin-bottom: 0;">We'll send you another update once your order has been dispatched. Thank you for supporting independent art!</p>
    """

    html = _build_html_template("Order Confirmed 🎨", content_html)
    subject = f"✅ Your order {order.order_ref} is confirmed — Kurv Kreatives"

    _send(order.customer_email, subject, body_text, html)

def send_order_dispatched(order) -> None:
    """Notify the customer that their order has been dispatched."""
    total_formatted = f"₹{float(order.total_amount):,.2f}"
    phone_info = f" ({order.customer_phone})" if order.customer_phone else ""

    body_text = f"""Hi {order.customer_name},

Your order has been dispatched and is on its way to you!

It will be delivered shortly. We have shared your phone number{phone_info} with our delivery partner, and they will contact you prior to arrival.

Order Reference : {order.order_ref}
Delivery Address: {order.delivery_address}

Expected delivery is within 2–4 business days.

Thank you for your patience and support 🙏
— The Kurv Kreatives Team"""

    # 1. Delivery info banner — includes tracking number if present
    phone_display = f"<strong>{order.customer_phone}</strong>" if order.customer_phone else "provided at checkout"
    tracking_html = ""
    if hasattr(order, 'tracking_number') and order.tracking_number:
        tracking_link = f"https://www.dtdc.com/track-your-shipment/?awb={order.tracking_number}"
        tracking_html = f"""
        <div style="background-color: #f0fdf4; border: 1.5px solid #86efac; border-radius: 10px; padding: 14px; margin-top: 14px; font-size: 13px; color: #15803d;">
          <strong style="display: block; margin-bottom: 4px;">📦 Tracking Number</strong>
          <span style="font-family: monospace; font-size: 15px; font-weight: 700; color: #166534; letter-spacing: 0.05em; display: inline-block; margin-bottom: 10px;">{order.tracking_number}</span>
          <br/>
          <a href="{tracking_link}" target="_blank" style="display: inline-block; background-color: #166534; color: #ffffff; text-decoration: none; padding: 8px 16px; border-radius: 6px; font-weight: 600; font-size: 13px;">Track Your Shipment</a>
        </div>
        """
    delivery_box_html = f"""
    <div style="background-color: #eff6ff; border: 1.5px solid #bfdbfe; border-radius: 12px; padding: 18px; margin: 24px 0; color: #1e3a8a; font-size: 14px; line-height: 1.5;">
      <strong style="display: block; font-size: 15px; margin-bottom: 6px; color: #1e40af;">🚚 Delivery & Shipping Information</strong>
      Your order will be delivered shortly. We have shared your phone number ({phone_display}) with our delivery partner, who will contact you prior to arrival.
      <br/><br/>
      <div style="font-size: 13px; color: #2563eb; font-weight: 600;">⏰ Expected delivery: 2–4 business days</div>
      {tracking_html}
    </div>
    """

    # 2. Payment instruction notice (reminds the COD customer to pay)
    is_cod = order.payment_method.lower() == 'cod'
    if is_cod:
        payment_notice_html = f"""
        <div style="background-color: #fef3c7; border: 1.5px solid #fcd34d; border-radius: 12px; padding: 18px; margin: 24px 0; color: #78350f;">
          <strong style="display: block; font-size: 15px; margin-bottom: 6px; color: #92400e;">⚠️ COD Payment Reminder</strong>
          Please keep <strong style="font-size: 16px; color: #b45309;">{total_formatted}</strong> in cash ready to pay the courier agent upon delivery.
        </div>
        """
    else:
        payment_notice_html = f"""
        <div style="background-color: #dcfce7; border: 1.5px solid #86efac; border-radius: 12px; padding: 18px; margin: 24px 0; color: #14532d;">
          <strong style="display: block; font-size: 15px; margin-bottom: 6px; color: #166534;">✅ Payment Completed</strong>
          This order was paid online. No payment is required at the time of delivery.
        </div>
        """

    # 3. Items list
    items_rows_html = ""
    for item in order.items:
        image_url = None
        if item.product and item.product.images:
            image_url = item.product.images[0].url
        if not image_url:
            image_url = "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=150&auto=format&fit=crop"
            
        variant_str = f"Size: {item.size} | Color: {item.color}" if item.size or item.color else ""
        
        items_rows_html += f"""
        <tr style="border-bottom: 1px solid #f1f5f9;">
          <td style="padding: 16px 0; width: 64px; vertical-align: top;">
            <img src="{image_url}" alt="{item.product_name}" style="width: 56px; height: 56px; object-fit: cover; border-radius: 8px; border: 1px solid #e2e8f0; display: block;" />
          </td>
          <td style="padding: 16px 12px; vertical-align: top;">
            <strong style="color: #1e293b; font-size: 14px; display: block;">{item.product_name}</strong>
            <span style="font-size: 12px; color: #64748b; display: block; margin-top: 2px;">Qty: {item.quantity} {f" &bull; {variant_str}" if variant_str else ""}</span>
          </td>
          <td style="padding: 16px 0; vertical-align: top; text-align: right; font-weight: 700; color: #1e293b; font-size: 14px;">
            ₹{float(item.unit_price * item.quantity):,.2f}
          </td>
        </tr>
        """

    items_table_html = f"""
    <table border="0" cellpadding="0" cellspacing="0" width="100%" style="margin-top: 24px; border-top: 1px solid #e2e8f0;">
      {items_rows_html}
      <tr>
        <td colspan="2" style="padding: 20px 0 0; font-weight: 700; color: #64748b; font-size: 14px;">{"Total Collectable" if order.payment_method.lower() == "cod" else "Total Paid"}</td>
        <td style="padding: 20px 0 0; text-align: right; font-weight: 800; color: #1e293b; font-size: 18px;">{total_formatted}</td>
      </tr>
    </table>
    """

    order_details_html = f"""
    <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px; margin-top: 28px;">
      <table border="0" cellpadding="0" cellspacing="0" width="100%" style="font-size: 13px; color: #475569;">
        <tr>
          <td style="padding-bottom: 8px; width: 120px; font-weight: 600;">Order Reference</td>
          <td style="padding-bottom: 8px; font-family: monospace; font-size: 14px; font-weight: 700; color: #1e293b;">#{order.order_ref}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Delivery Address</td>
          <td style="padding-bottom: 8px; line-height: 1.4;">{order.delivery_address}</td>
        </tr>
      </table>
    </div>
    """

    content_html = f"""
    <p style="margin-top: 0;">Hi {order.customer_name},</p>
    <p>Exciting news! Your custom handcrafted items have been dispatched and are on their way to you.</p>
    {delivery_box_html}
    {payment_notice_html}
    <h3 style="font-size: 16px; font-weight: 700; color: #1e293b; margin: 32px 0 0;">Shipped Items</h3>
    {items_table_html}
    {order_details_html}
    <p style="margin-top: 32px; margin-bottom: 0;">We hope you love your unique hand-crafted art! Thank you for choosing Kurv.</p>
    """

    html = _build_html_template("Order Dispatched! 🚚", content_html)
    subject = f"🚚 Your order {order.order_ref} is on the way! — Kurv Kreatives"

    _send(order.customer_email, subject, body_text, html)

def send_order_delivered(order) -> None:
    """Notify the customer that their order has been delivered."""
    total_formatted = f"₹{float(order.total_amount):,.2f}"

    body_text = f"""Hi {order.customer_name},

Great news! Your order has been delivered. We hope you love your custom creation!

Order Reference : {order.order_ref}
Delivery Address: {order.delivery_address}

If you have any issues or questions, please reach out to us.
We'd also love to see your order — tag us on Instagram!

Thank you for choosing Kurv Kreatives 🎨
— The Kurv Team"""

    delivered_box_html = f"""
    <div style="background-color: #f0fdf4; border: 1.5px solid #86efac; border-radius: 12px; padding: 18px; margin: 24px 0; color: #14532d; font-size: 14px; line-height: 1.5;">
      <strong style="display: block; font-size: 15px; margin-bottom: 6px; color: #166534;">✅ Order Delivered!</strong>
      Your package has been delivered. We hope everything looks exactly as you imagined.
      <br/><br/>
      <div style="font-size: 13px; color: #15803d; font-weight: 600;">🎨 Show us your order — tag us on Instagram!</div>
    </div>
    """

    order_details_html = f"""
    <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px; margin-top: 28px;">
      <table border="0" cellpadding="0" cellspacing="0" width="100%" style="font-size: 13px; color: #475569;">
        <tr>
          <td style="padding-bottom: 8px; width: 120px; font-weight: 600;">Order Reference</td>
          <td style="padding-bottom: 8px; font-family: monospace; font-size: 14px; font-weight: 700; color: #1e293b;">#{order.order_ref}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Delivery Address</td>
          <td style="padding-bottom: 8px; line-height: 1.4;">{order.delivery_address}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Total</td>
          <td style="padding-bottom: 8px; font-weight: 700; color: #1e293b;">{total_formatted}</td>
        </tr>
      </table>
    </div>
    """

    content_html = f"""
    <p style="margin-top: 0;">Hi {order.customer_name},</p>
    <p>Your custom Kurv Kreatives order has been <strong>delivered</strong>! 🎉 We hope you're absolutely thrilled with your one-of-a-kind piece.</p>
    {delivered_box_html}
    {order_details_html}
    <p style="margin-top: 32px; margin-bottom: 0;">Thank you so much for supporting independent art. We can't wait to create something special for you again! 🙏</p>
    """

    html = _build_html_template("Your Order Has Arrived! 🎉", content_html)
    subject = f"🎉 Your order {order.order_ref} has been delivered — Kurv Kreatives"
    _send(order.customer_email, subject, body_text, html)


# ─── Custom Email Trigger ───────────────────────────────────────────────────

def send_custom_email(to_email: str, subject: str, body: str) -> None:
    """Send an arbitrary custom email via Resend in prod, or print to console in dev."""
    env = current_app.config.get('ENV', 'development')
    api_key = os.environ.get('RESEND_API_KEY')
    from_email = os.environ.get('MAIL_SENDER', 'Kurv Kreatives <contact@dev-gera.tech>')

    if env == 'production' and api_key:
        _send_via_resend(api_key, from_email, to_email, subject, body)
        current_app.logger.info(f'[email] Sent custom email "{subject}" to {to_email} via Resend')
    else:
        # Dev preview
        print('\n' + '═' * 60)
        print(f'[CUSTOM EMAIL — DEV/FALLBACK PREVIEW]')
        print(f'  From   : {from_email}')
        print(f'  To     : {to_email}')
        print(f'  Subject: {subject}')
        print('─' * 60)
        print(body)
        print('═' * 60 + '\n')


def get_admin_notification_emails() -> list:
    """Retrieve the list of admin emails to notify about new orders."""
    from models import SiteSetting
    import json
    setting = SiteSetting.query.filter_by(key='admin_order_emails').first()
    if not setting:
        return []
    try:
        emails = json.loads(setting.value)
        if isinstance(emails, list):
            return emails
        return []
    except Exception:
        return []


def send_admin_new_order_alert(order, admin_emails: list) -> None:
    """Notify admins that a new order has been placed on the site."""
    if not admin_emails:
        return

    items_str = ", ".join(f"{i.product_name} × {i.quantity}" for i in order.items)
    total_formatted = f"₹{float(order.total_amount):,.2f}"
    payment_method_str = order.payment_method.upper()

    subject = f"🔔 New Order Placed: #{order.order_ref} — Kurv Kreatives"
    
    body_text = f"""Hi Admin,

A new order has been placed on the website!

Order Details:
Order Reference : #{order.order_ref}
Customer Name   : {order.customer_name}
Customer Email  : {order.customer_email}
Customer Phone  : {order.customer_phone or 'N/A'}
Delivery Address: {order.delivery_address}
Payment Method  : {payment_method_str}
Total Amount    : {total_formatted}

Items:
{items_str}

Please review this order in the admin dashboard:
{current_app.config.get('FRONTEND_URL', 'http://localhost:5173')}/admin

— The Kurv System"""

    # HTML Version
    items_rows_html = ""
    for item in order.items:
        image_url = None
        if item.product and item.product.images:
            image_url = item.product.images[0].url
        if not image_url:
            image_url = "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=150&auto=format&fit=crop"
            
        variant_str = f"Size: {item.size} | Color: {item.color}" if item.size or item.color else ""
        
        items_rows_html += f"""
        <tr style="border-bottom: 1px solid #f1f5f9;">
          <td style="padding: 16px 0; width: 64px; vertical-align: top;">
            <img src="{image_url}" alt="{item.product_name}" style="width: 56px; height: 56px; object-fit: cover; border-radius: 8px; border: 1px solid #e2e8f0; display: block;" />
          </td>
          <td style="padding: 16px 12px; vertical-align: top;">
            <strong style="color: #1e293b; font-size: 14px; display: block;">{item.product_name}</strong>
            <span style="font-size: 12px; color: #64748b; display: block; margin-top: 2px;">Qty: {item.quantity} {f" &bull; {variant_str}" if variant_str else ""}</span>
          </td>
          <td style="padding: 16px 0; vertical-align: top; text-align: right; font-weight: 700; color: #1e293b; font-size: 14px;">
            ₹{float(item.unit_price * item.quantity):,.2f}
          </td>
        </tr>
        """

    items_table_html = f"""
    <table border="0" cellpadding="0" cellspacing="0" width="100%" style="margin-top: 24px; border-top: 1px solid #e2e8f0;">
      {items_rows_html}
      <tr>
        <td colspan="2" style="padding: 20px 0 0; font-weight: 700; color: #64748b; font-size: 14px;">Total Amount</td>
        <td style="padding: 20px 0 0; text-align: right; font-weight: 800; color: #1e293b; font-size: 18px;">{total_formatted}</td>
      </tr>
    </table>
    """

    order_details_html = f"""
    <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px; margin-top: 28px;">
      <table border="0" cellpadding="0" cellspacing="0" width="100%" style="font-size: 13px; color: #475569;">
        <tr>
          <td style="padding-bottom: 8px; width: 120px; font-weight: 600;">Customer Name</td>
          <td style="padding-bottom: 8px; color: #1e293b;">{order.customer_name}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Customer Email</td>
          <td style="padding-bottom: 8px; color: #1e293b;">{order.customer_email}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Customer Phone</td>
          <td style="padding-bottom: 8px; color: #1e293b;">{order.customer_phone or 'N/A'}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Delivery Address</td>
          <td style="padding-bottom: 8px; line-height: 1.4; color: #1e293b;">{order.delivery_address}</td>
        </tr>
        <tr>
          <td style="padding-bottom: 8px; font-weight: 600;">Payment Method</td>
          <td style="padding-bottom: 8px; text-transform: uppercase; font-weight: 700; color: #1e293b;">{payment_method_str}</td>
        </tr>
      </table>
    </div>
    """

    content_html = f"""
    <p style="margin-top: 0; font-size: 16px; font-weight: 600; color: #1e293b;">A new order has been placed on the site.</p>
    <p>Please review the order details below and manage it in the admin dashboard.</p>
    
    <div style="background-color: #eff6ff; border: 1.5px solid #bfdbfe; border-radius: 12px; padding: 18px; margin: 24px 0; color: #1e3a8a;">
      Order Reference: <strong style="font-family: monospace; font-size: 16px; color: #1e293b;">#{order.order_ref}</strong>
    </div>

    <h3 style="font-size: 16px; font-weight: 700; color: #1e293b; margin: 32px 0 0;">Customer & Delivery Info</h3>
    {order_details_html}

    <h3 style="font-size: 16px; font-weight: 700; color: #1e293b; margin: 32px 0 0;">Ordered Items</h3>
    {items_table_html}
    """

    html = _build_html_template("New Order Notification 🔔", content_html)

    for email in admin_emails:
        _send(email.strip(), subject, body_text, html)

