from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Your name', 'autocomplete': 'name',
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-control', 'placeholder': 'you@example.com', 'autocomplete': 'email',
    }))
    subject = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'A role, a project, an idea…',
    }))
    body = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'form-control', 'placeholder': 'Tell me a little about it.', 'rows': 5,
    }))
