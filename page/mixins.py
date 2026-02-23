from django.core.exceptions import PermissionDenied
from functools import wraps

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied("دسترسی فقط برای مدیر سامانه مجاز است.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view

class AdminRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied("دسترسی فقط برای مدیر سامانه مجاز است.")
        return super().dispatch(request, *args, **kwargs)
    
class NurseRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.level == "1" and not request.user.is_superuser:
            raise PermissionDenied("دسترسی فقط برای پرستار مجاز است.")
        return super().dispatch(request, *args, **kwargs)
    
class NutritionistRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.level == "2" and not request.user.level == "1" and not request.user.is_superuser:
            raise PermissionDenied("دسترسی فقط برای کارشناس تغذیه یا پرستار مجاز است.")
        return super().dispatch(request, *args, **kwargs)
    
class PsychologistRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.level == "3" and not request.user.level == "1" and not request.user.is_superuser:
            raise PermissionDenied("دسترسی فقط برای روانشناس یا پرستار مجاز است.")
        return super().dispatch(request, *args, **kwargs)
    
class DoctorRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.level == "4" and not request.user.is_superuser:
            raise PermissionDenied("دسترسی فقط برای پزشک مجاز است.")
        return super().dispatch(request, *args, **kwargs)
