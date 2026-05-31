from django.db import models
from django.contrib.auth.models import User

class SharedFile(models.Model):
    FILE_TYPES = [
        ('pdf', 'PDF'),
        ('doc', 'Document'),
        ('note', 'Note'),
        ('image', 'Image'),
        ('other', 'Other'),
    ]

    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_files')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_files')
    file = models.FileField(upload_to='shared_files/')
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, default='other')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.sender} → {self.receiver}: {self.title}"

    def filename(self):
        return self.file.name.split('/')[-1]

    def file_icon(self):
        ext = self.file.name.split('.')[-1].lower()
        icons = {
            'pdf': '📄',
            'doc': '📝', 'docx': '📝',
            'xls': '📊', 'xlsx': '📊',
            'png': '🖼️', 'jpg': '🖼️', 'jpeg': '🖼️',
            'zip': '🗜️',
            'txt': '📃',
        }
        return icons.get(ext, '📎')