from .models import UserProfile


def user_profile(request):
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        if profile is None:
            profile = UserProfile.objects.create(user=request.user)
        return {'user_profile': profile}
    return {}
