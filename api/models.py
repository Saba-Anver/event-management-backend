from django.db import models


class Users(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    email = models.CharField(unique=True, max_length=255)
    password_hash = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.name


class Events(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    date_time = models.DateTimeField()
    location = models.CharField(max_length=255)
    created_by = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='created_by')
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)

    class Meta:
        db_table = 'events'

    def __str__(self):
        return self.title


class Rsvps(models.Model):
    # Valid choices matching your CHECK constraint in SQL Server
    STATUS_CHOICES = [
        ('GOING', 'Going'),
        ('NOT_GOING', 'Not Going'),
        ('MAYBE', 'Maybe'),
    ]

    id = models.AutoField(primary_key=True)
    event = models.ForeignKey(Events, on_delete=models.CASCADE, db_column='event_id')
    user = models.ForeignKey(Users, on_delete=models.DO_NOTHING, db_column='user_id')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='NOT_GOING')
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)

    class Meta:
        db_table = 'rsvps'
        unique_together = (('event', 'user'),)

    def __str__(self):
        return f"{self.user.name} - {self.event.title} ({self.status})"