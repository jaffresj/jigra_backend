import logging
import smtplib
from email.mime.text import MIMEText
from typing import Optional

from app.utils.config import settings

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def send_email(
    subject: str, body: str, recipient: str, sender: Optional[str] = None, subtype: str = "plain"
):
    """
    Fonction généraliste pour envoyer un email.

    :param subject: Sujet de l'email.
    :param body: Contenu de l'email.
    :param recipient: Adresse email du destinataire.
    :param sender: Adresse email de l'expéditeur (si None, utilise settings.SMTP_EMAIL).
    :param subtype: Type de contenu du message (ex: "plain" ou "html").
    :raises Exception: Si l'envoi échoue.
    """
    if not settings.SMTP_EMAIL or not settings.SMTP_PASSWORD:
        raise ValueError("SMTP_EMAIL ou SMTP_PASSWORD est manquant dans la configuration.")

    if sender is None:
        sender = settings.SMTP_EMAIL

    msg = MIMEText(body, subtype)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient

    try:
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_EMAIL, settings.SMTP_PASSWORD)
            server.sendmail(sender, recipient, msg.as_string())
            logger.info(f"✅ Email envoyé à {recipient}")
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'envoi de l'email : {e}")
        raise  # Relance l'exception pour que le test la capture


def send_password_reset_email(email: str, token: str, url: str = f"{settings.HOST}/reset-password"):
    """
    Envoie un email de récupération de mot de passe contenant un lien avec un token.

    :param email: Adresse email du destinataire.
    :param token: Jeton de réinitialisation de mot de passe.
    :raises Exception: Si l'envoi échoue.
    """
    subject = "Réinitialisation de votre mot de passe"
    reset_link = f"{url}?token={token}"
    body = f"Cliquez sur le lien suivant pour réinitialiser votre mot de passe : {reset_link}"

    send_email(subject, body, email)
