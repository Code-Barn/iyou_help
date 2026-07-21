import logging

from django.contrib.auth.models import User
from mozilla_django_oidc.auth import OIDCAuthenticationBackend

logger = logging.getLogger(__name__)


class MyOIDCAuthenticationBackend(OIDCAuthenticationBackend):
    """Zero-custody OIDC backend — maps OIDC sub (DID) to Django User.

    Users are created with unusable passwords. No cleartext password system
    exists at any layer.
    """

    def create_user(self, claims):
        """Create a new User from OIDC claims. DID becomes the username."""
        did = claims.get("sub", "")
        username = did
        email = claims.get("email", "")

        user = User.objects.create_user(
            username=username,
            email=email,
        )
        user.set_unusable_password()
        user.save()
        logger.info("Created new OIDC user: %s (DID: %s)", username, did)
        return user

    def update_user(self, user, claims):
        """Sync email on each login; username (DID) is immutable."""
        email = claims.get("email", "")
        if user.email != email:
            user.email = email
            user.save(update_fields=["email"])
        return user

    def get_username(self, claims):
        """Extract the OIDC sub claim as the canonical username."""
        return claims.get("sub", "")
