"""Audited directory writes. Deletions never erase historical foreign keys."""
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from .models import Site, Machine, Instrument, UserDirectoryState
from .services import audit, require_site, require_machine

ADMIN_ACTIONS = {'site_add','site_edit','site_delete','linac_delete','user_add','user_terminate','user_delete','user_role','user_assign'}

def authorize(actor,action,site=None,machine=None,person=None):
    if action in ADMIN_ACTIONS and not actor.is_superuser: raise PermissionDenied('Administrator access is required.')
    if action=='linac_add': require_site(actor,site)
    if action=='linac_edit': require_machine(actor,machine)
    if action in {'user_edit','user_password'} and not actor.is_superuser and actor.pk!=person.pk:
        raise PermissionDenied('You can only edit your own account or change your own password.')

def site_values(site): return {'name':site.name,'deleted':site.is_deleted}
def linac_values(machine): return {'name':machine.name,'serial':machine.serial,'site':machine.site_id,'deleted':machine.is_deleted}
def user_values(user,state):
    return {'username':user.username,'first_name':user.first_name,'last_name':user.last_name,'email':user.email,
            'active':user.is_active,'administrator':user.is_superuser,'deleted':state.is_deleted,
            'sites':list(user.qa_sites.order_by('pk').values_list('pk',flat=True)),
            'machines':list(user.qa_machines.order_by('pk').values_list('pk',flat=True))}

def check_revision(actual,data):
    if actual != data.get('revision'): raise ValidationError('This entry changed in another tab. Reload it before saving.')

@transaction.atomic
def mutate_directory(actor,action,data,site_id=None,machine_id=None,user_id=None):
    if action not in {'site_add','site_edit','site_delete','linac_add','linac_edit','linac_delete','user_add','user_edit','user_password','user_terminate','user_delete','user_role','user_assign'}:
        raise ValidationError('Unknown directory action.')
    # Serializes role/lifecycle decisions and rechecks the caller's current status.
    U=get_user_model()
    # Directory writes are infrequent at this scale. Lock users in a stable order
    # so cross-admin role changes cannot deadlock or remove the last administrator.
    people={u.pk:u for u in U.objects.select_for_update(no_key=True).order_by('pk')}
    locked_actor=people[actor.pk]
    if not locked_actor.is_active: raise PermissionDenied('This account is inactive.')
    actor=locked_actor
    site=Site.objects.select_for_update().filter(pk=site_id,is_deleted=False).first() if site_id else None
    machine=Machine.objects.select_for_update().select_related('site').filter(pk=machine_id,is_deleted=False,site__is_deleted=False).first() if machine_id else None
    person=people.get(user_id) if user_id else None
    if action.startswith('site_') and action!='site_add' and not site: raise ValidationError('The site is no longer available.')
    if action=='linac_add' and not site: raise ValidationError('Select an active site first.')
    if action in {'linac_edit','linac_delete'} and not machine: raise ValidationError('The linac is no longer available.')
    state=None
    if action.startswith('user_') and action!='user_add':
        if not person: raise ValidationError('User not found.')
        state,_=UserDirectoryState.objects.get_or_create(user=person)
        if state.is_deleted: raise ValidationError('This user has been deleted from the directory.')
    authorize(actor,action,site,machine,person)
    if action=='site_add':
        site=Site.objects.create(name=data['name'])
        audit(actor,'site.created',f'site:{site.pk}',after=site_values(site))
        return {'site':site.pk}
    if action in {'site_edit','site_delete'}:
        check_revision(site.revision,data)
        before=site_values(site)
        if action=='site_delete':
            if Machine.objects.filter(site=site,is_deleted=False).exists() or Instrument.objects.filter(site=site,active=True).exists():
                raise ValidationError('This site still has active linacs or instruments. Remove or retire them before deleting the site.')
            site.is_deleted=True
        else: site.name=data['name']
        site.revision+=1; site.save()
        audit(actor,'site.deleted' if site.is_deleted else 'site.edited',f'site:{site.pk}',before,site_values(site))
        return {'site':None if site.is_deleted else site.pk}
    if action=='linac_add':
        machine=Machine.objects.create(site=site,name=data['name'],serial=data['serial'])
        if not actor.is_superuser: machine.users.add(actor)
        audit(actor,'linac.created',f'machine:{machine.pk}',after=linac_values(machine)|{'assigned_users':list(machine.users.values_list('pk',flat=True))})
        return {'site':site.pk,'linac':machine.pk}
    if action in {'linac_edit','linac_delete'}:
        check_revision(machine.revision,data)
        before=linac_values(machine)
        if action=='linac_delete': machine.is_deleted=True
        else: machine.name,machine.serial=data['name'],data['serial']
        machine.revision+=1; machine.save()
        audit(actor,'linac.deleted' if machine.is_deleted else 'linac.edited',f'machine:{machine.pk}',before,linac_values(machine))
        return {'site':machine.site_id,'linac':None if machine.is_deleted else machine.pk}
    if action=='user_add':
        person=U(username=data['username'],first_name=data['first_name'],last_name=data['last_name'],email=data['email'])
        person.set_password(data['password1']); person.save()
        state=UserDirectoryState.objects.create(user=person)
        audit(actor,'account.created',f'user:{person.pk}',after=user_values(person,state))
        return {'person':person.pk}
    check_revision(state.revision,data)
    before=user_values(person,state)
    if action in {'user_terminate','user_delete'}:
        if person.pk==actor.pk: raise ValidationError('You cannot terminate or delete your current account.')
    if action in {'user_terminate','user_delete','user_role'}:
        # Lock all administrators before counting to prevent concurrent removal of the last one.
        admins=list(U.objects.filter(is_superuser=True,is_active=True))
        removing=action!='user_role' or data['privilege']=='regular'
        if person.is_superuser and person.is_active and removing and len(admins)<=1:
            raise ValidationError('At least one active administrator must remain.')
    if action=='user_edit':
        for field in ['username','first_name','last_name','email']: setattr(person,field,data[field])
    elif action=='user_password': person.set_password(data['new_password1'])
    elif action in {'user_terminate','user_delete'}:
        person.is_active=False
        if action=='user_delete': state.is_deleted=True
    elif action=='user_role': person.is_superuser=person.is_staff=(data['privilege']=='admin')
    elif action=='user_assign':
        # Keep archived assignments for historical report access; active assignments are replaced.
        old_machine_ids=list(person.qa_machines.filter(is_deleted=True).values_list('pk',flat=True))
        old_site_ids=list(person.qa_sites.filter(is_deleted=True).values_list('pk',flat=True))
        person.qa_sites.set(old_site_ids+[s.pk for s in data['sites']])
        person.qa_machines.set(old_machine_ids+[m.pk for m in data['machines']])
    person.save(); state.revision+=1; state.save()
    after=user_values(person,state)
    # Password hashes and plaintext passwords never enter the audit log.
    audit(actor,{'user_edit':'account.edited','user_password':'account.password_reset','user_terminate':'account.terminated',
        'user_delete':'account.deleted','user_role':'account.privilege_changed','user_assign':'account.assigned'}[action],
        f'user:{person.pk}',before,after)
    return {'person':None if state.is_deleted else person.pk}
