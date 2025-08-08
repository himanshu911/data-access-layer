class EmailClient:
    """
    A simple abstraction over an email‐sending service.
    Replace the `send_welcome_email` body with real SMTP or API calls.
    """
    async def send_welcome_email(self, email: str, name: str) -> None:
        # TODO: hook into SMTP or external email API
        print(f"[EmailClient] Sending welcome email to {name} <{email}>")
