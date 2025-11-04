from django.urls import path, include
from rest_framework import routers
from rest_framework.authtoken.views import obtain_auth_token

from .views import WorkerViewSet


router_v1 = routers.DefaultRouter()
router_v1.register('workers', WorkerViewSet)

urlpatterns = [
    path('', include(router_v1.urls)),
    path('token-auth/', obtain_auth_token, name='token-auth'),
]
