from django.urls import path
from . import views
from .directory import directory_view
from .instrument_views import catalog,worksheet_picker
from .mapping_review import mapping_review
urlpatterns = [path('', views.dashboard, name='dashboard'),
    path('machines/<int:machine_id>/new/', views.new_session,name='new_session'),
    path('machines/<int:machine_id>/baseline/<str:frequency>/',views.baseline,name='baseline'),
    path('machines/<int:machine_id>/copy-template/',views.copy_template,name='copy_template'),
    path('sessions/<int:pk>/',views.session_view,name='session'),
    path('sessions/<int:pk>/section/<str:key>/',views.session_view,name='section'),
    path('sessions/<int:pk>/section/<str:key>/instruments/',worksheet_picker,name='worksheet_instruments'),
    path('sessions/<int:pk>/review/',views.review,name='review'),
    path('sessions/<int:pk>/report/',views.report,name='report'),
    path('instruments/',catalog,name='instrument_catalog'),
    path('sites/<int:site_id>/instruments/',catalog,name='instruments'),
    path('sites/<int:site_id>/instruments/<int:instrument_id>/',catalog,name='instrument'),
    path('configuration/accounts/',directory_view,name='accounts'),
    path('configuration/mapping-review/',mapping_review,name='mapping_review'),
    path('configuration/templates/',views.templates,name='templates')]
