from rest_framework import status, permissions, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password, check_password
from django.shortcuts import get_object_or_404

from .models import Users, Events, Rsvps
from .serializers import UserSerializer, EventSerializer, RsvpSerializer


# ===================================================================
# 1. AUTHENTICATION ENDPOINTS (Function-Based Views)
# ===================================================================
# Reasoning: Auth operations (register/login) are specific single actions, 
# not standard database CRUD list/detail operations. Function views keep 
# this logic lightweight, direct, and explicit.

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register_user(request):
    """
    POST /api/auth/register/
    Registers a new user account with a securely hashed password.
    
    Expected Request Body (JSON from Flutter):
      { "full_name": "...", "email": "...", "password": "..." }
    """
    # 1. Make a copy of request.data so we can modify it (request.data is immutable by default)
    data = request.data.copy()
    
    # 2. Extract plain-text password and check if provided
    password = data.get('password')
    if not password:
        return Response({'error': 'Password is required.'}, status=status.HTTP_400_BAD_REQUEST)
    
    # 3. Security: Hash plain-text password using PBKDF2 before saving to SQL Server
    data['password_hash'] = make_password(password)
    
    # 4. Pass modified dictionary to serializer for schema validation
    serializer = UserSerializer(data=data)
    if serializer.is_valid():
        # Save user instance to SQL Server
        user = serializer.save()
        return Response({
            'message': 'User registered successfully.',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    
    # 5. If validation fails (e.g., duplicate email), return validation errors
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_user(request):
    """
    POST /api/auth/login/
    Validates user credentials against stored PBKDF2 password hashes.
    
    Expected Request Body (JSON from Flutter):
      { "email": "...", "password": "..." }
    """
    email = request.data.get('email')
    password = request.data.get('password')
    
    # Guard clause: check for missing inputs early
    if not email or not password:
        return Response({'error': 'Email and password are required.'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Query SQL Server for user matching the provided email
    try:
        user = Users.objects.get(email=email)
    except Users.DoesNotExist:
        # Generic error message prevents account enumeration attacks
        return Response({'error': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)
    
    # Verify input password against encrypted hash stored in DB
    if check_password(password, user.password_hash):
        return Response({
            'message': 'Login successful.',
            'user': UserSerializer(user).data
        }, status=status.HTTP_200_OK)
    
    return Response({'error': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)


# ===================================================================
# 2. EVENT & RSVP ENDPOINTS (Class-Based ModelViewSet)
# ===================================================================
# Reasoning: Events require standard CRUD operations (Create, List, Detail, 
# Update, Delete). ModelViewSet generates all 5 basic REST routes automatically, 
# and @action decorators let us add custom sub-routes like /rsvp/ and /attendees/.

class EventViewSet(viewsets.ModelViewSet):
    """
    Handles standard Event CRUD operations + custom RSVP/Attendee sub-routes.
    
    Automated Standard Routes:
      - GET    /api/events/          -> List all events
      - POST   /api/events/          -> Create new event
      - GET    /api/events/<id>/     -> Retrieve specific event detail
      - PUT    /api/events/<id>/     -> Update event
      - DELETE /api/events/<id>/     -> Delete event
    """
    # Fetch all events ordered by date_time descending (newest first)
    queryset = Events.objects.all().order_by('-date_time')
    serializer_class = EventSerializer

    @action(detail=True, methods=['post', 'put'], url_path='rsvp')
    def rsvp(self, request, pk=None):
        """
        POST or PUT /api/events/<id>/rsvp/
        Creates a new RSVP or updates existing status for a given user.
        
        Expected Request Body (JSON from Flutter):
          { "user_id": 1, "status": "GOING" }   # Options: 'GOING', 'MAYBE', 'NOT_GOING'
        """
        # self.get_object() fetches the Event model using the <id> in the URL
        event = self.get_object()
        
        # Read user_id and status from the request body
        user_id = request.data.get('user_id')
        new_status = request.data.get('status', 'GOING')

        if not user_id:
            return Response({'error': 'user_id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Verify user exists in database or raise 404
        user = get_object_or_404(Users, id=user_id)

        # Atomic create-or-update pattern:
        # Searches DB for matching (event, user). Updates status if found, creates row if missing.
        rsvp_obj, created = Rsvps.objects.update_or_create(
            event=event,
            user=user,
            defaults={'status': new_status}
        )

        return Response({
            'message': 'RSVP created successfully.' if created else 'RSVP updated successfully.',
            'rsvp': RsvpSerializer(rsvp_obj).data
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(detail=True, methods=['get'], url_path='attendees')
    def attendees(self, request, pk=None):
        """
        GET /api/events/<id>/attendees/
        Returns attendee list and count breakdown for a specific event.
        """
        event = self.get_object()
        
        # SQL Query: SELECT * FROM rsvps WHERE event_id = <event.id>
        rsvps = Rsvps.objects.filter(event=event)
        
        # Aggregate statistics directly using DB query counts
        breakdown = {
            'GOING': rsvps.filter(status='GOING').count(),
            'MAYBE': rsvps.filter(status='MAYBE').count(),
            'NOT_GOING': rsvps.filter(status='NOT_GOING').count(),
            'TOTAL': rsvps.count()
        }

        return Response({
            'event_id': event.id,
            'breakdown': breakdown,
            # many=True is required when serializing a list/queryset of multiple objects
            'attendees': RsvpSerializer(rsvps, many=True).data
        }, status=status.HTTP_200_OK)