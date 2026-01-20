from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Conversation(models.Model):
    participants = models.ManyToManyField(User, related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def get_other_participant(self, user):
        """Получить второго участника беседы"""
        return self.participants.exclude(id=user.id).first()

    def soft_delete(self):
        """Мягкое удаление беседы"""
        self.is_active = False
        self.save()

    def __str__(self):
        return f"Conversation {self.id}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    last_seen = models.DateTimeField(default=timezone.now)

    def is_online(self) -> bool:
        return self.last_seen >= timezone.now() - timedelta(minutes=2)

    def __str__(self):
        return f"Profile({self.user.username})"

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f'{self.sender.username}: {self.content[:20]}'

    def soft_delete(self):
        """Мягкое удаление сообщения"""
        self.is_deleted = True
        self.content = "Сообщение удалено"
        self.save()