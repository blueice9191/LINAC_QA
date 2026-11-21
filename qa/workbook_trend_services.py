from django.core.exceptions import PermissionDenied
from .services import require_machine

def authorize_history_machine(user,machine):
    require_machine(user,machine)
    if not user.is_superuser and not machine.site.members.filter(pk=user.pk).exists():
        raise PermissionDenied('This site is not assigned to you.')
