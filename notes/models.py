from django.db import models

class Note(models.Model):
    title = models.CharField(max_length=100)
    subject = models.CharField(max_length=50)
    url = models.URLField()  # link to Drive/OneDrive/YouTube/etc.
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.subject}"
