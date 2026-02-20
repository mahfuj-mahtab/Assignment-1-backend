from rest_framework import serializers
from .models import Meeting, Participant


class ParticipantSerializer(serializers.ModelSerializer):

    class Meta:
        model = Participant
        fields = "__all__"

    def validate(self, data):
        meeting = data.get("meeting")
        email = data.get("email")

        if Participant.objects.filter(meeting=meeting, email=email).exists():
            raise serializers.ValidationError(
                "Participant with this email already exists in this meeting."
            )

        return data


class MeetingSerializer(serializers.ModelSerializer):
    participants = ParticipantSerializer(many=True, read_only=True)

    class Meta:
        model = Meeting
        fields = "__all__"
