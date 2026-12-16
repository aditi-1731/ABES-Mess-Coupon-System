from django.conf import settings
from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthResponseSerializer(serializers.Serializer):
    status = serializers.CharField()
    database = serializers.CharField()
    demo_mode = serializers.BooleanField()
    ai_configured = serializers.BooleanField()


class HealthCheckView(APIView):
    """Public health check endpoint."""

    permission_classes = [AllowAny]
    throttle_classes = []

    @extend_schema(responses=HealthResponseSerializer)
    def get(self, request):
        db_status = "ok"
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_status = "error"

        return Response(
            {
                "status": "ok",
                "database": db_status,
                "demo_mode": settings.DEMO_MODE,
                "ai_configured": bool(settings.GEMINI_API_KEY),
            }
        )
