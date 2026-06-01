from django.contrib.auth.mixins import AccessMixin
from django.contrib import messages
from django.shortcuts import redirect


class RoleRequiredMixin(AccessMixin):
    login_url = 'login'
    allowed_roles = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)

        profile = getattr(request.user, 'profile', None)
        if profile is None or profile.role not in self.allowed_roles:
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('home')

        return super().dispatch(request, *args, **kwargs)
