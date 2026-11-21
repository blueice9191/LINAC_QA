"""Organization branding: raster validation, audited replacement, public login image."""
from hashlib import sha256
from io import BytesIO
import uuid,warnings
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import transaction
from django.http import Http404,HttpResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_POST,require_GET
from PIL import Image
from .models import OrganizationBranding,UserPreference
from .services import audit
from .workbook_services import private_path,read_version

class LogoForm(forms.Form):
    logo=forms.FileField(label='Logo image',widget=forms.ClearableFileInput(attrs={'accept':'image/png,image/jpeg,image/webp'}))
    revision=forms.IntegerField(min_value=1,widget=forms.HiddenInput)


def context(request):
    logo=OrganizationBranding.objects.filter(pk=1).first()
    preference=UserPreference.objects.filter(user=request.user).first() if request.user.is_authenticated else None
    return {'background_motion':preference.background_motion if preference else True,'ui_theme':preference.theme if preference else 'charcoal','theme_choices':UserPreference._meta.get_field('theme').choices,'organization_logo':logo if logo and logo.relative_path else None,
        'logo_form':LogoForm(initial={'revision':logo.revision if logo else 1})}


def change_logo(user,*,revision,data=None,confirmed=False):
    if not user.is_superuser:raise PermissionDenied('Only administrators can change the organization logo.')
    prepared=None
    if data is not None:
        if not data or len(data)>5*1024*1024:raise ValidationError('Choose a PNG, JPEG or WebP image up to 5 MB.')
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error',Image.DecompressionBombWarning)
                with Image.open(BytesIO(data)) as image:
                    if image.format not in {'PNG','JPEG','WEBP'} or image.width*image.height>12000000:
                        raise ValueError('Unsupported image')
                    image.load();image.thumbnail((1600,800));output=BytesIO()
                    image.convert('RGBA').save(output,format='PNG');prepared=output.getvalue()
        except Exception as exc:raise ValidationError('Choose a readable PNG, JPEG or WebP image under 12 megapixels.') from exc
    elif not confirmed:raise ValidationError('Confirm logo removal.')
    written=None
    try:
        with transaction.atomic():
            logo,_=OrganizationBranding.objects.get_or_create(pk=1)
            logo=OrganizationBranding.objects.select_for_update().get(pk=1)
            if logo.revision!=revision:raise ValidationError('The logo changed in another tab. Reload Setting before saving.')
            before={'path':logo.relative_path,'sha256':logo.sha256,'revision':logo.revision}
            old=logo.relative_path
            if prepared is not None:
                logo.relative_path='Logo/logo_'+uuid.uuid4().hex+'.png';written=private_path(logo.relative_path)
                written.parent.mkdir(parents=True,exist_ok=True);written.write_bytes(prepared)
                logo.sha256=sha256(prepared).hexdigest();logo.size=len(prepared);logo.content_type='image/png'
            else:logo.relative_path='';logo.sha256='';logo.size=0;logo.content_type=''
            logo.revision+=1;logo.save()
            audit(user,'branding.updated' if prepared is not None else 'branding.removed','organization-logo',before,
                {'path':logo.relative_path,'sha256':logo.sha256,'revision':logo.revision})
            if old:transaction.on_commit(lambda:private_path(old).unlink(missing_ok=True),robust=True)
            return logo
    except Exception:
        if written:written.unlink(missing_ok=True)
        raise


@login_required
@require_POST
def manage(request):
    if not request.user.is_superuser:raise PermissionDenied('Administrator access required.')
    try:
        if request.POST.get('action')=='remove':
            change_logo(request.user,revision=int(request.POST.get('revision','0')),confirmed=request.POST.get('confirm')=='on')
        else:
            form=LogoForm(request.POST,request.FILES)
            if not form.is_valid():raise ValidationError('Choose a logo image and reload the page if it changed.')
            upload=form.cleaned_data['logo']
            change_logo(request.user,revision=form.cleaned_data['revision'],data=upload.read(5*1024*1024+1))
        messages.success(request,'Organization logo saved.')
    except (ValidationError,ValueError) as exc:messages.error(request,'; '.join(exc.messages) if isinstance(exc,ValidationError) else 'Invalid logo revision.')
    return redirect('accounts')


@require_GET
def image(request):
    logo=OrganizationBranding.objects.filter(pk=1).first()
    if not logo or not logo.relative_path:raise Http404()
    try:data=read_version(logo)
    except ValidationError:raise Http404()
    response=HttpResponse(data,content_type='image/png');response['X-Content-Type-Options']='nosniff';response['Cache-Control']='no-store'
    return response


@login_required
@require_POST
def theme(request):
    value=request.POST.get('theme')
    if value not in dict(UserPreference._meta.get_field('theme').choices):
        return HttpResponse('Choose a valid theme.',status=400)
    with transaction.atomic():
        preference,_=UserPreference.objects.select_for_update().get_or_create(user=request.user)
        before=preference.theme;preference.theme=value;preference.save(update_fields=['theme'])
        audit(request.user,'profile.theme_changed',f'user:{request.user.pk}',{'theme':before},{'theme':value})
    return redirect('accounts')

@login_required
@require_POST
def motion(request):
    value=request.POST.get('background_motion')
    if value not in {'on','off'}: return HttpResponse('Choose on or off.',status=400)
    with transaction.atomic():
        preference,_=UserPreference.objects.select_for_update().get_or_create(user=request.user)
        before=preference.background_motion;preference.background_motion=value=='on';preference.save(update_fields=['background_motion'])
        audit(request.user,'profile.background_changed',f'user:{request.user.pk}',{'enabled':before},{'enabled':preference.background_motion})
    return redirect('accounts')
