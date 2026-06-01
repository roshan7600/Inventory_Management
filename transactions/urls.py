from django.urls import path
from . import views

urlpatterns = [
    path('suppliers/', views.SupplierListView.as_view(), name='suppliers-list'),
    path('suppliers/new', views.SupplierCreateView.as_view(), name='new-supplier'),
    path('suppliers/<pk>/edit', views.SupplierUpdateView.as_view(), name='edit-supplier'),
    path('suppliers/<pk>/delete', views.SupplierDeleteView.as_view(), name='delete-supplier'),
    path('suppliers/<name>', views.SupplierView.as_view(), name='supplier'),

    path('purchases/', views.PurchaseView.as_view(), name='purchases-list'),
    path('purchases/new', views.SelectSupplierView.as_view(), name='select-supplier'),
    path('purchases/new/<pk>', views.PurchaseCreateView.as_view(), name='new-purchase'),
    path('purchases/<pk>/delete', views.PurchaseDeleteView.as_view(), name='delete-purchase'),

    path('sales/', views.SaleView.as_view(), name='sales-list'),
    path('sales/new', views.SaleCreateView.as_view(), name='new-sale'),
    path('sales/<pk>/delete', views.SaleDeleteView.as_view(), name='delete-sale'),

    path("purchases/<billno>", views.PurchaseBillView.as_view(), name="purchase-bill"),
    path("purchases/<billno>/download-pdf/", views.DownloadPurchaseBillPDFView.as_view(), name="download-purchase-bill-pdf"),
    path("sales/<billno>", views.SaleBillView.as_view(), name="sale-bill"),
    path("sales/<billno>/download-pdf/", views.DownloadSaleBillPDFView.as_view(), name="download-sale-bill-pdf"),
    path("bills/<str:bill_type>/<int:billno>/status/", views.UpdateBillStatusView.as_view(), name="update-bill-status"),
    
    # Reports URLs
    path('reports/sales/', views.SalesReportView.as_view(), name='sales-report'),
    path('reports/purchases/', views.PurchaseReportView.as_view(), name='purchase-report'),
    path('reports/profit-loss/', views.ProfitLossAnalysisView.as_view(), name='profit-loss-report'),
]