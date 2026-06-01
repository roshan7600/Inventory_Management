from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import (
    View,
    ListView,
    CreateView,
    UpdateView,
    DeleteView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q, Sum
from django.http import HttpResponse
from datetime import datetime, timedelta
from .models import (
    PurchaseBill, 
    Supplier, 
    PurchaseItem,
    PurchaseBillDetails,
    SaleBill,  
    SaleItem,
    SaleBillDetails
)
from .forms import (
    SelectSupplierForm, 
    PurchaseItemFormset,
    PurchaseDetailsForm, 
    SupplierForm, 
    SaleForm,
    SaleItemFormset,
    SaleDetailsForm,
    DateRangeForm
)

from homepage.utils import RoleRequiredMixin

PDF_AVAILABLE = True
try:
    from .pdf_generator import generate_purchase_bill_pdf, generate_sale_bill_pdf
except ModuleNotFoundError:
    PDF_AVAILABLE = False

from inventory.models import Stock




# shows a lists of all suppliers
class SupplierListView(LoginRequiredMixin, ListView):
    model = Supplier
    template_name = "suppliers/suppliers_list.html"
    queryset = Supplier.objects.filter(is_deleted=False)
    paginate_by = 10


# used to add a new supplier
class SupplierCreateView(LoginRequiredMixin, RoleRequiredMixin, SuccessMessageMixin, CreateView):
    allowed_roles = ['admin', 'inventory']
    model = Supplier
    form_class = SupplierForm
    success_url = '/transactions/suppliers'
    success_message = "Supplier has been created successfully"
    template_name = "suppliers/edit_supplier.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = 'New Supplier'
        context["savebtn"] = 'Add Supplier'
        return context     


# used to update a supplier's info
class SupplierUpdateView(LoginRequiredMixin, RoleRequiredMixin, SuccessMessageMixin, UpdateView):
    allowed_roles = ['admin', 'inventory']
    model = Supplier
    form_class = SupplierForm
    success_url = '/transactions/suppliers'
    success_message = "Supplier details has been updated successfully"
    template_name = "suppliers/edit_supplier.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = 'Edit Supplier'
        context["savebtn"] = 'Save Changes'
        context["delbtn"] = 'Delete Supplier'
        return context


# used to delete a supplier
class SupplierDeleteView(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin', 'inventory']
    template_name = "suppliers/delete_supplier.html"
    success_message = "Supplier has been deleted successfully"

    def get(self, request, pk):
        supplier = get_object_or_404(Supplier, pk=pk)
        return render(request, self.template_name, {'object' : supplier})

    def post(self, request, pk):  
        supplier = get_object_or_404(Supplier, pk=pk)
        supplier.is_deleted = True
        supplier.save()                                               
        messages.success(request, self.success_message)
        return redirect('suppliers-list')


# used to view a supplier's profile
class SupplierView(LoginRequiredMixin, View):
    def get(self, request, name):
        supplierobj = get_object_or_404(Supplier, name=name)
        bill_list = PurchaseBill.objects.filter(supplier=supplierobj)
        page = request.GET.get('page', 1)
        paginator = Paginator(bill_list, 10)
        try:
            bills = paginator.page(page)
        except PageNotAnInteger:
            bills = paginator.page(1)
        except EmptyPage:
            bills = paginator.page(paginator.num_pages)
        context = {
            'supplier'  : supplierobj,
            'bills'     : bills
        }
        return render(request, 'suppliers/supplier.html', context)




# shows the list of bills of all purchases 
class PurchaseView(LoginRequiredMixin, ListView):
    model = PurchaseBill
    template_name = "purchases/purchases_list.html"
    context_object_name = 'bills'
    ordering = ['-time']
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        query = self.request.GET.get('q', '').strip()

        if status:
            queryset = queryset.filter(status=status)

        if query:
            if query.isdigit():
                queryset = queryset.filter(
                    Q(billno=query) |
                    Q(supplier__name__icontains=query)
                )
            else:
                queryset = queryset.filter(
                    Q(supplier__name__icontains=query)
                )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = PurchaseBill.BILL_STATUS_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['search_query'] = self.request.GET.get('q', '')
        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        context['query_params'] = query_params.urlencode()
        return context


# used to select the supplier
class SelectSupplierView(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin', 'inventory']
    form_class = SelectSupplierForm
    template_name = 'purchases/select_supplier.html'

    def get(self, request, *args, **kwargs):                                    # loads the form page
        form = self.form_class
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):                                   # gets selected supplier and redirects to 'PurchaseCreateView' class
        form = self.form_class(request.POST)
        if form.is_valid():
            supplierid = request.POST.get("supplier")
            supplier = get_object_or_404(Supplier, id=supplierid)
            return redirect('new-purchase', supplier.pk)
        return render(request, self.template_name, {'form': form})


# used to generate a bill object and save items
class PurchaseCreateView(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin', 'inventory']
    template_name = 'purchases/new_purchase.html'

    def get(self, request, pk):
        formset = PurchaseItemFormset(request.GET or None)                      # renders an empty formset
        supplierobj = get_object_or_404(Supplier, pk=pk)                        # gets the supplier object
        context = {
            'formset'   : formset,
            'supplier'  : supplierobj,
        }                                                                       # sends the supplier and formset as context
        return render(request, self.template_name, context)

    def post(self, request, pk):
        formset = PurchaseItemFormset(request.POST)                             # recieves a post method for the formset
        supplierobj = get_object_or_404(Supplier, pk=pk)                        # gets the supplier object
        if formset.is_valid():
            # saves bill
            billobj = PurchaseBill(supplier=supplierobj)                        # a new object of class 'PurchaseBill' is created with supplier field set to 'supplierobj'
            billobj.save()                                                      # saves object into the db
            # create bill details object
            billdetailsobj = PurchaseBillDetails(billno=billobj)
            billdetailsobj.save()
            for form in formset:                                                # for loop to save each individual form as its own object
                # false saves the item and links bill to the item
                billitem = form.save(commit=False)
                billitem.billno = billobj                                       # links the bill object to the items
                # gets the stock item
                stock = get_object_or_404(Stock, name=billitem.stock.name)       # gets the item
                # calculates the total price
                billitem.totalprice = billitem.perprice * billitem.quantity
                # updates quantity in stock db
                stock.quantity += billitem.quantity                              # updates quantity
                # saves bill item and stock
                stock.save()
                billitem.save()
            messages.success(request, "Purchased items have been registered successfully")
            return redirect('purchase-bill', billno=billobj.billno)
        formset = PurchaseItemFormset(request.GET or None)
        context = {
            'formset'   : formset,
            'supplier'  : supplierobj
        }
        return render(request, self.template_name, context)


# used to delete a bill object
class PurchaseDeleteView(LoginRequiredMixin, RoleRequiredMixin, SuccessMessageMixin, DeleteView):
    allowed_roles = ['admin', 'inventory']
    model = PurchaseBill
    template_name = "purchases/delete_purchase.html"
    success_url = '/transactions/purchases'
    
    def delete(self, *args, **kwargs):
        self.object = self.get_object()
        items = PurchaseItem.objects.filter(billno=self.object.billno)
        for item in items:
            stock = get_object_or_404(Stock, name=item.stock.name)
            if stock.is_deleted == False:
                stock.quantity -= item.quantity
                stock.save()
        messages.success(self.request, "Purchase bill has been deleted successfully")
        return super(PurchaseDeleteView, self).delete(*args, **kwargs)




# shows the list of bills of all sales 
class SaleView(LoginRequiredMixin, ListView):
    model = SaleBill
    template_name = "sales/sales_list.html"
    context_object_name = 'bills'
    ordering = ['-time']
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        query = self.request.GET.get('q', '').strip()

        if status:
            queryset = queryset.filter(status=status)

        if query:
            if query.isdigit():
                queryset = queryset.filter(
                    Q(billno=query) |
                    Q(name__icontains=query) |
                    Q(phone__icontains=query)
                )
            else:
                queryset = queryset.filter(
                    Q(name__icontains=query) |
                    Q(phone__icontains=query)
                )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = SaleBill.BILL_STATUS_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['search_query'] = self.request.GET.get('q', '')
        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        context['query_params'] = query_params.urlencode()
        return context


# used to generate a bill object and save items
class SaleCreateView(LoginRequiredMixin, RoleRequiredMixin, View):
    allowed_roles = ['admin', 'sales']
    template_name = 'sales/new_sale.html'

    def get(self, request):
        form = SaleForm(request.GET or None)
        formset = SaleItemFormset(request.GET or None)                          # renders an empty formset
        stocks = Stock.objects.filter(is_deleted=False)
        context = {
            'form'      : form,
            'formset'   : formset,
            'stocks'    : stocks
        }
        return render(request, self.template_name, context)

    def post(self, request):
        form = SaleForm(request.POST)
        formset = SaleItemFormset(request.POST)                                 # recieves a post method for the formset
        if form.is_valid() and formset.is_valid():
            # saves bill
            billobj = form.save(commit=False)
            billobj.save()     
            # create bill details object
            billdetailsobj = SaleBillDetails(billno=billobj)
            billdetailsobj.save()
            for form in formset:                                                # for loop to save each individual form as its own object
                # false saves the item and links bill to the item
                billitem = form.save(commit=False)
                billitem.billno = billobj                                       # links the bill object to the items
                # gets the stock item
                stock = get_object_or_404(Stock, name=billitem.stock.name)      
                # calculates the total price
                billitem.totalprice = billitem.perprice * billitem.quantity
                # updates quantity in stock db
                stock.quantity -= billitem.quantity   
                # saves bill item and stock
                stock.save()
                billitem.save()
            messages.success(request, "Sold items have been registered successfully")
            return redirect('sale-bill', billno=billobj.billno)
        form = SaleForm(request.GET or None)
        formset = SaleItemFormset(request.GET or None)
        context = {
            'form'      : form,
            'formset'   : formset,
        }
        return render(request, self.template_name, context)


# used to delete a bill object
class SaleDeleteView(LoginRequiredMixin, RoleRequiredMixin, SuccessMessageMixin, DeleteView):
    allowed_roles = ['admin', 'sales']
    model = SaleBill
    template_name = "sales/delete_sale.html"
    success_url = '/transactions/sales'
    
    def delete(self, *args, **kwargs):
        self.object = self.get_object()
        items = SaleItem.objects.filter(billno=self.object.billno)
        for item in items:
            stock = get_object_or_404(Stock, name=item.stock.name)
            if stock.is_deleted == False:
                stock.quantity += item.quantity
                stock.save()
        messages.success(self.request, "Sale bill has been deleted successfully")
        return super(SaleDeleteView, self).delete(*args, **kwargs)




# used to display the purchase bill object
class PurchaseBillView(LoginRequiredMixin, View):
    model = PurchaseBill
    template_name = "bill/purchase_bill.html"
    bill_base = "bill/bill_base.html"

    def get(self, request, billno):
        context = {
            'bill'          : PurchaseBill.objects.get(billno=billno),
            'items'         : PurchaseItem.objects.filter(billno=billno),
            'billdetails'   : PurchaseBillDetails.objects.get(billno=billno),
            'bill_base'     : self.bill_base,
        }
        return render(request, self.template_name, context)

    def post(self, request, billno):
        form = PurchaseDetailsForm(request.POST)
        if form.is_valid():
            billdetailsobj = PurchaseBillDetails.objects.get(billno=billno)
            
            billdetailsobj.eway = request.POST.get("eway")    
            billdetailsobj.veh = request.POST.get("veh")
            billdetailsobj.destination = request.POST.get("destination")
            billdetailsobj.po = request.POST.get("po")
            billdetailsobj.cgst = request.POST.get("cgst")
            billdetailsobj.sgst = request.POST.get("sgst")
            billdetailsobj.igst = request.POST.get("igst")
            billdetailsobj.cess = request.POST.get("cess")
            billdetailsobj.tcs = request.POST.get("tcs")
            billdetailsobj.total = request.POST.get("total")

            billdetailsobj.save()
            messages.success(request, "Bill details have been modified successfully")
        context = {
            'bill'          : PurchaseBill.objects.get(billno=billno),
            'items'         : PurchaseItem.objects.filter(billno=billno),
            'billdetails'   : PurchaseBillDetails.objects.get(billno=billno),
            'bill_base'     : self.bill_base,
        }
        return render(request, self.template_name, context)


# Update Bill Status View
class UpdateBillStatusView(LoginRequiredMixin, View):
    def user_can_update_status(self, user, bill_type):
        if user.is_superuser:
            return True
        role = getattr(getattr(user, 'profile', None), 'role', '')
        if bill_type == 'purchase':
            return role in ['admin', 'inventory']
        if bill_type == 'sale':
            return role in ['admin', 'sales']
        return False

    def post(self, request, billno, bill_type):
        new_status = request.POST.get('status')
        
        if bill_type == 'purchase':
            if not self.user_can_update_status(request.user, bill_type):
                messages.error(request, 'You do not have permission to update this bill status.')
                return redirect('home')
            bill = get_object_or_404(PurchaseBill, billno=billno)
            bill.status = new_status
            bill.save()
            messages.success(request, f"Purchase bill status updated to {bill.get_status_display()}")
            return redirect('purchase-bill', billno=billno)
        
        elif bill_type == 'sale':
            if not self.user_can_update_status(request.user, bill_type):
                messages.error(request, 'You do not have permission to update this bill status.')
                return redirect('home')
            bill = get_object_or_404(SaleBill, billno=billno)
            bill.status = new_status
            bill.save()
            messages.success(request, f"Sale bill status updated to {bill.get_status_display()}")
            return redirect('sale-bill', billno=billno)
        
        messages.error(request, 'You do not have permission to update this bill status.')
        return redirect('home')


# used to display the sale bill object
class SaleBillView(LoginRequiredMixin, View):
    model = SaleBill
    template_name = "bill/sale_bill.html"
    bill_base = "bill/bill_base.html"
    
    def get(self, request, billno):
        context = {
            'bill'          : SaleBill.objects.get(billno=billno),
            'items'         : SaleItem.objects.filter(billno=billno),
            'billdetails'   : SaleBillDetails.objects.get(billno=billno),
            'bill_base'     : self.bill_base,
        }
        return render(request, self.template_name, context)

    def post(self, request, billno):
        form = SaleDetailsForm(request.POST)
        if form.is_valid():
            billdetailsobj = SaleBillDetails.objects.get(billno=billno)
            
            billdetailsobj.eway = request.POST.get("eway")    
            billdetailsobj.veh = request.POST.get("veh")
            billdetailsobj.destination = request.POST.get("destination")
            billdetailsobj.po = request.POST.get("po")
            billdetailsobj.cgst = request.POST.get("cgst")
            billdetailsobj.sgst = request.POST.get("sgst")
            billdetailsobj.igst = request.POST.get("igst")
            billdetailsobj.cess = request.POST.get("cess")
            billdetailsobj.tcs = request.POST.get("tcs")
            billdetailsobj.total = request.POST.get("total")

            billdetailsobj.save()
            messages.success(request, "Bill details have been modified successfully")
        context = {
            'bill'          : SaleBill.objects.get(billno=billno),
            'items'         : SaleItem.objects.filter(billno=billno),
            'billdetails'   : SaleBillDetails.objects.get(billno=billno),
            'bill_base'     : self.bill_base,
        }
        return render(request, self.template_name, context)


# Sales Report View - generates sales report by date range
class SalesReportView(LoginRequiredMixin, View):
    template_name = 'reports/sales_report.html'
    form_class = DateRangeForm

    def get(self, request):
        form = self.form_class()
        # Default to last 30 days
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        
        bills = SaleBill.objects.filter(time__date__range=[start_date, end_date]).order_by('-time')
        
        total_revenue = 0
        total_items = 0
        total_bills = bills.count()
        
        for bill in bills:
            total_revenue += bill.get_total_price()
            total_items += bill.get_items_list().count()
        
        context = {
            'form': form,
            'bills': bills,
            'total_revenue': total_revenue,
            'total_items': total_items,
            'total_bills': total_bills,
            'start_date': start_date,
            'end_date': end_date,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']
            
            bills = SaleBill.objects.filter(time__date__range=[start_date, end_date]).order_by('-time')
            
            total_revenue = 0
            total_items = 0
            total_bills = bills.count()
            
            for bill in bills:
                total_revenue += bill.get_total_price()
                total_items += bill.get_items_list().count()
            
            context = {
                'form': form,
                'bills': bills,
                'total_revenue': total_revenue,
                'total_items': total_items,
                'total_bills': total_bills,
                'start_date': start_date,
                'end_date': end_date,
            }
            return render(request, self.template_name, context)
        
        context = {'form': form}
        return render(request, self.template_name, context)


# Purchase Report View - generates purchase report by date range
class PurchaseReportView(LoginRequiredMixin, View):
    template_name = 'reports/purchase_report.html'
    form_class = DateRangeForm

    def get(self, request):
        form = self.form_class()
        # Default to last 30 days
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        
        bills = PurchaseBill.objects.filter(time__date__range=[start_date, end_date]).order_by('-time')
        
        total_cost = 0
        total_items = 0
        total_bills = bills.count()
        
        for bill in bills:
            total_cost += bill.get_total_price()
            total_items += bill.get_items_list().count()
        
        context = {
            'form': form,
            'bills': bills,
            'total_cost': total_cost,
            'total_items': total_items,
            'total_bills': total_bills,
            'start_date': start_date,
            'end_date': end_date,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']
            
            bills = PurchaseBill.objects.filter(time__date__range=[start_date, end_date]).order_by('-time')
            
            total_cost = 0
            total_items = 0
            total_bills = bills.count()
            
            for bill in bills:
                total_cost += bill.get_total_price()
                total_items += bill.get_items_list().count()
            
            context = {
                'form': form,
                'bills': bills,
                'total_cost': total_cost,
                'total_items': total_items,
                'total_bills': total_bills,
                'start_date': start_date,
                'end_date': end_date,
            }
            return render(request, self.template_name, context)
        
        context = {'form': form}
        return render(request, self.template_name, context)


# Profit/Loss Analysis View
class ProfitLossAnalysisView(LoginRequiredMixin, View):
    template_name = 'reports/profit_loss_analysis.html'
    form_class = DateRangeForm

    def get(self, request):
        form = self.form_class()
        # Default to last 30 days
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=30)
        
        sales_bills = SaleBill.objects.filter(time__date__range=[start_date, end_date])
        purchase_bills = PurchaseBill.objects.filter(time__date__range=[start_date, end_date])
        
        total_revenue = sum([bill.get_total_price() for bill in sales_bills])
        total_cost = sum([bill.get_total_price() for bill in purchase_bills])
        total_profit = total_revenue - total_cost
        profit_margin = ((total_profit / total_revenue) * 100) if total_revenue > 0 else 0
        
        context = {
            'form': form,
            'total_revenue': total_revenue,
            'total_cost': total_cost,
            'total_profit': total_profit,
            'profit_margin': round(profit_margin, 2),
            'total_sales_bills': sales_bills.count(),
            'total_purchase_bills': purchase_bills.count(),
            'start_date': start_date,
            'end_date': end_date,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']
            
            sales_bills = SaleBill.objects.filter(time__date__range=[start_date, end_date])
            purchase_bills = PurchaseBill.objects.filter(time__date__range=[start_date, end_date])
            
            total_revenue = sum([bill.get_total_price() for bill in sales_bills])
            total_cost = sum([bill.get_total_price() for bill in purchase_bills])
            total_profit = total_revenue - total_cost
            profit_margin = ((total_profit / total_revenue) * 100) if total_revenue > 0 else 0
            
            context = {
                'form': form,
                'total_revenue': total_revenue,
                'total_cost': total_cost,
                'total_profit': total_profit,
                'profit_margin': round(profit_margin, 2),
                'total_sales_bills': sales_bills.count(),
                'total_purchase_bills': purchase_bills.count(),
                'start_date': start_date,
                'end_date': end_date,
            }
            return render(request, self.template_name, context)
        
        context = {'form': form}
        return render(request, self.template_name, context)


# PDF Download Views
if PDF_AVAILABLE:
    class DownloadPurchaseBillPDFView(LoginRequiredMixin, View):
        def get(self, request, billno):
            bill = get_object_or_404(PurchaseBill, billno=billno)
            items = PurchaseItem.objects.filter(billno=bill)
            bill_details = PurchaseBillDetails.objects.filter(billno=bill).first()
            
            pdf_buffer = generate_purchase_bill_pdf(bill, items, bill_details)
            
            response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="PurchaseBill_{billno}_{datetime.now().strftime("%Y%m%d")}.pdf"'
            return response


    class DownloadSaleBillPDFView(LoginRequiredMixin, View):
        def get(self, request, billno):
            bill = get_object_or_404(SaleBill, billno=billno)
            items = SaleItem.objects.filter(billno=bill)
            bill_details = SaleBillDetails.objects.filter(billno=bill).first()
            
            pdf_buffer = generate_sale_bill_pdf(bill, items, bill_details)
            
            response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="SaleBill_{billno}_{datetime.now().strftime("%Y%m%d")}.pdf"'
            return response
else:
    class DownloadPurchaseBillPDFView(LoginRequiredMixin, View):
        def get(self, request, billno):
            messages.error(request, "PDF generation is unavailable because reportlab is not installed.")
            return redirect('purchase-bill', billno=billno)


    class DownloadSaleBillPDFView(LoginRequiredMixin, View):
        def get(self, request, billno):
            messages.error(request, "PDF generation is unavailable because reportlab is not installed.")
            return redirect('sale-bill', billno=billno)
