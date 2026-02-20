from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Meeting
from .serializers import MeetingSerializer
from django.http import HttpResponse
# from ics import Calendar, Event
from django.utils.timezone import localtime
from .models import Participant
from .serializers import ParticipantSerializer
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
class MeetingViewSet(viewsets.ModelViewSet):
    queryset = Meeting.objects.all()
    serializer_class = MeetingSerializer

    def create(self, request, *args, **kwargs):
        start_time = request.data.get("start_time")
        end_time = request.data.get("end_time")

        conflict = Meeting.objects.filter(
            start_time__lt=end_time,
            end_time__gt=start_time
        ).exists()

        if conflict:
            return Response(
                {"error": "Meeting time conflicts"},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().create(request, *args, **kwargs)

class ParticipantViewSet(APIView):
    def get(self,request,meeting_id):
        meeting = get_object_or_404(Meeting,pk = meeting_id)
        participants = Participant.objects.filter(meeting = meeting)
        return Response({
            "message": "Success",
            "data" : ParticipantSerializer(participants,many= True).data
        },status=status.HTTP_200_OK)
    def post(self,request,meeting_id):
        meeting = get_object_or_404(Meeting,pk = meeting_id)
        data = request.data.copy()
        data['meeting'] = meeting_id
        participant_exists = Participant.objects.filter(meeting = meeting,email = data['email']).exists()
        if(participant_exists):
            return Response({
            "message": "Participants already exists",
        },status=status.HTTP_400_BAD_REQUEST)
        participants_serializer = ParticipantSerializer(data=data)
        if(participants_serializer.is_valid()):
            participants_serializer.save(meeting = meeting)
            return Response({
            "message": "Success",
        },status=status.HTTP_201_CREATED)
        
class SingleParticipantView(APIView):
    def delete(self, request, meeting_id, participant_id):
        meeting = get_object_or_404(Meeting, pk=meeting_id)
        participant = get_object_or_404(Participant, pk=participant_id, meeting=meeting)
        participant.delete()
        return Response({
            "message": "Participant deleted successfully"
        }, status=status.HTTP_200_OK)

class MeetingExports(APIView):
    def get(self, request, pk):
        meeting = get_object_or_404(Meeting, pk=pk)
        participants = Participant.objects.filter(meeting=meeting)

        start = localtime(meeting.start_time).strftime("%Y%m%dT%H%M%S")
        end = localtime(meeting.end_time).strftime("%Y%m%dT%H%M%S")

        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Meeting App//EN",
            "METHOD:REQUEST",  
            "BEGIN:VEVENT",
            f"UID:{meeting.id}@meetingapp.com",
            f"DTSTAMP:{start}",
            f"DTSTART:{start}",
            f"DTEND:{end}",
            f"SUMMARY:{meeting.title}",
            f"DESCRIPTION:{meeting.description}",
            f"ORGANIZER;CN=Organizer:mailto:mohotmohot1@gmail.com",  
        ]

       
        for p in participants:
            lines.append(
                f"ATTENDEE;CN={p.name};ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=TRUE:mailto:{p.email}"
            )

        lines += [
            "END:VEVENT",
            "END:VCALENDAR",
        ]

        ics_content = "\r\n".join(lines) + "\r\n"

        response = HttpResponse(
            ics_content,
            content_type="text/calendar; charset=utf-8"
        )
        response["Content-Disposition"] = f'attachment; filename="meeting_{meeting.id}.ics"'

        return response
