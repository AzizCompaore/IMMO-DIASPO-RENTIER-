from datetime import timedelta
from html import escape

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from apps.questionnaires.models import RequestNotification, SessionStatus
from apps.questionnaires.schema import ALL_FIELDS, REQUIRED_BY_STEP, STEP_LABELS

FIELD_LABELS = {
    "country": "Pays de résidence", "otherCountry": "Autre pays", "employment": "Situation professionnelle",
    "family": "Situation familiale", "housing": "Logement", "income": "Revenus mensuels nets",
    "savings": "Épargne", "budget": "Montant à financer", "deposit": "Apport",
    "horizon": "Délai d'acquisition", "first": "Prénom", "last": "Nom",
    "whatsapp": "Téléphone WhatsApp", "email": "E-mail", "consent": "Consentement",
}


def _display(value):
    if value is True:
        return "Oui"
    if value is False:
        return "Non"
    return str(value) if value not in (None, "") else "—"


def _format_date(value):
    return timezone.localtime(value).strftime("%d/%m/%Y à %H:%M") if value else "—"


def _section(title, rows):
    text = [title, "-" * len(title)]
    text.extend(f"{label} : {value}" for label, value in rows)
    html_rows = "".join(
        f"<tr><th scope=\"row\">{escape(str(label))}</th>"
        f"<td>{escape(str(value)).replace('\n', '<br>')}</td></tr>"
        for label, value in rows
    )
    html = (
        f"<h2 style=\"color:#143b32;font-size:17px;margin:24px 0 8px\">{escape(title)}</h2>"
        "<table style=\"border-collapse:collapse;width:100%;font-size:14px\">"
        f"{html_rows}</table>"
    )
    return "\n".join(text), html


def _notification_content(session):
    prospect = session.prospect
    answers = {response.field: response.value == "true" if response.field == "consent"
               else response.value for response in session.responses.all()}
    if prospect:
        contact_rows = [
            ("Nom complet", prospect.full_name),
            ("E-mail", prospect.email),
            ("Téléphone WhatsApp", prospect.phone),
            ("Statut commercial", prospect.get_commercial_status_display()),
        ]
    else:
        contact_rows = [(FIELD_LABELS[field], _display(answers.get(field)))
                        for field in ("first", "last", "email", "whatsapp")]

    answer_rows = [(FIELD_LABELS[field], _display(answers.get(field))) for field in ALL_FIELDS]
    missing_rows = [
        (f"Étape {step + 1} — {FIELD_LABELS[field]}", "Non renseigné")
        for step, fields in REQUIRED_BY_STEP.items()
        for field in fields
        if answers.get(field) in (None, "", False)
    ] or [("Champs obligatoires", "Aucun champ manquant.")]
    session_rows = [
        ("Référence", str(session.pk)),
        ("Statut du questionnaire", session.get_status_display()),
        ("Progression", f"{session.progress_percent} %"),
        ("Étape actuelle", f"{session.current_step + 1}/4 — {STEP_LABELS[session.current_step]}"),
        ("Dernière étape terminée",
         "Aucune" if session.last_completed_step < 0 else str(session.last_completed_step + 1)),
        ("Début", _format_date(session.started_at)),
        ("Dernière activité", _format_date(session.last_activity_at)),
        ("Soumis le", _format_date(session.submitted_at)),
    ]
    utm_rows = [(field.removeprefix("utm_").replace("_", " ").capitalize(),
                 _display(getattr(session, field))) for field in (
                     "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term")]
    consent_rows = [
        (f"{consent.purpose} — texte {consent.text_version}",
         f"Accordé le {_format_date(consent.given_at)}"
         + (f" — retiré le {_format_date(consent.withdrawn_at)}" if consent.withdrawn_at else ""))
        for consent in prospect.consents.all()
    ] if prospect else []
    if not consent_rows:
        consent_rows = [("Consentement", "Aucun consentement enregistré.")]
    notes_rows = [("Notes internes", prospect.internal_notes or "Aucune note interne.")] if prospect else [
        ("Notes internes", "Aucun prospect enregistré.")
    ]
    timeline_rows = [
        (_format_date(event.created_at),
         f"{event.get_type_display()}"
         + (f" — étape {event.step + 1}" if event.step is not None else ""))
        for event in session.events.all()
    ] or [("Chronologie", "Aucun événement enregistré.")]

    sections = [
        _section("Coordonnées", contact_rows),
        _section("Réponses du questionnaire", answer_rows),
        _section("Réponses obligatoires manquantes", missing_rows),
        _section("Informations de la session", session_rows),
        _section("Consentement", consent_rows),
        _section("Suivi commercial", notes_rows),
        _section("Origine de la demande", utm_rows),
        _section("Chronologie", timeline_rows),
    ]
    admin_url = f"{settings.IMMO_PUBLIC_URL}/admin/sessions/{session.pk}"
    text = (
        "Nouvelle demande d’éligibilité IMMO DIASPO\n"
        "Les informations personnelles et financières ci-dessous sont confidentielles.\n\n"
        + "\n\n".join(section[0] for section in sections)
        + f"\n\nFiche dans l’administration : {admin_url}\n"
    )
    html = (
        "<!doctype html><html lang=\"fr\"><body style=\"margin:0;background:#f4f7f5;"
        "font-family:Arial,Helvetica,sans-serif;color:#24332d\">"
        "<main style=\"max-width:760px;margin:24px auto;padding:24px;background:#fff;"
        "border:1px solid #dce4e0;border-radius:10px\">"
        "<h1 style=\"color:#143b32;font-size:22px;margin-top:0\">Nouvelle demande d’éligibilité</h1>"
        "<p>IMMO DIASPO — les informations personnelles et financières ci-dessous sont confidentielles.</p>"
        + "".join(section[1] for section in sections)
        + f"<p style=\"margin-top:24px\"><a href=\"{escape(admin_url, quote=True)}\" "
        "style=\"display:inline-block;background:#143b32;color:#fff;padding:12px 18px;"
        "border-radius:5px;text-decoration:none\">Ouvrir la fiche dans l’administration</a></p>"
        "<p style=\"font-size:12px;color:#68736f\">Message automatique — merci de ne pas répondre.</p>"
        "</main></body></html>"
    )
    return text, html


