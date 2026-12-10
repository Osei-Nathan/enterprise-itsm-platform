from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsManagerOrAdmin
from assets.models import Asset, AssetStatus
from changes.models import ChangeRequest, ChangeStatus
from incidents.models import Incident, IncidentStatus
from notifications.models import Notification
from problems.models import Problem, ProblemStatus
from tickets.models import Ticket, TicketStatus


class DashboardMetricsView(APIView):
    permission_classes = [IsManagerOrAdmin]

    def get(self, request):
        open_ticket_statuses = (
            TicketStatus.OPEN,
            TicketStatus.ASSIGNED,
            TicketStatus.IN_PROGRESS,
            TicketStatus.PENDING,
        )
        active_incident_statuses = (
            IncidentStatus.DETECTED,
            IncidentStatus.INVESTIGATING,
            IncidentStatus.IDENTIFIED,
            IncidentStatus.MONITORING,
        )
        open_problem_statuses = (
            ProblemStatus.LOGGED,
            ProblemStatus.INVESTIGATING,
            ProblemStatus.ROOT_CAUSE_IDENTIFIED,
            ProblemStatus.WORKAROUND_AVAILABLE,
        )
        pending_change_statuses = (
            ChangeStatus.DRAFT,
            ChangeStatus.PENDING_APPROVAL,
            ChangeStatus.APPROVED,
            ChangeStatus.SCHEDULED,
            ChangeStatus.IMPLEMENTING,
        )

        return Response({
            'tickets': {
                'open': Ticket.objects.filter(status__in=open_ticket_statuses).count(),
                'assigned': Ticket.objects.filter(status=TicketStatus.ASSIGNED).count(),
                'resolved': Ticket.objects.filter(status=TicketStatus.RESOLVED).count(),
                'closed': Ticket.objects.filter(status=TicketStatus.CLOSED).count(),
            },
            'assets': {
                'total': Asset.objects.count(),
                'assigned': Asset.objects.filter(status=AssetStatus.ASSIGNED).count(),
                'available': Asset.objects.filter(status=AssetStatus.AVAILABLE).count(),
            },
            'incidents': {
                'active': Incident.objects.filter(status__in=active_incident_statuses).count(),
                'major': Incident.objects.filter(major_incident=True).exclude(status__in=(IncidentStatus.RESOLVED, IncidentStatus.CLOSED)).count(),
            },
            'problems': {
                'open': Problem.objects.filter(status__in=open_problem_statuses).count(),
                'resolved': Problem.objects.filter(status=ProblemStatus.RESOLVED).count(),
            },
            'changes': {
                'pending': ChangeRequest.objects.filter(status__in=pending_change_statuses).count(),
                'completed': ChangeRequest.objects.filter(status=ChangeStatus.COMPLETED).count(),
            },
            'users': {
                'active': User.objects.filter(is_active=True).count(),
            },
            'notifications': {
                'unread': Notification.objects.filter(read_at__isnull=True).count(),
            },
        })
