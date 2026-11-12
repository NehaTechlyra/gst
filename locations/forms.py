from django import forms

from company_settings.models import Location, LocationType


class LocationForm(forms.ModelForm):
    location_type_name = forms.CharField(max_length=150, label="Location type")

    class Meta:
        model = Location
        fields = [
            "name", "code", "manager_name", "manager_phone",
            "manager_email", "address_line1", "address_line2", "city", "state",
            "country", "postal_code", "phone", "working_hours", "status",
        ]
        widgets = {
            "address_line1": forms.TextInput(attrs={"class": "form-control"}),
            "address_line2": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.location_type_id:
            self.fields["location_type_name"].initial = self.instance.location_type.name

    def save(self, commit=True):
        instance = super().save(commit=False)
        type_name = (self.cleaned_data.get("location_type_name") or "Branch").strip()
        location_type, _ = LocationType.objects.get_or_create(name=type_name)
        instance.location_type = location_type
        if commit:
            instance.save()
            self.save_m2m()
        return instance
