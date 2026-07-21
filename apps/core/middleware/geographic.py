import logging

from django.conf import settings
from django.http import HttpRequest

logger = logging.getLogger(__name__)


class GeographicRoutingMiddleware:
    """Parses request.get_host() right-to-left against HELP_BASE_DOMAIN
    to extract request.geographic_scope.

    Examples for HELP_BASE_DOMAIN = "help.iyou.me":
        nyc.help.iyou.me  -> geographic_scope = "nyc"
        help.iyou.me      -> geographic_scope = "global"
        localhost:8000     -> geographic_scope = settings.HELP_DEFAULT_GEOGRAPHIC_SCOPE
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest):
        request.geographic_scope = self._extract_scope(request)
        response = self.get_response(request)
        return response

    def _extract_scope(self, request: HttpRequest) -> str:
        host = request.get_host().split(":")[0]
        base_domain = getattr(settings, "HELP_BASE_DOMAIN", "help.iyou.me")
        default_scope = getattr(
            settings, "HELP_DEFAULT_GEOGRAPHIC_SCOPE", "global"
        )

        if host in ("localhost", "127.0.0.1", "0.0.0.0"):
            return default_scope

        if host == base_domain:
            return "global"

        if host.endswith("." + base_domain):
            prefix = host[: -(len(base_domain) + 1)]
            if prefix:
                return prefix

        return default_scope

    def process_view(self, request, view_func, view_args, view_kwargs):
        return None
