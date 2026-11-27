from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import render,redirect
from .storage_cleanup import require_admin,preview,cleanup

@login_required
def manage(request):
    require_admin(request.user)
    try:
        if request.method=='POST':
            result=cleanup(request.user,token=request.POST.get('token',''),confirmed=request.POST.get('confirm')=='on')
            messages.success(request,f"Archived {len(result['archive'])} files; removed {len(result['temporary'])} temporary files.")
            if result['pending']:messages.warning(request,'Some original copies are still in use. Close them and rerun cleanup; archive/history is preserved.')
            if result['temporary_pending']:messages.warning(request,'Temporary-file removal is committed but physical cleanup is pending. The retained deletion journal requires retry; do not treat those files as erased.')
            return redirect('storage_cleanup')
        plan=preview(request.user)
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));plan=None
    return render(request,'qa/storage_cleanup.html',{'plan':plan})
