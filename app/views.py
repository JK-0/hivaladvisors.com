from django.shortcuts import render, get_object_or_404
from .models import PDFBlog
from django.core.paginator import Paginator


def home(request):
    return render(request, 'home.html', {'title': 'Home Page'})

def insights(request):
    return render(request, 'insights.html')


def serviceValuation(request):
    return render(request, 'service-valuation.html')

def serviceInvestmentResearch(request):
    return render(request, 'service-investment-research.html')

def serviceStartupAdvisory(request):
    return render(request, 'service-startup-advisory.html')

def serviceDebtSyndication(request):
    return render(request, 'service-debt-syndication.html')

def serviceFinancialPlanning(request):
    return render(request, 'service-financial-planning.html')

def team(request):
    team_members = [
        {
            "name": "Piyush Akhaja",
            "position": "Founder & Managing Partner",
            "description": "Piyush has over 15 years of experience of working in business valuation, sell-side & buy-side M&A advisory and equity & debt fund raising assignments across industries. He has worked on several bespoke business valuation assignments and has provided investment research & analytics support to several investment bankers, private equity, management consulting firms and leading corporations across the globe. In the valuation and investment research, he worked as an investment banking analyst serving clients with valuation, investment research, deal support and portfolio valuation services. He has also led various M&A and fund raising transactions helping clients securing funding at various stages and unlocking the value at different stages of their life cycle through M&A, IPO and secondary sale transactions. Before founding HiVal Advisors, Piyush was heading the Valuation team at Deloitte. In the past, he has worked with RBSA Valuation Advisors, Sutherland Global Services, S&P Global and Acuity Knowledge Partners. Piyush has been training and mentoring several startups and corporations and working as an independent consultant with various startup incubation centers to assist them solve complex business problems."
        },
        {
            "name": "Mahit Puri",
            "position": "Partner",
            "description": "Mahit has over 14 years of experience in Debt Syndication, Investment Banking, and Business Valuation, working with sell-side and buy-side clients across the globe. His expertise spans across diversified sectors, including consumer durables, food & beverages, pharmaceuticals & healthcare, real estate, and more. He has played a key role in structuring and executing debt syndication transactions, Valuation Assignments, securing funding for businesses at various stages, and advising clients on mergers & acquisitions, and IPOs. His experience includes working on valuation assignments and providing deal support, investment research, and financial analysis to investment bankers, private equity firms, and corporations. Mahit has extensive experience in the middle east where he was responsible for setting up of office In Riyadh, Saudi Arabia and managing operations in the region Before being a part of HiVal Advisors, Mahit held leadership roles at Kotak Mahindra Bank, HDFC Bank, and RBSA Advisors, where he contributed significantly to financial advisory, credit structuring, and valuation services."
        },
        {
            "name": "Arpi Akhaja",
            "position": "Director",
            "description": "Arpi has over 12 years of experience in the finance analysis & planning, reporting and financial advisory space and was earlier associated with CitiGroup, eClerx Service and S&P Global Market Intelligence (formally known as SNL financials). She managed a team of 10+ analysts handling institutional clients group operations (ICG) and technology teams. She has expertise in financial planning & analysis, MIS reporting, data analytics and data management to enable clients to make informed decisions. Worked across teams and stakeholders to standardize and automate existing processes to achieve continuous improvement and efficiency. She has an MBA, Finance from Globsyn Business School and Commerce graduate from Gujarat University. Her interests include craft work and reading and hobbies include travelling and outdoor adventure activities."
        },
        {
            "name": "Disha Kotadiya",
            "position": "Senior Analyst",
            "description": "Disha has nearly 4 years of core valuation and investment research experience. She leads all valuation engagements and has sector-agnostic, asset-class-agnostic and geography-agnostic experience. She has a great hold over detailed and complex KPI-driven financial modeling and business valuations across all major sectors. She has a rich experience in handling valuation assignments for M&A transactions, regulatory purposes such as fund raising, transfer of ownership, Purchase Price Allocations under various Indian and international laws. She has also performed Valuation of Intangibles such as Brands, Software, Contracts to assist in financial reporting purposes and has also successfully closed complex valuation engagements like ESOP and Warrants valuation. She has a good command over preparation of valuation reports, pitchbooks, investor memorandum and financial feasibility reports. She is a Chartered Accountant finalist from Institute of Chartered Accountants of India. She holds a Bachelor of Commerce degree from Gujarat University, India. Her interests include reading articles related to finance and hobbies include travelling, cycling, hiking and adventure outdoor activities."
        },
        {
            "name": "Amisha Borsaniya",
            "position": "Analyst",
            "description": "Amisha has expertise in buy-side & sell side M&A advisory, financial modelling, valuation, fundraising activities and feasibility studies across various industries. Her areas of expertise include the preparation of financial modelling, investor memorandum, pitch books, company profiles, industry studies and economics studies. She is also proficient with renowned financial advisory databases used in M&A advisory. She is a B.Com graduate and MBA, Finance from Saurashtra University. In addition, she is pursuing the ACCA qualification. She loves to listen to music, reading novels and travelling & exploring new places."
        },
    ]

    return render(request, 'team.html', {"team": team_members})

def pdf_blog_list(request):
    blogs = PDFBlog.objects.all().order_by("-created_at")

    # ✅ Add pagination (5 per page for example)
    paginator = Paginator(blogs, 5)  
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "blogs": page_obj,        # this replaces `blogs`
        "page_obj": page_obj,     # used in template
        "paginator": paginator,   # for pagination controls
        "is_paginated": page_obj.has_other_pages(),
    }
    return render(request, "pdf_blog_list.html", context)

def pdf_blog_detail(request, pk):
    blog = get_object_or_404(PDFBlog, pk=pk)
    return render(request, "pdf_blog_detail.html", {"blog": blog})
