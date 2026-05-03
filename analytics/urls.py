from django.urls import path
from . import views

urlpatterns = [
    path('',                              views.dashboard,     name='dashboard'),
    path('api/data/',                     views.api_data,      name='api_data'),
    path('login/',                        views.login_view,    name='login'),
    path('logout/',                       views.logout_view,   name='logout'),
    path('admin-panel/',                  views.admin_panel,   name='admin_panel'),
    path('admin-panel/user/add/',         views.user_add,      name='user_add'),
    path('admin-panel/user/delete/<str:username>/', views.user_delete, name='user_delete'),
    path('admin-panel/user/edit/<str:username>/',   views.user_edit,   name='user_edit'),
    path('admin-panel/upload/',           views.upload_data,        name='upload_data'),
    path('admin-panel/bulk-users/',       views.bulk_upload_users,  name='bulk_upload_users'),
]
