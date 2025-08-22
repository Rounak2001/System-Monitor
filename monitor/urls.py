# from django.urls import path
# from .views import ProcessDataView, LatestProcessDataView, HistoricalProcessDataView, 

# urlpatterns = [
#     path('api/process-data/', ProcessDataView.as_view(), name='process-data'),
#     path('api/process-data/latest/<str:hostname>/', LatestProcessDataView.as_view(), name='latest-process-data'),
#     path('api/process-data/history/<str:hostname>/', HistoricalProcessDataView.as_view()),
#     path('', process_tree_view, name='process-tree'),
# ]
from django.contrib import admin
from django.urls import path
from .views import (
    SystemDataView, 
    HostListView, 
    HostDetailView, 
    HistoricalSystemDataView,
    process_tree_view
)

urlpatterns = [
    path('', process_tree_view, name='process-tree'),
    # New system-based endpoints
    path('api/system-data/', SystemDataView.as_view(), name='system-data'),
    path('api/hosts/', HostListView.as_view(), name='host-list'),
    path('api/hosts/<str:hostname>/', HostDetailView.as_view(), name='host-detail'),
    path('api/hosts/<str:hostname>/history/', HistoricalSystemDataView.as_view(), name='host-history'),
]
