from rest_framework import permissions


class IsModer(permissions.BasePermission):
    message = "Доступ разрешен только модераторам."

    def has_permission(self, request, view):
        return request.user.groups.filter(name="moders").exists()

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)


class IsOwner(permissions.BasePermission):
    message = "Доступ разрешен только владельцу объекта."

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class IsSelf(permissions.BasePermission):
    message = "Редактировать и удалять можно только свой профиль."

    def has_object_permission(self, request, view, obj):
        return obj == request.user
