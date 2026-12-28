from django import forms
from .models import ChatMessage


class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ['message', 'recipient', 'trip']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Введите ваше сообщение...',
                'style': 'resize: none;'
            }),
            'recipient': forms.HiddenInput(),
            'trip': forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['message'].label = ''


class DirectMessageForm(forms.Form):
    recipient = forms.IntegerField(widget=forms.HiddenInput())
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Напишите сообщение пользователю...',
            'style': 'resize: none;'
        }),
        label=''
    )