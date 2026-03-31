from rest_framework import serializers


class RetrieveContextSerializer(serializers.Serializer):
    query = serializers.CharField()
    top_k = serializers.IntegerField(min_value=1, default=5)
