from rest_framework import serializers

from core.artificial_intelligence.models import Agent
from core.artificial_intelligence.helpers import create_opensearch_index


class AgentSerializer(serializers.ModelSerializer):
    tools = serializers.JSONField(required=False)

    class Meta:
        model = Agent
        fields = [
            "id",
            "name",
            "system_prompt",
            "opensearch_index",
            "tools",
            "provider",
            "created_at",
            "updated_at",
            "user",
        ]
        read_only_fields = ["id", "opensearch_index", "created_at", "updated_at", "user"]


    def validate(self, data):
        user = self.context.get("user")
        request = self.context.get("request")
        is_create = request.method == 'POST'

        if is_create:
            data["user"] = user
            data["opensearch_index"] = create_opensearch_index()

        return data

    def validate_provider(self, value: str) -> str:
        if not isinstance(value, str):
            raise serializers.ValidationError("Invalid provider")

        normalized = value.upper()
        allowed = [choice[0] for choice in Agent.PROVIDERS_CHOICES]
        if normalized in allowed:
            return normalized

        raise serializers.ValidationError(
            f"Invalid provider. Allowed values: {', '.join(allowed)}"
        )


class AgentGetOrCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=64)


class AgentExecuteSerializer(serializers.Serializer):
    message = serializers.CharField()

