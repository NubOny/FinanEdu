from django.shortcuts import render, redirect

def index(request):
    return render(request, 'FinanEdu_content/index.html')
