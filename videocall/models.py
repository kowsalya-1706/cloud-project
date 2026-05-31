from django.db import models
from django.contrib.auth.models import User

class CallLog(models.Model):
    CALL_TYPES = [('video', 'Video'), ('voice', 'Voice')]
    STATUS = [('missed', 'Missed'), ('completed', 'Completed')]

    caller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='calls_made')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='calls_received')
    call_type = models.CharField(max_length=10, choices=CALL_TYPES, default='video')
    status = models.CharField(max_length=20, choices=STATUS, default='missed')
    started_at = models.DateTimeField(auto_now_add=True)
    duration_seconds = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.caller} → {self.receiver} ({self.call_type})"
