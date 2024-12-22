from rest_framework import serializers
from django.contrib.auth.models import User
from .models import RateReview

class RateReviewEntrySerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = RateReview
        fields = ['id', 'rate', 'review', 'user', 'user_name']  # Tambahkan 'user_name'
