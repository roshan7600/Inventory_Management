from django.shortcuts import render
from django.views.generic import View, TemplateView, ListView, UpdateView
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from inventory.models import Stock
from transactions.models import SaleBill, PurchaseBill
from .forms import UserRoleForm
from .models import UserProfile
from .utils import RoleRequiredMixin


class HomeView(View):
    template_name = "home.html"
    def get(self, request):        
        labels = []
        data = []        
        stockqueryset = Stock.objects.filter(is_deleted=False).order_by('-quantity')
        for item in stockqueryset:
            labels.append(item.name)
            data.append(item.quantity)
        sales = SaleBill.objects.order_by('-time')[:3]
        purchases = PurchaseBill.objects.order_by('-time')[:3]
        context = {
            'labels'    : labels,
            'data'      : data,
            'sales'     : sales,
            'purchases' : purchases
        }
        return render(request, self.template_name, context)

class AboutView(TemplateView):
    template_name = "about.html"


class RoleManagementView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    allowed_roles = ['admin']
    model = User
    template_name = 'role_management.html'
    context_object_name = 'users'

    def get_queryset(self):
        users = User.objects.order_by('username')
        for user in users:
            if not hasattr(user, 'profile'):
                UserProfile.objects.get_or_create(user=user)
        return users.select_related('profile')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['role_choices'] = UserProfile.ROLE_CHOICES
        return context


class UserRoleUpdateView(LoginRequiredMixin, RoleRequiredMixin, UpdateView):
    allowed_roles = ['admin']
    model = UserProfile
    form_class = UserRoleForm
    template_name = 'role_edit.html'
    success_url = reverse_lazy('role-management')
