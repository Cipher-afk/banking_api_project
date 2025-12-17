from fastapi_mail import FastMail, MessageSchema, MessageType, ConnectionConfig
from config import settings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

config = ConnectionConfig(
    MAIL_FROM="ajaokudos34@gmail.com",
    MAIL_SSL_TLS=True,
    MAIL_STARTTLS=False,
    MAIL_USERNAME="ajaokudos34@gmail.com",
    MAIL_FROM_NAME="Kupay",
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    TEMPLATE_FOLDER=Path(BASE_DIR, "templates"),
)
mail = FastMail(config=config)


def create_message(recipents: list[str], subject: str, body: str):
    message = MessageSchema(
        recipients=recipents, subject=subject, body=body, subtype=MessageType.html
    )
    return message
