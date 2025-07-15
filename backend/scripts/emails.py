import smtplib
from email.message import EmailMessage

# 1) Build the message
print("Building the email message...")
msg = EmailMessage()
msg["Subject"] = "Hello from Python"
msg["From"] = "ayman.doukali@csignaux.com"
msg["To"] = "ayman.doukali@csignaux.com"
msg.set_content("This is a test email sent from Python via Outlook SMTP.")

# 2) Connect & authenticate
print("Connecting to the SMTP server...")
smtp = smtplib.SMTP("smtp.office365.com", 587)
smtp.ehlo()
smtp.starttls()
smtp.login("ayman.doukali@csignaux.com", "ArkCsee@2025!!!")

# 3) Send!
print("Sending the email...")
smtp.send_message(msg)
smtp.quit()

print("Email sent successfully!")
