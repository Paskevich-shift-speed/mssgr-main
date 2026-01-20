from django.utils import timezone


class UpdateLastSeenMiddleware:
    """
    Lightweight presence tracking: updates request.user.profile.last_seen on each request.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            try:
                profile = user.profile
            except Exception:
                profile = None

            if profile is not None:
                # Avoid too frequent writes
                now = timezone.now()
                if (now - profile.last_seen).total_seconds() >= 15:
                    profile.last_seen = now
                    profile.save(update_fields=["last_seen"])

        return response

