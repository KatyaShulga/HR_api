from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """Разрешает доступ только админу или доступ к безопасным методам"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated  
            and (
                request.method in permissions.SAFE_METHODS
                or request.user.is_staff
            )
        )
