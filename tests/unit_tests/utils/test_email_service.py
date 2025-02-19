import smtplib
import pytest
from email import message_from_string
from app.utils import email_service
from app.utils.config import settings

class FakeSMTP:
    """
    Classe factice pour simuler le comportement de smtplib.SMTP.
    """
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

def test_send_email_success(monkeypatch, capsys):
    """
    Vérifie que send_email fonctionne correctement en mode succès.
    """
    fake_smtp = FakeSMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
    monkeypatch.setattr(smtplib, "SMTP", lambda server, port: fake_smtp)

    subject = "Test Email"
    body = "Ceci est un email de test."
    recipient = "test@example.com"

    email_service.send_email(subject, body, recipient)

    # Vérification des appels
    assert fake_smtp.started_tls, "La méthode starttls() doit être appelée."
    assert fake_smtp.logged_in, "La méthode login() doit être appelée."
    assert len(fake_smtp.sent_emails) == 1, "sendmail() doit être appelée une fois."
    sender, rec, message = fake_smtp.sent_emails[0]
    assert sender == settings.SMTP_EMAIL, "L'expéditeur doit correspondre à settings.SMTP_EMAIL."
    assert rec == recipient, "Le destinataire doit correspondre."
    assert subject in message, "Le sujet doit figurer dans le contenu de l'email."

    captured = capsys.readouterr().out
    assert "✅ Email envoyé à" in captured

def test_send_email_failure(monkeypatch, capsys):
    """
    Simule un échec lors de l'envoi d'email et vérifie que l'exception est gérée.
    """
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

    email_service.send_email(subject, body, recipient)
    captured = capsys.readouterr().out
    assert "❌ Erreur lors de l'envoi de l'email" in captured

def test_send_password_reset_email(monkeypatch, capsys):
    """
    Vérifie que send_password_reset_email construit le bon email et appelle la fonction générale d'envoi d'email.
    """
    fake_smtp = FakeSMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
    monkeypatch.setattr(smtplib, "SMTP", lambda server, port: fake_smtp)

    # Pour un reset de mot de passe, fixer le HOST pour un lien prévisible
    monkeypatch.setattr(settings, "HOST", "http://localhost")

    test_email = "user@example.com"
    test_token = "abc123"

    email_service.send_password_reset_email(test_email, test_token)

    # Vérifier qu'un email a été envoyé
    assert len(fake_smtp.sent_emails) == 1, "Un email doit être envoyé."
    sender, recipient, message = fake_smtp.sent_emails[0]
    assert sender == settings.SMTP_EMAIL, "L'expéditeur doit être settings.SMTP_EMAIL."
    assert recipient == test_email, "Le destinataire doit correspondre au test_email."

    # Décodage du message pour vérifier le lien de réinitialisation
    msg_obj = message_from_string(message)
    payload = msg_obj.get_payload(decode=True).decode("utf-8")
    expected_link = f"http://localhost/reset-password?token={test_token}"
    assert expected_link in payload, "Le lien de réinitialisation doit être présent dans l'email."

    captured = capsys.readouterr().out
    assert "✅ Email de récupération envoyé à" in captured or "✅ Email envoyé à" in captured
