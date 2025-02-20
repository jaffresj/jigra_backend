import smtplib
import pytest
from email import message_from_string
from app.utils import email_service
from app.utils.config import settings
from email.mime.text import MIMEText

class FakeSMTP:
    """ Classe factice pour simuler smtplib.SMTP. """
    def __init__(self, server, port):
        self.server = server
        self.port = port
        self.started_tls = False
        self.logged_in = False
        self.sent_emails = []

    def starttls(self):
        self.started_tls = True

    def login(self, email, password):
        self.logged_in = True

    def sendmail(self, sender, recipient, message):
        self.sent_emails.append((sender, recipient, message))

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, traceback):
        pass

def test_send_email_success(monkeypatch, caplog):
    """ Vérifie que send_email fonctionne correctement et logge le succès. """
    fake_smtp = FakeSMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
    monkeypatch.setattr(smtplib, "SMTP", lambda server, port: fake_smtp)

    subject = "Test Email"
    body = "Ceci est un email de test."
    recipient = "test@example.com"
    sender = settings.SMTP_EMAIL  # Ajout de l'expéditeur

    email_service.send_email(subject, body, recipient, sender)

    # Vérification des appels SMTP
    assert fake_smtp.started_tls, "starttls() doit être appelée."
    assert fake_smtp.logged_in, "login() doit être appelée."
    assert len(fake_smtp.sent_emails) == 1, "sendmail() doit être appelée une fois."

    sender_sent, recipient_sent, message = fake_smtp.sent_emails[0]
    assert sender_sent == sender, "L'expéditeur doit être settings.SMTP_EMAIL."
    assert recipient_sent == recipient, "Le destinataire doit correspondre."

    msg_obj = message_from_string(message)
    payload = msg_obj.get_payload(decode=True).decode("utf-8")
    assert body in payload, "Le corps de l'email doit être correct."
    
    # Vérification des logs
    assert f"✅ Email envoyé à {recipient}" in caplog.text

def test_send_email_failure(monkeypatch, caplog):
    """ Simule un échec d'envoi d'email et vérifie que l'erreur est loggée. """
    class FakeSMTPFailure:
        def __init__(self, server, port):
            pass
        def starttls(self):
            pass
        def login(self, email, password):
            raise Exception("Échec du login")
        def sendmail(self, sender, recipient, message):
            pass
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc_val, traceback):
            pass

    monkeypatch.setattr(smtplib, "SMTP", lambda server, port: FakeSMTPFailure(server, port))

    subject = "Email en échec"
    body = "Ce message doit échouer."
    recipient = "fail@example.com"
    sender = settings.SMTP_EMAIL  # Ajout de l'expéditeur

    with pytest.raises(Exception, match="Échec du login"):
        email_service.send_email(subject, body, recipient, sender)

    # Vérification des logs
    assert "❌ Erreur lors de l'envoi de l'email" in caplog.text

def test_send_password_reset_email(monkeypatch, caplog):
    """ Vérifie que send_password_reset_email génère bien un email de reset. """
    fake_smtp = FakeSMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
    monkeypatch.setattr(smtplib, "SMTP", lambda server, port: fake_smtp)

    # S'assurer que l'URL de base est bien définie
    monkeypatch.setattr(settings, "HOST", "http://localhost")

    test_email = "user@example.com"
    test_token = "abc123"
    reset_url = f"{settings.HOST}/reset-password"

    email_service.send_password_reset_email(test_email, test_token, reset_url)

    assert len(fake_smtp.sent_emails) == 1, "Un email doit être envoyé."
    sender, recipient, message = fake_smtp.sent_emails[0]
    assert sender == settings.SMTP_EMAIL, "L'expéditeur doit être settings.SMTP_EMAIL."
    assert recipient == test_email, "Le destinataire doit être correct."

    msg_obj = message_from_string(message)
    payload = msg_obj.get_payload(decode=True).decode("utf-8")

    expected_link = f"{reset_url}?token={test_token}"
    assert expected_link in payload, f"Le lien de reset doit être correct. Attendu: {expected_link}, Reçu: {payload}"

    # Vérification des logs
    assert f"✅ Email envoyé à {test_email}" in caplog.text
