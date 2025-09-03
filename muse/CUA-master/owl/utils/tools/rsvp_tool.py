import json
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

from .email_tool import EmailToolkit
from camel.toolkits import FunctionTool

@dataclass
class RSVPEvent:
    event_id: str
    title: str
    description: str
    date: str
    time: str
    location: str
    organizer: str
    organizer_email: str
    invitees: List[str]
    responses: Dict[str, str] = None
    max_attendees: Optional[int] = None

    def __post_init__(self):
        if self.responses is None:
            self.responses = {}

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'RSVPEvent':
        return cls(**data)

class RSVPToolkit:
    """A toolkit for managing event RSVPs and sending invitations."""

    def __init__(self):
        """Initialize the RSVP toolkit with email capabilities."""
        self.email_toolkit = EmailToolkit()
        self.events: Dict[str, RSVPEvent] = {}

    def create_event(self,
                    title: str,
                    description: str,
                    date: str,
                    time: str,
                    location: str,
                    organizer: str,
                    organizer_email: str,
                    invitees: List[str],
                    max_attendees: Optional[int] = None) -> str:
        """
        Create a new event and send invitations.

        Args:
            title (str): Event title
            description (str): Event description
            date (str): Event date (YYYY-MM-DD)
            time (str): Event time (HH:MM)
            location (str): Event location
            organizer (str): Name of event organizer
            organizer_email (str): Email of event organizer
            invitees (List[str]): List of invitee email addresses
            max_attendees (Optional[int]): Maximum number of attendees (if limited)

        Returns:
            str: JSON string with the result of event creation and invitation sending
        """
        try:
            # Generate unique event ID
            event_id = f"{title.lower().replace(' ', '-')}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

            # Create event object
            event = RSVPEvent(
                event_id=event_id,
                title=title,
                description=description,
                date=date,
                time=time,
                location=location,
                organizer=organizer,
                organizer_email=organizer_email,
                invitees=invitees,
                max_attendees=max_attendees
            )

            # Store event
            self.events[event_id] = event

            # Send invitations
            self._send_invitations(event)

            return json.dumps({
                "status": "success",
                "message": f"Event '{title}' created successfully with ID: {event_id}",
                "event_id": event_id,
                "event_details": event.to_dict()
            })

        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Failed to create event: {str(e)}"
            })

    def _send_invitations(self, event: RSVPEvent) -> None:
        """Send email invitations to all invitees."""
        for invitee_email in event.invitees:
            # Create invitation email
            subject = f"RSVP: {event.title}"
            body = self._create_invitation_email(event, invitee_email)

            # Send email using email toolkit
            self.email_toolkit.send_email(
                # to=invitee_email,
                subject=subject,
                body=body
            )

    def _create_invitation_email(self, event: RSVPEvent, invitee_email: str) -> str:
        """Create the invitation email body with RSVP links."""
        rsvp_yes_link = f"http://your-domain.com/rsvp?event={event.event_id}&email={invitee_email}&response=yes"
        rsvp_no_link = f"http://your-domain.com/rsvp?event={event.event_id}&email={invitee_email}&response=no"

        email_body = f"""
You are invited to:

{event.title}

Description: {event.description}
Date: {event.date}
Time: {event.time}
Location: {event.location}
Organized by: {event.organizer}

Please RSVP by clicking one of these links:
Yes, I will attend: {rsvp_yes_link}
No, I cannot attend: {rsvp_no_link}

"""
        return email_body

    def process_rsvp(self, event_id: str, email: str, response: str) -> str:
        """
        Process an RSVP response from an invitee.

        Args:
            event_id (str): The ID of the event
            email (str): The email address of the respondent
            response (str): The response ('yes' or 'no')

        Returns:
            str: JSON string with the result of the RSVP processing
        """
        try:
            if event_id not in self.events:
                return json.dumps({
                    "status": "error",
                    "message": f"Event with ID {event_id} not found"
                })

            event = self.events[event_id]

            if email not in event.invitees:
                return json.dumps({
                    "status": "error",
                    "message": f"Email {email} not found in invitee list"
                })

            # Check if max attendees limit would be exceeded
            if (response.lower() == 'yes' and
                event.max_attendees is not None and
                len([r for r in event.responses.values() if r.lower() == 'yes']) >= event.max_attendees):
                return json.dumps({
                    "status": "error",
                    "message": "Sorry, the event has reached its maximum number of attendees"
                })

            # Record the response
            event.responses[email] = response.lower()

            # Send confirmation email
            self._send_rsvp_confirmation(event, email, response)

            return json.dumps({
                "status": "success",
                "message": f"RSVP response '{response}' recorded for {email}",
                "event_details": event.to_dict()
            })

        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Failed to process RSVP: {str(e)}"
            })

    def _send_rsvp_confirmation(self, event: RSVPEvent, email: str, response: str) -> None:
        """Send a confirmation email for an RSVP response."""
        subject = f"RSVP Confirmation: {event.title}"

        if response.lower() == 'yes':
            body = f"""
Thank you for your RSVP to {event.title}!

We look forward to seeing you on:
Date: {event.date}
Time: {event.time}
Location: {event.location}

If your plans change, please let us know.
"""
        else:
            body = f"""
Thank you for responding to the invitation to {event.title}.

We're sorry you won't be able to join us, but we appreciate you letting us know.
"""

        self.email_toolkit.send_email(
            # to=email,
            subject=subject,
            body=body
        )

    def get_event_status(self, event_id: str) -> str:
        """
        Get the current status of an event including RSVPs.

        Args:
            event_id (str): The ID of the event

        Returns:
            str: JSON string with the event status and RSVP counts
        """
        try:
            if event_id not in self.events:
                return json.dumps({
                    "status": "error",
                    "message": f"Event with ID {event_id} not found"
                })

            event = self.events[event_id]

            # Count responses
            yes_count = len([r for r in event.responses.values() if r.lower() == 'yes'])
            no_count = len([r for r in event.responses.values() if r.lower() == 'no'])
            pending_count = len(event.invitees) - len(event.responses)

            return json.dumps({
                "status": "success",
                "event_details": event.to_dict(),
                "rsvp_summary": {
                    "attending": yes_count,
                    "not_attending": no_count,
                    "pending": pending_count,
                    "total_invited": len(event.invitees)
                }
            })

        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Failed to get event status: {str(e)}"
            })

    def send_reminder(self, event_id: str) -> str:
        """
        Send reminder emails to invitees who haven't responded.

        Args:
            event_id (str): The ID of the event

        Returns:
            str: JSON string with the result of sending reminders
        """
        try:
            if event_id not in self.events:
                return json.dumps({
                    "status": "error",
                    "message": f"Event with ID {event_id} not found"
                })

            event = self.events[event_id]

            # Get list of invitees who haven't responded
            pending_invitees = [email for email in event.invitees if email not in event.responses]

            if not pending_invitees:
                return json.dumps({
                    "status": "success",
                    "message": "No pending RSVPs to remind"
                })

            # Send reminders
            for email in pending_invitees:
                subject = f"Reminder: RSVP for {event.title}"
                body = self._create_invitation_email(event, email)
                body = "This is a friendly reminder to RSVP:\n\n" + body

                self.email_toolkit.send_email(
                    # to=email,
                    subject=subject,
                    body=body
                )

            return json.dumps({
                "status": "success",
                "message": f"Sent reminders to {len(pending_invitees)} invitees",
                "reminded_count": len(pending_invitees)
            })

        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"Failed to send reminders: {str(e)}"
            })
    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of all RSVP tools.

        Returns:
            List[FunctionTool]: A list of RSVP-related function tools.
            """
        create_event_tool = FunctionTool(self.create_event)
        process_rsvp_tool = FunctionTool(self.process_rsvp)
        get_event_status_tool = FunctionTool(self.get_event_status)
        send_reminder_tool = FunctionTool(self.send_reminder)
        return [create_event_tool, process_rsvp_tool, get_event_status_tool, send_reminder_tool]

# Create individual function tools for direct use
try:
    rsvp_toolkit = RSVPToolkit()
except Exception as e:
    print(f"Warning: {e}")
    print("RSVP tools will not be available.")
    rsvp_toolkit = None
