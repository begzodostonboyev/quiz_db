from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.conf import settings
from rest_framework.exceptions import ValidationError

User =settings.AUTH_USER_MODEL

class Group(models.Model):
    name = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Quiz(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    max_attempts = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1)])
    passing_score = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(100)])
    is_active = models.BooleanField(default=True)

    groups = models.ManyToManyField(Group)
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Question(models.Model):
    text = models.TextField(blank=True, null=True)
    image = models.ImageField(blank=True, null=True)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)

    def clean(self):
        if not self.text and not self.image:
            raise ValidationError("Quession must have text or image")

    def __str__(self):
        return self.text or f"Question #{self.id}"

class Answer(models.Model):
    text = models.CharField()
    is_correct = models.BooleanField(default=False)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

    def __str__(self):
        return self.text

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['question'],
                condition=models.Q(is_correct=True),
                name='only_one_correct_answer'
            )
        ]

class Submission(models.Model):
    student = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.student} - {self.quiz.title}"

class SubmissionAnswer(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    answer = models.ForeignKey(Answer, on_delete=models.CASCADE)

    @property
    def is_correct(self):
        return self.answer.is_correct

    def __str__(self):
        return f"ID:{self.id}"
