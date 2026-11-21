from urllib.parse import urlencode
from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from .models import Site, Machine, UserDirectoryState, AssignmentChangeRequest
from .directory_forms import SiteTextForm, LinacTextForm, UserTextForm, NewUserForm, ConfirmForm, PrivilegeForm, AssignmentForm, AssignmentReviewForm, with_revision
from .directory_services import authorize, mutate_directory, current_assignments

TITLES={'site_add':'Add site','site_edit':'Edit site','site_delete':'Delete site',
    'linac_add':'Add linac','linac_edit':'Edit linac','linac_delete':'Delete linac',
    'user_add':'Add user','user_edit':'Edit user','user_password':'Reset password',
    'user_terminate':'Terminate user','user_delete':'Delete user','user_role':'Change privilege','user_assign':'Assignments',
    'user_approve':'Approve assignments','user_reject':'Reject request'}

def directory_url(selection,action=None):
    values={k:v for k,v in selection.items() if v is not None}
    if action: values['action']=action
    query=urlencode(values)
    return reverse('accounts')+('?' + query if query else '')

def identifier(request,name):
    value=request.GET.get(name)
    if not value: return None
    try: return int(value)
    except ValueError: raise Http404('Invalid directory selection.')

def state_for(person):
    try: return person.directory_state
    except UserDirectoryState.DoesNotExist: return None

def describe_assignments(selection):
    return {'sites':list(Site.objects.filter(pk__in=selection['sites']).order_by('name','pk').values_list('name',flat=True)),
        'linacs':[f'{m.site.name} / {m.name}' for m in Machine.objects.filter(pk__in=selection['machines']).select_related('site').order_by('site__name','name','pk')]}

def picker_initial(person,pending=None):
    selection=pending.desired if pending else current_assignments(person)
    # Legacy linac-only assignments still need a checked parent in the grouped form.
    parents=Machine.objects.filter(pk__in=selection['machines'],is_deleted=False,site__is_deleted=False).values_list('site_id',flat=True)
    return {'sites':sorted(set(selection['sites'])|set(parents)),'machines':selection['machines']}

