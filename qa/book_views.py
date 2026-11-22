from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404,redirect,render
from django.http import Http404
from django.urls import reverse
from django.utils import timezone
from .models import Machine,QABook
from .workbook_services import authorize_machine
from .workbook_qa_services import require_regular,start_workbook
from .workbook_qa_views import qa_sources
from .book_services import create_book
from .book_forms import BookForm,BookQAForm

@login_required
def add(request,machine_id):
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id);authorize_machine(request.user,machine)
    form=BookForm(request.POST if request.method=='POST' else None,initial={'label':str(timezone.localdate().year)})
    cancel=reverse('dashboard')+f'?linac={machine.pk}'
    if request.method=='POST' and form.is_valid():
        try:
            book=create_book(request.user,machine.pk,form.cleaned_data['label']);messages.success(request,'Book created.')
            return redirect(cancel+f'&book={book.pk}')
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/book_dialog.html',{'form':form,'title':'Add new Book','machine':machine,'cancel_url':cancel})

@login_required
def new_qa(request,pk,frequency):
    if frequency not in {'monthly','annual'}:raise Http404()
    require_regular(request.user)
    book=get_object_or_404(QABook.objects.select_related('machine__site'),pk=pk);authorize_machine(request.user,book.machine)
    sources=qa_sources(book.machine).filter(template__frequency=frequency);today=timezone.localdate();data=request.POST.copy() if request.method=='POST' else None
    if data is not None and sources.count()==1 and not data.get('source'):data['source']=str(sources.first().pk)
    form=BookQAForm(data,sources=sources,frequency=frequency,initial={'month':today.strftime('%Y-%m'),'year':today.year,'run_date':today,'source':sources.first() if sources.count()==1 else None})
    cancel=reverse('dashboard')+f'?linac={book.machine_id}&book={book.pk}'
    if request.method=='POST' and form.is_valid():
        try:
            start_workbook(request.user,machine_id=book.machine_id,source_id=form.cleaned_data['source'].pk,run_date=form.cleaned_data['run_date'],label=form.cleaned_data['label'],book_id=book.pk)
            messages.success(request,frequency.title()+' QA spreadsheet and folder created.')
            return redirect(cancel)
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/book_dialog.html',{'form':form,'title':'Add new '+frequency.title(),'machine':book.machine,'book':book,'cancel_url':cancel,'no_sources':not sources.exists(),'single_source':sources.first() if sources.count()==1 else None,'frequency_label':frequency})


@login_required
def edit(request,pk):
    from .book_lifecycle import authorize_book,rename_book
    from .book_forms import EditBookForm
    book=get_object_or_404(QABook.objects.select_related('machine__site'),pk=pk);authorize_book(request.user,book)
    form=EditBookForm(request.POST if request.method=='POST' else None,initial={'label':book.label,'revision':book.revision})
    cancel=reverse('dashboard')+f'?linac={book.machine_id}&book={pk}'
    if request.method=='POST' and form.is_valid():
        try:
            rename_book(request.user,pk,label=form.cleaned_data['label'],revision=form.cleaned_data['revision']);messages.success(request,'Book and folder renamed.')
            return redirect(cancel)
        except ValidationError as exc:
            if not QABook.objects.filter(pk=pk).exists():
                messages.info(request,'This book has already been removed.');return redirect(reverse('dashboard')+f'?linac={book.machine_id}')
            form.add_error(None,exc)
    return render(request,'qa/book_dialog.html',{'form':form,'title':'Edit Book','machine':book.machine,'book':book,'cancel_url':cancel,'edit_book':True})

@login_required
def delete(request,pk):
    from .book_lifecycle import authorize_book,deletion_preview,delete_book
    from .book_forms import DeleteBookForm
    book=get_object_or_404(QABook.objects.select_related('machine__site'),pk=pk);authorize_book(request.user,book,delete=True)
    preview=deletion_preview(book);cancel=reverse('dashboard')+f'?linac={book.machine_id}&book={pk}'
    form=DeleteBookForm(request.POST if request.method=='POST' else None,initial={'token':preview['token']})
    if request.method=='POST' and form.is_valid():
        try:
            result=delete_book(request.user,pk,confirmed=form.cleaned_data['confirm'],token=form.cleaned_data['token'])
            if result['pending']:messages.warning(request,'Book removed from the shelf. Some staged files could not yet be erased; an administrator must retry file cleanup. No staged files are publicly accessible.')
            else:messages.success(request,'Book, folder contents and affected QA reports permanently deleted.')
            return redirect(reverse('dashboard')+f'?linac={book.machine_id}')
        except ValidationError as exc:
            if not QABook.objects.filter(pk=pk).exists():
                messages.info(request,'This book has already been removed.');return redirect(reverse('dashboard')+f'?linac={book.machine_id}')
            book.refresh_from_db();preview=deletion_preview(book)
            form=DeleteBookForm({'token':preview['token']});form.is_valid();form.add_error(None,exc)
    return render(request,'qa/book_delete.html',{'book':book,'preview':preview,'form':form,'cancel_url':cancel})
