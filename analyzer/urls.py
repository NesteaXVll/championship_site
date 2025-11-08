# analyzer/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('analytics/', views.analytics_dashboard, name='analytics'),
    path('export-all-orgs/', views.export_all_organizations_excel, name='export_all_orgs'),
    path('export-employed-only/', views.export_employed_only_excel, name='export_employed_only'),
    path('export-studying-only/', views.export_studying_only_excel, name='export_studying_only'),
    path('export-both/', views.export_both_employed_studying_excel, name='export_both'),
    path('export-neither/', views.export_neither_employed_nor_studying_excel, name='export_neither'),
    path('export-repeat-participants/', views.export_repeat_participants_excel, name='export_repeat_participants'),
]