import logging

from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import render

from _core.utils import turnstile_validation
from .forms import ContactForm

logger = logging.getLogger(__name__)


def home(request):
    form = ContactForm(request.POST if request.method == 'POST' else None)
    context = {'form': form, 'sitekeyTurnstile': settings.TURNSTILE_SITEKEY}
    if request.method == 'POST':
        if not form.is_valid():
            context['error'] = 'Please correct the highlighted fields and try again.'
        elif not settings.TURNSTILE_SECRET:
            logger.error('Contact spam protection is not configured.')
            context['error'] = 'The contact form is temporarily unavailable. Please try again later or contact me on LinkedIn.'
        elif not turnstile_validation(request, settings.TURNSTILE_SECRET, settings.TURNSTILE_VERIFY_URL):
            context['error'] = 'The spam-protection check could not be completed. Please try again.'
        else:
            try:
                sent = send_mail(
                    subject=form.cleaned_data['subject'],
                    message=(f"You have a new contact form submission:\n\n"
                             f"Name: {form.cleaned_data['name']}\n"
                             f"Email: {form.cleaned_data['email']}\n\n"
                             f"Message:\n{form.cleaned_data['body']}"),
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[settings.EMAIL_HOST_USER],
                    fail_silently=False,
                )
                if sent != 1:
                    raise RuntimeError('Mail backend did not accept the message.')
            except Exception:
                logger.exception('Contact email could not be sent.')
                context['error'] = 'Your message could not be sent. Your text is still here; please try again later or contact me on LinkedIn.'
            else:
                context['form'] = ContactForm()
                context['success'] = 'Thank you — your message has been sent.'
    return render(request, 'main/home.html', context)
