from django.shortcuts import render

def home_page(request):
    """
    Home page view
    We don't have any content for this page, everything will be handled by the frontend using vanilla javascript
    """
    return render(request, 'home.html')