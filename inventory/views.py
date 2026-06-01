from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import (
    View,
    CreateView, 
    UpdateView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from .models import Stock
from .forms import StockForm
from django_filters.views import FilterView
from .filters import StockFilter
from homepage.utils import RoleRequiredMixin


class StockListView(LoginRequiredMixin, FilterView):
    filterset_class = StockFilter
    queryset = Stock.objects.filter(is_deleted=False)
    template_name = 'inventory.html'
    paginate_by = 10


class StockCreateView(LoginRequiredMixin, RoleRequiredMixin, SuccessMessageMixin, CreateView):                                 # createview class to add new stock, mixin used to display message
    allowed_roles = ['admin', 'inventory']
    model = Stock                                                                       # setting 'Stock' model as model
    form_class = StockForm                                                              # setting 'StockForm' form as form
    template_name = "edit_stock.html"                                                   # 'edit_stock.html' used as the template
    success_url = '/inventory'                                                          # redirects to 'inventory' page in the url after submitting the form
    success_message = "Stock has been created successfully"                             # displays message when form is submitted

    def get_context_data(self, **kwargs):                                               # used to send additional context
        context = super().get_context_data(**kwargs)
        context["title"] = 'New Stock'
        context["savebtn"] = 'Add to Inventory'
        return context       


class StockUpdateView(LoginRequiredMixin, RoleRequiredMixin, SuccessMessageMixin, UpdateView):                                 # updateview class to edit stock, mixin used to display message
    allowed_roles = ['admin', 'inventory']
    model = Stock                                                                       # setting 'Stock' model as model
    form_class = StockForm                                                              # setting 'StockForm' form as form
    template_name = "edit_stock.html"                                                   # 'edit_stock.html' used as the template
    success_url = '/inventory'                                                          # redirects to 'inventory' page in the url after submitting the form
    success_message = "Stock has been updated successfully"                             # displays message when form is submitted

    def get_context_data(self, **kwargs):                                               # used to send additional context
        context = super().get_context_data(**kwargs)
        context["title"] = 'Edit Stock'
        context["savebtn"] = 'Update Stock'
        context["delbtn"] = 'Delete Stock'
        return context


class StockDeleteView(LoginRequiredMixin, RoleRequiredMixin, View):                                                            # view class to delete stock
    allowed_roles = ['admin']
    template_name = "delete_stock.html"                                                 # 'delete_stock.html' used as the template
    success_message = "Stock has been deleted successfully"                             # displays message when form is submitted
    
    def get(self, request, pk):
        stock = get_object_or_404(Stock, pk=pk)
        return render(request, self.template_name, {'object' : stock})

    def post(self, request, pk):  
        stock = get_object_or_404(Stock, pk=pk)
        stock.is_deleted = True
        stock.save()                                               
        messages.success(request, self.success_message)
        return redirect('inventory')


# Low Stock Alerts View
class LowStockAlertsView(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin', 'inventory']
    template_name = "low_stock_alerts.html"
    
    def get(self, request):
        # Get all stock items that are below their minimum quantity
        low_stock_items = Stock.objects.filter(
            is_deleted=False,
            quantity__lt=5  # Items with quantity less than 5
        ).order_by('quantity')
        
        # Also get critical items (quantity = 0)
        critical_items = Stock.objects.filter(
            is_deleted=False,
            quantity=0
        ).order_by('name')
        
        # Get items above minimum
        healthy_items = Stock.objects.filter(
            is_deleted=False,
            quantity__gte=5
        ).order_by('name')
        
        total_items = Stock.objects.filter(is_deleted=False).count()
        low_stock_count = low_stock_items.count()
        critical_count = critical_items.count()
        
        context = {
            'low_stock_items': low_stock_items,
            'critical_items': critical_items,
            'healthy_items': healthy_items,
            'total_items': total_items,
            'low_stock_count': low_stock_count,
            'critical_count': critical_count,
        }
        return render(request, self.template_name, context)