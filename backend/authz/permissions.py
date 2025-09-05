from rest_framework.permissions import BasePermission


class IsInAnyAllowedGroup(BasePermission):
    """Allow access if the user is in any of the provided groups via view.allowed_groups."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        allowed = getattr(view, 'allowed_groups', None)
        if not allowed:
            return True
        user_groups = set(request.user.groups.values_list('name', flat=True))
        return bool(user_groups.intersection(set(allowed)))
