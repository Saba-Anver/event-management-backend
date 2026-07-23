from rest_framework import serializers
from .models import Users, Events, Rsvps


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = ['id', 'name', 'email', 'password_hash', 'created_at']
        extra_kwargs = {
            # Security: Never return the hashed password in GET responses to Flutter
            'password_hash': {'write_only': True} 
        }


class EventSerializer(serializers.ModelSerializer):
    # Optional: Embeds creator's user info inside the event JSON response
    created_by_detail = UserSerializer(source='created_by', read_only=True)

    class Meta:
        model = Events
        fields = [
            'id', 
            'title', 
            'description', 
            'date_time', 
            'location', 
            'created_by', 
            'created_by_detail', 
            'created_at'
        ]


class RsvpSerializer(serializers.ModelSerializer):
    # Embeds full user & event details when fetching RSVPs
    user_detail = UserSerializer(source='user', read_only=True)
    event_detail = EventSerializer(source='event', read_only=True)

    class Meta:
        model = Rsvps
        fields = [
            'id', 
            'event', 
            'user', 
            'status', 
            'updated_at', 
            'user_detail', 
            'event_detail'
        ]