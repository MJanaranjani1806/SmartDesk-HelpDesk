
from django import forms
from .models import Ticket


class TicketForm(forms.ModelForm):

    class Meta:
        model = Ticket

        fields = [
            'title',
            'description',
            'category',
            'priority',
            'status',
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4})
        }


class TicketStatusForm(forms.ModelForm):

    class Meta:
        model = Ticket
        fields = ['status']