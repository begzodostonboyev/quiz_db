from django.urls import path
from rest_framework_simplejwt.views import (TokenObtainPairView, TokenRefreshView,)
from .views import *
urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('my-accaunt/', UserRetrieveAPIView.as_view()),
    path('admins/', AdminListCreateAPIView.as_view()),
    path('admins/<int:pk>/', AdminRetrieveUpdateDestroyAPIView.as_view()),
    path('teachers/', TeacherListCreateAPIView.as_view()),
    path('teachers/<int:pk>/', TeacherRetrieveUpdateDestroyAPIView.as_view()),
    path('students/', StudentListCreateAPIView.as_view()),
    path('students/<int:pk>/', StudentRetrieveUpdateDestroyAPIView.as_view()),

]
