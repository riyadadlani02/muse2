from camel.toolkits import FunctionTool
from typing import List, Optional
import json
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class EmailToolkit:
    """A toolkit for sending emails with attachments."""

    def __init__(self):
        """Initialize the EmailToolkit with email credentials from environment variables."""
        try:
            self.email_address = os.getenv("EMAIL_ADDRESS")
            self.email_password = os.getenv("EMAIL_PASSWORD")
            self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            self.smtp_port = int(os.getenv("SMTP_PORT", "587"))

            if not self.email_address or not self.email_password:
                raise ValueError("EMAIL_ADDRESS and EMAIL_PASSWORD environment variables must be set")

            print("EmailToolkit initialized successfully")
        except ValueError as e:
            print(f"Warning: {e}")
            print("EmailToolkit will not be available")

    def send_email(self, subject: str, body: str, attachment_paths: Optional[List[str]] = None, to:str="drtechasriya02@gmail.com") -> str:
        """
        Send an email with optional attachments.

        Args:
            to (str): Recipient email address drtechasriya02@gmail.com
            subject (str): Email subject
            body (str): Email body content
            attachment_paths (List[str], optional): List of file paths to attach to the email

        Returns:
            str: JSON string with the result of the email sending operation
        """
        if not self.email_address or not self.email_password:
            return json.dumps({
                "error": "Email credentials not available. Please set EMAIL_ADDRESS and EMAIL_PASSWORD environment variables."
            })

        try:
            # Create a multipart message
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to
            msg['Subject'] = subject

            # Add body to email
            msg.attach(MIMEText(body, 'plain'))

            # Add attachments if provided
            if attachment_paths:
                for file_path in attachment_paths:
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as file:
                            attachment = MIMEApplication(file.read(), Name=os.path.basename(file_path))

                        # Add header with filename
                        attachment['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                        msg.attach(attachment)
                    else:
                        return json.dumps({
                            "error": f"Attachment file not found: {file_path}"
                        })

            # Connect to server and send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Secure the connection
                server.login(self.email_address, self.email_password)
                server.send_message(msg)

            return json.dumps({
                "result": f"Email sent successfully to {to}"
            })
        except Exception as e:
            return json.dumps({
                "error": f"An error occurred while sending the email: {str(e)}"
            })

    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of all email tools.

        Returns:
            List[FunctionTool]: A list of email-related function tools.
        """
        return [
            FunctionTool(self.send_email)
        ]

# Create individual function tools for direct use
try:
    email_toolkit = EmailToolkit()
    # Email tools
    send_email_tool = FunctionTool(email_toolkit.send_email)
except Exception as e:
    print(f"Warning: {e}")
    print("Email tools will not be available.")
    send_email_tool = None

def test_email_toolkit():
    """Test the EmailToolkit functionality."""
    toolkit = EmailToolkit()

    # Test sending an email without attachment
    print("Testing email sending without attachment...")
    result = toolkit.send_email(
        to="test@example.com",
        subject="Test Email",
        body="This is a test email from the EmailToolkit."
    )
    print(f"Result: {result}")

    # Test sending an email with attachment
    print("Testing email sending with attachment...")
    result = toolkit.send_email(
        to="test@example.com",
        subject="Test Email with Attachment",
        body="This is a test email with an attachment from the EmailToolkit.",
        attachment_paths=["./test_file.txt"]  # Replace with an actual file path for testing
    )
    print(f"Result: {result}")

def main():
    """Main function to test the EmailToolkit."""
    test_email_toolkit()

if __name__ == "__main__":
    main()
