from django.urls import path
from . import views

app_name = 'architecture_app'

urlpatterns = [
    path('', views.BuildingListView.as_view(), name='building_list'),
    path('building/<int:pk>/', views.BuildingDetailView.as_view(), name='building_detail'),
    path('building/create/', views.BuildingCreateView.as_view(), name='building_create'),
    path('building/<int:pk>/update/', views.BuildingUpdateView.as_view(), name='building_update'),
    path('building/<int:pk>/delete/', views.BuildingDeleteView.as_view(), name='building_delete'),
]