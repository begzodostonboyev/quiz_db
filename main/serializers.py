from rest_framework import serializers
from rest_framework.generics import get_object_or_404
from .models import *
from users.models import User
from django.db import transaction
from users.serializzers import UserSerializer
class GroupSerializer(serializers.ModelSerializer):
    teacher = serializers.IntegerField(required=False)

    class Meta:
        model = Group
        fields = ('id', 'name', 'teacher', 'created_at')
        extra_kwargs = {
            'teacher': {'required': False},
        }

    def create(self, validated_data):
        teacher = None

        if validated_data.get('teacher'):
            teacher_id = validated_data.pop('teacher')
            teacher = get_object_or_404(User, pk=teacher_id, role='Teacher')
        group = Group.objects.create(**validated_data)
        if teacher:
            teacher.groups.add(group)
        return group

class QuizSafeSerializer(serializers.ModelSerializer):
    teacher = UserSerializer(read_only=True)
    groups = GroupSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = '__all__'

class QuizSerializer(serializers.ModelSerializer):

    class Meta:
        model = Quiz
        fields = '__all__'

from rest_framework import serializers
from django.db import transaction
from .models import Quiz, Question, Answer, Group


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['id', 'text', 'is_correct']


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, write_only=True)

    class Meta:
        model = Question
        fields = ['id', 'text', 'image', 'answers']

    def validate(self, attrs):
        if not attrs.get("text") and not attrs.get("image"):
            raise serializers.ValidationError(
                "Question must have text or image."
            )

        answers = attrs.get("answers", [])
        correct_count = sum(1 for a in answers if a.get("is_correct"))

        if correct_count != 1:
            raise serializers.ValidationError(
                "Each question must have exactly ONE correct answer."
            )

        return attrs


class QuizCreateSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, write_only=True)
    groups = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Group.objects.all()
    )

    class Meta:
        model = Quiz
        fields = [
            'id',
            'title',
            'description',
            'max_attempts',
            'passing_score',
            'is_active',
            'groups',
            'questions',
            'teacher'
        ]

    def create(self, validated_data):
        questions_data = validated_data.pop('questions')
        groups = validated_data.pop('groups')

        user = self.context['request'].user
        if user.role == "Teacher":
            validated_data['teacher'] = user

        with transaction.atomic():
            quiz = Quiz.objects.create(**validated_data)
            quiz.groups.set(groups)

            for q_data in questions_data:
                answers_data = q_data.pop('answers')
                question = Question.objects.create(quiz=quiz, **q_data)

                for ans in answers_data:
                    Answer.objects.create(question=question, **ans)

        return quiz

class QuizGetSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True, source='answer_set')

    class Meta:
        model = Question
        fields = ['id', 'text', 'image', 'answer']

class QuizGetSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True, source='question_set')
    groups = serializers.SerializerMethodField()
    teacher = UserSerializer(read_only=True)

    class Meta:
        model = Quiz
        fields = ['id','title', 'description', 'max_attempts', 'passing_score', 'is_actie', 'teacher', 'groups', 'created_at', 'questions']
