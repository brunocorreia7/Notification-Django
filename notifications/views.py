from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import FormView, ListView

from accounts.mixins import AdminRequiredMixin

from .forms import SendNotificationForm
from .models import Notification
from .tasks import create_notifications_for_recipients, send_notification_task


class NotificationListView(LoginRequiredMixin, ListView):
    """Histórico próprio — cada usuário só vê as SUAS notificações."""

    model = Notification
    template_name = "notifications/list.html"
    context_object_name = "notificacoes"
    paginate_by = 20

    def get_queryset(self):
        # Isolamento de dados: nunca confiar em IDs vindos da URL para listar
        # notificações de outra pessoa.
        return Notification.objects.filter(recipient=self.request.user)


class MarkAsReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        notification = get_object_or_404(Notification, pk=pk)

        # Garante que ninguém marca como lida uma notificação de outra pessoa.
        if notification.recipient_id != request.user.id:
            return HttpResponseForbidden("Você não pode alterar esta notificação.")

        if notification.read_at is None:
            notification.read_at = timezone.now()
            notification.save(update_fields=["read_at"])

        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"ok": True})
        return redirect("notifications:list")


class NotificationUnreadCountView(LoginRequiredMixin, View):
    def get(self, request):
        unread = Notification.objects.filter(recipient=request.user, read_at__isnull=True)
        latest = unread.order_by("-created_at").first()
        return JsonResponse(
            {
                "count": unread.count(),
                "latest": {
                    "id": latest.id,
                    "title": latest.title,
                    "message": latest.message,
                }
                if latest
                else None,
            }
        )


class SendNotificationView(AdminRequiredMixin, FormView):
    """Somente administradores podem enviar notificações."""

    form_class = SendNotificationForm
    template_name = "notifications/send.html"
    success_url = reverse_lazy("notifications:send")

    def form_valid(self, form):
        recipient_ids = list(
            form.cleaned_data["recipients"].values_list("id", flat=True)
        )

        try:
            send_notification_task.delay(
                sender_id=self.request.user.id,
                recipient_ids=recipient_ids,
                title=form.cleaned_data["title"],
                message=form.cleaned_data["message"],
                level=form.cleaned_data["level"],
            )
        except Exception:
            create_notifications_for_recipients(
                sender_id=self.request.user.id,
                recipient_ids=recipient_ids,
                title=form.cleaned_data["title"],
                message=form.cleaned_data["message"],
                level=form.cleaned_data["level"],
            )

        messages.success(
            self.request,
            f"Notificação enviada para {len(recipient_ids)} destinatário(s).",
        )
        return super().form_valid(form)