@login_required
def directory_view(request):
    sites=list(Site.objects.filter(is_deleted=False).order_by('name','pk'))
    site_id=identifier(request,'site')
    site=next((s for s in sites if s.pk==site_id),None)
    if site_id is not None and site is None: raise Http404('Site not available.')
    site=site or (sites[0] if sites else None)
    linacs=list(Machine.objects.filter(site=site,is_deleted=False).order_by('name','pk')) if site else []
    machine_id=identifier(request,'linac')
    machine=next((m for m in linacs if m.pk==machine_id),None)
    if machine_id is not None and machine is None: raise Http404('Linac does not belong to the selected site.')
    machine=machine or (linacs[0] if linacs else None)
    U=get_user_model()
    users=list(U.objects.exclude(directory_state__is_deleted=True).select_related('directory_state').order_by('username','pk'))
    person_id=identifier(request,'person')
    person=next((u for u in users if u.pk==person_id),None)
    if person_id is not None and person is None: raise Http404('User not available.')
    person=person or next((u for u in users if u.pk==request.user.pk),None) or (users[0] if users else None)
    selection={'site':site.pk if site else None,'linac':machine.pk if machine else None,'person':person.pk if person else None}
    action=request.GET.get('action')
    form=None; target=''; explanation=''
    pending=AssignmentChangeRequest.objects.filter(user=person,status='pending').first() if person else None
    if request.method=='POST' and not action: raise Http404('Select a directory action.')
    if action:
        if action not in TITLES: raise Http404('Unknown directory action.')
        if action in {'site_edit','site_delete','linac_add'} and not site: raise Http404('Select a site.')
        if action in {'linac_edit','linac_delete'} and not machine: raise Http404('Select a linac.')
        if action.startswith('user_') and action!='user_add' and not person: raise Http404('Select a user.')
        authorize(request.user,action,site,machine,person)
        data=request.POST if request.method=='POST' else None
        if action.startswith('site_'):
            target=site.name if site and action!='site_add' else ''
            form=ConfirmForm(data) if action=='site_delete' else SiteTextForm(data,instance=site if action=='site_edit' else None)
            if action!='site_add': with_revision(form,site.revision)
            if action=='site_delete': explanation='Remove this site from the active directory. Historical records are retained. Sites with active linacs cannot be deleted.'
        elif action.startswith('linac_'):
            target=machine.name if machine and action!='linac_add' else site.name
            form=ConfirmForm(data) if action=='linac_delete' else LinacTextForm(data,instance=machine if action=='linac_edit' else None,identity_editable=request.user.is_superuser or action=='linac_add')
            if action!='linac_add': with_revision(form,machine.revision)
            if action=='linac_add': explanation='The linac is created under this site. Configure its baselines after saving.'
            if action=='linac_delete': explanation='Remove this linac from the active directory and prevent new QA. Existing measurements, baselines and audit history are retained.'
        else:
            target=person.username if person and action!='user_add' else ''
            state=state_for(person) if person else None
            revision=state.revision if state else 1
            if action=='user_add': form=NewUserForm(data)
            elif action=='user_edit':
                form=with_revision(UserTextForm(data,instance=person,initial=picker_initial(person,pending if not request.user.is_superuser else None)),revision)
            elif action=='user_password':
                form=with_revision((PasswordChangeForm if person.pk==request.user.pk else SetPasswordForm)(person,data),revision)
                explanation='Enter your current password and choose a new one.' if person.pk==request.user.pk else 'Set a new password for this user. Existing sessions will be invalidated.'
            elif action=='user_role': form=with_revision(PrivilegeForm(data,initial={'privilege':'admin' if person.is_superuser else 'regular'}),revision)
            elif action=='user_assign':
                form=with_revision(AssignmentForm(data,initial=picker_initial(person)),revision)
                explanation='Site membership allows adding linacs. Linac assignments grant QA access.'
            elif action in {'user_approve','user_reject'}:
                if not pending: raise Http404('No pending assignment request for this user.')
                form=with_revision(AssignmentReviewForm(data,initial={'request_id':pending.pk}),revision)
                explanation='Review the current and requested assignments below before making a decision.'
            else:
                form=with_revision(ConfirmForm(data),revision)
                explanation='Disable login and keep this user visible with a Terminated status.' if action=='user_terminate' else 'Disable login and remove this user from the active directory. Historical attribution and the username are retained.'
        if request.method=='POST' and form.is_valid():
            try:
                changed=mutate_directory(request.user,action,form.cleaned_data,site.pk if site else None,machine.pk if machine else None,person.pk if person else None)
                if action=='user_password' and person.pk==request.user.pk:
                    update_session_auth_hash(request,U.objects.get(pk=person.pk))
                if action=='user_edit' and not request.user.is_superuser and AssignmentChangeRequest.objects.filter(user_id=person.pk,status='pending').exists():
                    messages.success(request,'Profile saved. Site and linac changes are pending administrator approval; your current access has not changed.')
                else:
                    notice={'user_approve':'Assignment request approved. Access updated.',
                        'user_reject':'Assignment request rejected. Current access unchanged.'}.get(action,TITLES[action]+' saved.')
                    messages.success(request,notice)
                selection.update(changed)
                if action=='site_add': selection['linac']=None
                if action=='site_delete': selection.update(site=None,linac=None)
                return redirect(directory_url(selection))
            except ValidationError as exc: form.add_error(None,exc)
            except IntegrityError: form.add_error(None,'An entry with this username already exists. Reload and try another username.')
    # Build the directory selection and role-specific actions.
    own_site_ids=set(request.user.qa_sites.values_list('pk',flat=True))
    assigned_ids=set(request.user.qa_machines.values_list('pk',flat=True))
    assigned_users=set(machine.users.values_list('pk',flat=True)) if machine else set()
    site_rows=[{'object':s,'selected':site and s.pk==site.pk,'url':directory_url({'site':s.pk,'person':selection['person']})} for s in sites]
    linac_rows=[{'object':m,'selected':machine and m.pk==machine.pk,'url':directory_url(selection|{'linac':m.pk}),'assigned':m.pk in assigned_ids} for m in linacs]
    user_rows=[{'object':u,'selected':person and u.pk==person.pk,'url':directory_url(selection|{'person':u.pk}),'assigned':u.pk in assigned_users} for u in users]
    admin=request.user.is_superuser
    actions={k:directory_url(selection,k) for k in TITLES}
    requests=AssignmentChangeRequest.objects.filter(status='pending').select_related('user').order_by('created_at','pk')
    if not admin: requests=requests.filter(user=request.user)
    request_rows=[{'request':r,'current':describe_assignments(current_assignments(r.user)),'desired':describe_assignments(r.desired),
        'approve_url':directory_url(selection|{'person':r.user_id},'user_approve'),
        'reject_url':directory_url(selection|{'person':r.user_id},'user_reject')} for r in requests]
    latest_own=AssignmentChangeRequest.objects.filter(user=request.user).order_by('-created_at','-pk').first()
    return render(request,'qa/accounts.html',{'sites':site_rows,'linacs':linac_rows,'people':user_rows,'site':site,'linac':machine,'person':person,
        'actions':actions,'cancel_url':directory_url(selection),'form':form,'action':action,'action_title':TITLES.get(action),
        'target':target,'explanation':explanation,'is_delete':action in {'site_delete','linac_delete','user_delete','user_terminate'},
        'can_add_linac':bool(site and (admin or site.pk in own_site_ids)),
        'can_edit_linac':bool(machine and (admin or (machine.pk in assigned_ids and machine.site_id in own_site_ids))),
        'can_edit_user':bool(person and (admin or person.pk==request.user.pk)),
        'assignment_picker':action in {'user_add','user_edit','user_assign'},'assignment_self_request':not admin and action=='user_edit',
        'pending_requests':request_rows,'review_current':describe_assignments(current_assignments(person)) if pending else None,
        'review_desired':describe_assignments(pending.desired) if pending else None,
        'review_assignments':action in {'user_approve','user_reject'},
        'latest_assignment_decision':latest_own if latest_own and latest_own.status in {'approved','rejected'} else None})
