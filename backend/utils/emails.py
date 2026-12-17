import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
import requests

load_dotenv()

def send_email(subject: str, body: str, to_email: str) -> None:
    """
    Send an email using Gmail's SMTP server.
    """
    EMAIL = os.getenv("EMAIL")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

    if not EMAIL or not EMAIL_PASSWORD:
        raise ValueError("Email and password must be set in environment variables.")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = to_email
    msg.set_content(body)

    with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
        smtp.ehlo()
        smtp.starttls()
        smtp.login(EMAIL, EMAIL_PASSWORD)
        smtp.send_message(msg)


def send_email_via_brevo(subject: str="Test Email", 
                         body: str="<p>This is a test email sent using the Brevo API.</p>", 
                         to_email: str="kip.csignaux@csignaux.com") -> None:
    """
    Send an email using Brevo's SMTP server.
    """
    print("Sending email via Brevo API...")
    EMAIL = os.getenv("EMAIL")

    API_KEY = os.getenv("BREVO_API_KEY", "BREVO_API_KEY")
    print(API_KEY)
    url = "https://api.brevo.com/v3/smtp/email"
    payload = {
        "sender": {"name":"KIP", "email": EMAIL},
        "to": [{"email": to_email, "name":"Recipient"}],
        "subject": subject if subject else "Test Email",
        "htmlContent": body if body else "<p>This is a test email sent using the Brevo API.</p>",
    }
    headers = {
        "accept": "application/json",
        "api-key": API_KEY,
        "content-type": "application/json"
    }

    print("sending")
    r = requests.post(url, json=payload, headers=headers)
    print("Response from Brevo API:", r.status_code, r.text)
    print(r.status_code, r.text)


if __name__ == "__main__":
    """EMAIL = os.getenv("EMAIL")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
    if EMAIL and EMAIL_PASSWORD:
        # 1) Build the message
        print("Building the email message...")
        msg = EmailMessage()
        msg["Subject"] = "Hello from Python"
        msg["From"] = EMAIL
        msg["To"] = "kip.csignaux@gmail.com"
        msg.set_content("This is a test email sent from Python via Gmail SMTP.")

        # 2) Connect & authenticate
        print("Connecting to the SMTP server...")
        smtp = smtplib.SMTP("smtp.gmail.com", 25)
        smtp.ehlo()
        smtp.starttls()
        smtp.login(EMAIL, EMAIL_PASSWORD)  # Use an app password if 2FA is enabled

        # 3) Send!
        print("Sending the email...")
        smtp.send_message(msg)
        smtp.quit()

        print("Email sent successfully!")"""
    # Example usage
    body = f"""<!DOCTYPE html>
<html>
  <body
    style="
      margin: 0;
      padding: 0;
      font-family: Arial, sans-serif;
      background: #f8f8f8;
    "
  >
    <table
      align="center"
      cellpadding="0"
      cellspacing="0"
      width="100%"
      style="
        max-width: 480px;
        background: #fff;
        border-radius: 8px;
        box-shadow: 0 2px 12px rgba(0, 91, 142, 0.08);
        margin: 40px auto;
      "
    >
      <tr>
        <td
          style="
            background: #005b8e;
            padding: 28px 0;
            text-align: center;
            border-radius: 8px 8px 0 0;
          "
        >
          <h1
            style="
              color: #fff;
              margin: 0;
              font-size: 1.5rem;
              letter-spacing: 1px;
            "
          >
            Bienvenue sur {{ platform_name }}
          </h1>
        </td>
      </tr>
      <tr>
        <td style="padding: 32px 28px 18px 28px; color: #333">
          <h2 style="color: #005b8e; margin: 0 0 18px 0; font-size: 1.2rem">
            Validation de votre adresse e-mail
          </h2>
          <p style="margin: 0 0 16px 0">Bonjour {{ user_name }},</p>
          <p style="margin: 0 0 18px 0">
            Merci de vous être inscrit(e) sur {{ platform_name }}.<br />
            Afin de finaliser votre inscription, veuillez valider votre adresse
            e-mail en cliquant sur le bouton ci-dessous&nbsp;:
          </p>
          <div style="text-align: center; margin: 22px 0">
            <a
              href="{{ url }}"
              style="
                display: inline-block;
                padding: 12px 30px;
                background: #005b8e;
                color: #fff;
                border-radius: 4px;
                text-decoration: none;
                font-weight: bold;
                font-size: 1.05rem;
              "
            >
              Valider mon e-mail
            </a>
          </div>
          <p style="margin: 0 0 10px 0; font-size: 0.98rem">
            Si vous n’êtes pas à l’origine de cette inscription, veuillez
            ignorer ce message.
          </p>
        </td>
      </tr>
      <tr>
        <td
          style="
            padding: 18px 28px 18px 28px;
            background: #f3f7fa;
            border-radius: 0 0 8px 8px;
            text-align: center;
            font-size: 0.93rem;
            color: #8c99a5;
          "
        >
          &copy; {{ year }} {{ platform_name }} &mdash; Tous droits réservés.
        </td>
      </tr>
    </table>
  </body>
</html>"""
    send_email_via_brevo("Test Email", body, "kip.csignaux@gmail.com")
