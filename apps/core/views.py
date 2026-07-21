from django.http import JsonResponse
from django.shortcuts import render


def index(request):
    """Root landing — geographic_scope is injected by middleware."""
    return render(request, "base/index.html", {
        "geographic_scope": getattr(request, "geographic_scope", "global"),
    })


def health(request):
    """Lightweight health probe."""
    return JsonResponse({"status": "ok"})
