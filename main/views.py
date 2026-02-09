from django.shortcuts import render
from rest_framework.generics import RetrieveAPIView, CreateAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from users.permissions import *
from .serializers import *
from .models import *
from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied


class GroupListCreateAPIView(ListCreateAPIView):

    queryset = Group.objects.all()
    serializer_class = GroupSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'Teacher':
            return user.groups.all()
        return self.queryset.all()

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminorTeacher(),)
        return (IsAdmin(),)

class GroupRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'Teacher':
            return user.groups.all()
        return self.queryset.all()

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return (IsAdminorTeacher(),)
        return (IsAdmin(),)

class QuizListCreateAPIView(ListCreateAPIView):
    queryset = Quiz.objects.all()

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.queryset.none()

        if user.role == 'Admin':
            return self.queryset.all()
        elif user.role == 'Teacher':
            return self.queryset.filter(teacher=user)
        else:
            student_groups = user.groups.all()
            return self.queryset.filter(groups__in=student_groups).distinct()

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAdminorTeacher()]
    def get_serializer_class(self):
        if self.request.method in permissions.SAFE_METHODS:
            return QuizSafeSerializer
        return QuizSerializer

    def perform_create(self, serializer):
        user = self.request.user

        if user.role == "Teacher":
            teacher_groups = user.groups.all()
            serializer_groups =[obj.id for obj in serializer.validated_data['groups']]

            allowed_groups = teacher_groups.filter(id__in=serializer_groups)

            quiz = serializer.save(teacher=user)
            quiz.groups.set(allowed_groups.values_list('id', flat=True))

            serializer.save(teacher=user)
        elif user.role == "Admin":
            serializer.save()
        else:
            raise PermissionDenied(
                detail="Only Teacher or Admin can create quiz"
            )

class QuizRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Quiz.objects.all()

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [IsAuthenticated()]
        return [IsAdminOrTeacher()]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.queryset.none()

        elif user.role == "Admin":
            return self.queryset.all()

        elif user.role == "Teacher":
            return self.queryset.filter(teacher=user)

        else:
            student_groups = user.groups.all()
            return self.queryset.filter(
                groups__in=student_groups
            ).distinct()

    def get_serializer_class(self):
        if self.request.method in permissions.SAFE_METHODS:
            return QuizSafeSerializer
        return QuizSerializer

    def perform_update(self, serializer):
        user = self.request.user
        instance = serializer.instance

        if user.role == "Teacher":

            if instance.teacher != user:
                raise PermissionDenied(
                    detail="Only Teacher can update own quiz!")
            else:
                teacher_groups = user.groups.all()
                serializer_groups = [obj.id for obj in serializer.validated_data['groups']]

                allowed_groups = teacher_groups.filter(id__in=serializer_groups)

                quiz = serializer.save(teacher=user)
                quiz.groups.set(allowed_groups.values_list('id', flat=True))

        else:
            serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user

        if user.role == "Teacher":
            if instance.teacher == user:
                instance.delete()
            else:
                raise PermissionDenied(
                    detail="Only Teacher can delete own quiz!"
                )
        else:
            instance.delete()

class QuizCreateAPIView(CreateAPIView):
    permission_classes = [IsAdminorTeacher]
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer


class QuizRetrieveAPIView(RetrieveAPIView):
    queryset = Quiz.objects.all()
    serializer_class = QuizGetSerializer

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return self.queryset.none()

        if user.role == 'Admin':
            return self.queryset.all()
        elif user.role == 'Teacher':
            return self.queryset.filter(teacher=user)
        else:
            student_groups = user.groups.all()
            return self.queryset.filter(groups__in=student_groups).distinct()

