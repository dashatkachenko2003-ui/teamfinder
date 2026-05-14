from django import forms

from .models import Project


def validate_github_url(url):

    if url and not (
        url.startswith(
            'https://github.com/') or url.startswith('http://github.com/')
    ):
        raise forms.ValidationError(
            'Укажите ссылку на GitHub (https://github.com/...)')


class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project
        fields = ['name', 'description', 'github_url', 'status']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'status': forms.Select(),
        }

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url', '').strip()
        validate_github_url(url)
        return url
