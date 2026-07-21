from django.urls import path

from apps.aid import views

app_name = "aid"

urlpatterns = [
    path("", views.AidDashboardView.as_view(), name="aid_list"),
    path("<uuid:pk>/", views.AidDetailView.as_view(), name="aid_detail"),
    path("api/list/", views.aid_api_list, name="aid_api_list"),
    path(
        "<uuid:pk>/sync/",
        views.AidSyncExportView.as_view(),
        name="aid_sync_export",
    ),
    path(
        "<uuid:pk>/claim/",
        views.AidClaimView.as_view(),
        name="aid_claim",
    ),
]