class Command(BaseCommand):
    help = "Envoie les alertes des nouvelles demandes, avec reprise après panne SMTP."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=10)

    def handle(self, *args, **options):
        if not settings.IMMO_NOTIFICATION_ENABLED:
            return
        if not settings.IMMO_NOTIFICATION_RECIPIENT or not settings.DEFAULT_FROM_EMAIL:
            raise CommandError("Destinataire ou expéditeur IMMO absent.")
        sent, failed = 0, 0
        for _ in range(max(1, min(options["limit"], 50))):
            with transaction.atomic():
                item = (RequestNotification.objects.select_for_update(skip_locked=True)
                        .filter(sent_at__isnull=True, next_attempt_at__lte=timezone.now(),
                                session__status=SessionStatus.SUBMITTED)
                        .order_by("next_attempt_at", "pk").first())
                if item is None:
                    break
                item.attempts += 1
                text, html = _notification_content(item.session)
                message = EmailMultiAlternatives(
                    subject="IMMO DIASPO — Nouvelle demande d’éligibilité",
                    body=text,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[settings.IMMO_NOTIFICATION_RECIPIENT],
                    headers={"Message-ID": f"<immo-request-{item.session_id}@immodiaspoinvest.urielgroup.fr>"},
                )
                message.attach_alternative(html, "text/html")
                try:
                    if message.send(fail_silently=False) != 1:
                        raise RuntimeError("SMTP did not accept the message")
                except Exception as error:
                    # Never store raw SMTP errors: they can contain addresses or credentials.
                    item.last_error = type(error).__name__[:80]
                    item.next_attempt_at = timezone.now() + timedelta(seconds=min(3600, 60 * 2 ** min(item.attempts, 6)))
                    failed += 1
                else:
                    item.sent_at = timezone.now()
                    item.last_error = ""
                    sent += 1
                item.save(update_fields=["attempts", "sent_at", "last_error", "next_attempt_at"])
        self.stdout.write(f"Notifications envoyées : {sent}; nouvelles tentatives planifiées : {failed}.")
        if failed:
            raise CommandError("SMTP temporairement indisponible ; les demandes sont conservées et seront réessayées.")
