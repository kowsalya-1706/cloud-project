from django.db import models
from django.contrib.auth.models import User

class Notification(models.Model):
    TYPES = [
        ('message', 'New Message'),
        ('request', 'Skill Request'),
        ('file', 'File Shared'),
        ('note', 'Note Shared'),
        ('accepted', 'Request Accepted'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    notif_type = models.CharField(max_length=20, choices=TYPES)
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sender} → {self.recipient}: {self.message}"