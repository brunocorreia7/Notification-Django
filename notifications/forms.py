from django import forms
from django.contrib.auth import get_user_model

from .models import Notification

User = get_user_model()


class SendNotificationForm(forms.Form):
    recipients = forms.ModelMultipleChoiceField(
        queryset=User.objects.all().order_by("username"),
        widget=forms.CheckboxSelectMultiple(attrs={"class": "space-y-2"}),
        label="Destinatários",
    )
    title = forms.CharField(
        max_length=150,
        label="Título",
        widget=forms.TextInput(attrs={"class": "mt-1 block w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-slate-900 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"}),
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5, "class": "mt-1 block w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-slate-900 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"}),
        label="Mensagem",
    )
    level = forms.ChoiceField(
        choices=Notification.Level.choices,
        label="Nível",
        initial="info",
        widget=forms.Select(attrs={"class": "mt-1 block w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-slate-900 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"}),
    )
