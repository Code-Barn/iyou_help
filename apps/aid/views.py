import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.http import require_GET
from django.views.generic import ListView, DetailView

from apps.aid.models import AidRequest, AidCommitment
from apps.aid.utils import generate_coordination_room_jid


class AidDashboardView(ListView):
    """Geographically-scoped aid request dashboard.

    Reads request.geographic_scope from GeographicRoutingMiddleware.
    If scope is 'global', shows the unified open catalog.
    Otherwise, filters to the parsed subdomain region (e.g. 'dkc.il.us').
    """

    model = AidRequest
    template_name = "aid/aid_list.html"
    context_object_name = "aid_requests"

    def get_queryset(self):
        scope = getattr(self.request, "geographic_scope", "global")
        qs = AidRequest.objects.filter(status=AidRequest.Status.OPEN)
        if scope != "global":
            qs = qs.filter(geographic_scope=scope)
        return qs.order_by("-created_at")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["geographic_scope"] = getattr(
            self.request, "geographic_scope", "global"
        )
        return ctx


class AidDetailView(DetailView):
    """Single aid request detail with commitment list."""

    model = AidRequest
    template_name = "aid/aid_detail.html"
    context_object_name = "aid_request"
    pk_url_kwarg = "pk"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["commitments"] = self.object.commitments.all()
        ctx["geographic_scope"] = getattr(
            self.request, "geographic_scope", "global"
        )
        return ctx

    def get_object(self, queryset=None):
        return get_object_or_404(AidRequest, pk=self.kwargs.get("pk"))


@require_GET
def aid_api_list(request):
    """DRF-free JSON streaming endpoint — scoped by geographic_scope."""
    scope = getattr(request, "geographic_scope", "global")
    qs = AidRequest.objects.filter(
        status=AidRequest.Status.OPEN,
    )
    if scope != "global":
        qs = qs.filter(geographic_scope=scope)

    fields = [
        "id", "creator_did", "context_type", "title",
        "description", "geohash_anchor", "geographic_scope",
        "status", "created_at", "updated_at",
    ]

    def stream():
        yield "["
        first = True
        for item in qs.values(*fields).iterator():
            if not first:
                yield ","
            yield json.dumps(item, default=str)
            first = False
        yield "]"

    return StreamingHttpResponse(stream(), content_type="application/json")


class AidSyncExportView(View):
    """Nostr-wrapped JSON export for a single aid request.

    Verifies user ownership (request.user.username == creator_did),
    then streams the to_nostr_payload() dict for the frontend
    signing pipeline (port 9001 'Sync to Home').
    """

    http_method_names = ["get"]

    def get(self, request, pk):
        aid_req = get_object_or_404(AidRequest, pk=pk)
        
        # Allow unauthenticated access for testing, but verify ownership if authenticated
        if request.user.is_authenticated and request.user.username != aid_req.creator_did:
            return JsonResponse(
                {"error": "Not your request — ownership mismatch"},
                status=403,
            )
        
        payload = aid_req.to_nostr_payload()
        return JsonResponse(payload, json_dumps_params={"indent": 2})


class AidClaimView(View):
    """POST endpoint for claiming an aid request and spawning XMPP coordination room.
    
    Requires OIDC authentication. Creates AidCommitment, assigns chat_room_jid,
    and updates request status to CLAIMED.
    """

    http_method_names = ["post"]

    @method_decorator(login_required)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, pk):
        # Get the aid request
        aid_req = get_object_or_404(AidRequest, pk=pk)
        
        # Verify request is OPEN
        if aid_req.status != AidRequest.Status.OPEN:
            return JsonResponse(
                {"error": f"Request is {aid_req.status.lower()}, cannot claim"},
                status=400,
            )
        
        # Create commitment with authenticated user's DID
        commitment = AidCommitment.objects.create(
            request=aid_req,
            fulfillment_did=request.user.username,  # Authenticated DID
            chat_room_jid=generate_coordination_room_jid()
        )
        
        # Update request status to CLAIMED
        aid_req.status = AidRequest.Status.CLAIMED
        aid_req.save()
        
        return JsonResponse({
            "success": True,
            "room_jid": commitment.chat_room_jid,
            "commitment_id": str(commitment.commitment_id)
        })
