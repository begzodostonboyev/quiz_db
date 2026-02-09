from rest_framework.generics import ListCreateAPIView,RetrieveAPIView, RetrieveUpdateDestroyAPIView
from .permissions import *
from .serializzers import *
from .models import User
from main.models import Group
from rest_framework import permissions

class UserRetrieveAPIView(RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    queryset = User.objects.filter()
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

class AdminListCreateAPIView(ListCreateAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role='Admin')
    serializer_class = AdminSerializer

class AdminRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role='Admin')
    serializer_class = AdminSerializer

class TeacherListCreateAPIView(ListCreateAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role='Teacher')
    serializer_class = TeacherSerializer

class TeacherRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdmin]

    queryset = User.objects.filter(role='Teacher')
    serializer_class = TeacherSerializer

class StudentListCreateAPIView(ListCreateAPIView):
    queryset = User.objects.filter(role='Student')
    serializer_class = StudentSerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminorTeacher(),)
        return (IsAdmin(),)

class StudentRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = User.objects.filter(role='Student')
    serializer_class = StudentSerializer
    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminorTeacher(),)
        return (IsAdmin(),)
