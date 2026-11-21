from django.urls import path
from . import views,branding
from .directory import directory_view
from . import workbook_views, workbook_qa_views, workbook_report_views,preparation_views
urlpatterns = [path('organization-logo/',branding.image,name='organization_logo'),
    path('configuration/logo/',branding.manage,name='manage_logo'),path('', views.dashboard, name='dashboard'),
    path('machines/<int:machine_id>/workbooks/new/',workbook_qa_views.new_run,name='new_workbook_qa'),
    path('workbook-qa/<int:pk>/open/',workbook_qa_views.open_file,name='workbook_qa_open'),
    path('workbook-qa/files/<int:pk>/',workbook_qa_views.download,name='workbook_qa_download'),
    path('machines/<int:machine_id>/trends/',workbook_report_views.choose,name='workbook_trend_choose'),
    path('report-sources/<int:pk>/',workbook_report_views.source_download,name='report_source_download'),
    path('trend-reports/<int:pk>/',workbook_report_views.report,name='workbook_trend_report'),
    path('machines/<int:machine_id>/new/', views.new_session,name='new_session'),
    path('machines/<int:machine_id>/baseline/<str:frequency>/',views.baseline,name='baseline'),
    path('machines/<int:machine_id>/copy-template/',views.copy_template,name='copy_template'),
    path('sessions/<int:pk>/',views.session_view,name='session'),
    path('sessions/<int:pk>/section/<str:key>/',views.session_view,name='section'),
    path('sessions/<int:pk>/review/',views.review,name='review'),
    path('sessions/<int:pk>/report/',views.report,name='report'),
    path('configuration/accounts/',directory_view,name='accounts'),
    path('configuration/templates/',workbook_views.templates,name='templates'),
    path('configuration/templates/prepare/',preparation_views.upload,name='preparation_upload'),
    path('configuration/templates/prepare/<int:pk>/',preparation_views.review,name='preparation_review'),
    path('configuration/templates/prepared/<int:pk>/',preparation_views.result,name='prepared_workbook'),
    path('configuration/templates/prepared/<int:pk>/golden/',preparation_views.save_golden,name='prepared_save_golden'),
    path('configuration/templates/prepared/<int:pk>/download/',preparation_views.download,name='prepared_download'),
    path('configuration/template-files/<int:pk>/',workbook_views.download,name='workbook_download')]
