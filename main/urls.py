from django.urls import path

from .views import *

urlpatterns =[
    path('groups/', GroupListCreateAPIView.as_view()),
    path('groups/<int:pk>/', GroupRetrieveUpdateDestroyAPIView.as_view()),
    path('quizzes/', QuizListCreateAPIView.as_view()),
    path('quizzes/<int:pk>/', QuizRetrieveUpdateDestroyAPIView.as_view()),
    path('quizzes/full-create/', QuizCreateAPIView.as_view()),
    path('quizzes/<int:pk>/', QuizRetrieveAPIView.as_view()),
]