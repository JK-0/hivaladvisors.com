from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='home'),  # Maps the home view to the root URL
    path('valuation', serviceValuation, name='valuation'),  # Maps the home view to the root URL
    path('investment-research', serviceInvestmentResearch, name='investment-research'),  # Maps the home view to the root URL
    path('startup-advisory', serviceStartupAdvisory, name='startup-advisory'),  # Maps the home view to the root URL
    path('debt-syndication', serviceDebtSyndication, name='debt-syndication'),  # Maps the home view to the root URL
    path('financial-planning', serviceFinancialPlanning, name='financial-planning'),  # Maps the home view to the root URL
    path('insights', pdf_blog_list, name='insights'),  # Maps the home view to the root URL
    path('team', team, name='team'),  # Maps the home view to the root URL
    path("insights/<int:pk>/", pdf_blog_detail, name="pdf_blog_detail"),
]
