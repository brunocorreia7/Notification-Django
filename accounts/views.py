from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView

from .forms import AdminUserCreateForm, AdminUserUpdateForm, FirstAccountRegisterForm
from .mixins import AdminRequiredMixin
from .models import User


class FirstAccountRegisterView(View):
    """
    Cadastro público, mas só funciona enquanto NÃO existir nenhum usuário —
    equivalente à regra do README: "a primeira conta é promovida a admin".
    Depois disso, novos usuários só podem ser criados por um admin.
    """

    template_name = "registration/register.html"

    def get(self, request):
        if User.objects.exists():
            messages.info(
                request,
                "O cadastro público está desativado. Peça a um administrador "
                "para criar sua conta.",
            )
            return redirect("accounts:login")
        return render(request, self.template_name, {"form": FirstAccountRegisterForm()})

    def post(self, request):
        if User.objects.exists():
            return redirect("accounts:login")

        form = FirstAccountRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = User.Role.ADMIN  # primeira conta = admin
            user.is_staff = True
            user.save()
            login(request, user)
            messages.success(request, "Conta de administrador criada com sucesso!")
            return redirect("accounts:dashboard")
        return render(request, self.template_name, {"form": form})


class DashboardView(LoginRequiredMixin, View):
    template_name = "dashboard.html"

    def get(self, request):
        unread_count = request.user.notifications.filter(read_at__isnull=True).count()
        recent_notifications = request.user.notifications.order_by("-created_at")[:3]
        return render(
            request,
            self.template_name,
            {
                "unread_count": unread_count,
                "recent_notifications": recent_notifications,
            },
        )


class AdminUserListView(AdminRequiredMixin, ListView):
    model = User
    template_name = "admin_panel/users_list.html"
    context_object_name = "usuarios"
    paginate_by = 20

    def get_queryset(self):
        return User.objects.all().order_by("username")


class AdminUserCreateView(AdminRequiredMixin, CreateView):
    model = User
    form_class = AdminUserCreateForm
    template_name = "admin_panel/user_form.html"
    success_url = reverse_lazy("accounts:admin_users_list")

    def form_valid(self, form):
        messages.success(self.request, "Usuário cadastrado com sucesso.")
        return super().form_valid(form)


class AdminUserEditView(AdminRequiredMixin, UpdateView):
    model = User
    form_class = AdminUserUpdateForm
    template_name = "admin_panel/user_form.html"
    success_url = reverse_lazy("accounts:admin_users_list")
    context_object_name = "usuario"

    def form_valid(self, form):
        messages.success(self.request, "Usuário atualizado com sucesso.")
        return super().form_valid(form)


class AdminUserDeleteView(AdminRequiredMixin, View):
    def post(self, request, pk):
        user = User.objects.filter(pk=pk).first()
        if user is None:
            messages.error(request, "Usuário não encontrado.")
            return redirect("accounts:admin_users_list")

        if user.pk == request.user.pk:
            messages.error(request, "Você não pode excluir o próprio usuário.")
            return redirect("accounts:admin_users_list")

        user.delete()
        messages.success(request, "Usuário excluído com sucesso.")
        return redirect("accounts:admin_users_list")
