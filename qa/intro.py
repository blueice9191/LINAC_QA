"""Explicit brand replay preserves authentication and the current personal theme."""
from django.shortcuts import render,redirect
from django.urls import reverse
from django.views.decorators.http import require_GET

@require_GET
def replay(request):
    if not request.user.is_authenticated:
        return redirect(reverse('login')+'?intro=replay')
    return render(request,'qa/intro_replay.html',{'intro_replay':True})
