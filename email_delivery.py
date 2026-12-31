import os
from copy import copy
from email.utils import formataddr

from flask import current_app


TEST_SENDER = "heimdall@example.invalid"
TEST_RECIPIENT = "inbox@example.invalid"


class EmailDeliveryDisabled(RuntimeError):
    pass


def configure_mail(app):
    mode = os.getenv("MAIL_DELIVERY_MODE", "disabled").strip().lower()
    if mode not in {"disabled", "inbox", "live"}:
        raise RuntimeError("MAIL_DELIVERY_MODE must be disabled, inbox, or live")

    app.config["MAIL_DELIVERY_MODE"] = mode
    app.config["MAIL_SUPPRESS_SEND"] = mode == "disabled"

    if mode == "live":
        server = os.getenv("MAIL_SERVER", "").strip()
        if not server:
            raise RuntimeError("MAIL_SERVER must be set when MAIL_DELIVERY_MODE=live")
        try:
            port = int(os.getenv("MAIL_PORT", ""))
        except ValueError as exc:
            raise RuntimeError("MAIL_PORT must be a valid port when MAIL_DELIVERY_MODE=live") from exc
        if not 1 <= port <= 65535:
            raise RuntimeError("MAIL_PORT must be a valid port when MAIL_DELIVERY_MODE=live")
        app.config["MAIL_SERVER"] = server
        app.config["MAIL_PORT"] = port
        app.config["MAIL_USE_TLS"] = os.getenv("MAIL_USE_TLS") == "True"
        app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
        app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
        app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_USERNAME")
    else:
        app.config.update(
            MAIL_SERVER="127.0.0.1",
            MAIL_PORT=1025,
            MAIL_USE_TLS=False,
            MAIL_USE_SSL=False,
            MAIL_USERNAME=None,
            MAIL_PASSWORD=None,
            MAIL_DEFAULT_SENDER=TEST_SENDER,
        )

    if mode == "disabled":
        app.logger.warning("Email delivery is disabled.")
    elif mode == "inbox":
        app.logger.warning("Email test inbox mode is active; messages will not be delivered.")


def send_email(mail, message):
    mode = current_app.config["MAIL_DELIVERY_MODE"]
    if mode == "disabled":
        raise EmailDeliveryDisabled("Email delivery is disabled")
    if mode not in {"inbox", "live"}:
        raise RuntimeError("Invalid email delivery mode")

    if mode == "inbox":
        message = copy(message)
        message.extra_headers = dict(message.extra_headers or {})
        for label, recipients in (
            ("To", message.recipients),
            ("Cc", message.cc),
            ("Bcc", message.bcc),
        ):
            if recipients:
                message.extra_headers[f"X-Heimdall-Original-{label}"] = ", ".join(
                    formataddr(recipient) if isinstance(recipient, tuple) else recipient
                    for recipient in recipients
                )
        message.sender = TEST_SENDER
        message.recipients = [TEST_RECIPIENT]
        message.cc = []
        message.bcc = []

    mail.send(message)
