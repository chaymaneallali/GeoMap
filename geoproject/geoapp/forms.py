from django import forms
from django.core.validators import FileExtensionValidator

class UnifiedFileImportForm(forms.Form):
    file = forms.FileField(
        label="Upload CSV, Excel, or SHP (ZIP format)",
        help_text="Accepted formats: .csv, .xls, .xlsx, .zip (max 10MB)",
        validators=[FileExtensionValidator(allowed_extensions=['csv', 'xls', 'xlsx', 'zip'])]
    )
    point_limit = forms.IntegerField(
        label="Max Features to Import",
        min_value=1,
        max_value=5000,
        required=False,
        initial=100,
        help_text="Maximum 5000 features"
    )

class ColumnMappingForm(forms.Form):
    IMPORT_MODES = (
        ('wkt', 'WKT Geometry Column'),
        ('xy', 'Separate X (Longitude) and Y (Latitude) Columns()'),
        ('coords_list', 'Single Column with Coordinate List'),
    )

    import_mode = forms.ChoiceField(
        label='Import Mode', 
        choices=IMPORT_MODES, 
        required=True,
        widget=forms.RadioSelect
    )
    name_column = forms.ChoiceField(
        label='Name Column (optional)', 
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    wkt_column = forms.ChoiceField(
        label='WKT Geometry Column', 
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    x_column = forms.ChoiceField(
        label='Longitude Column (X)', 
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    y_column = forms.ChoiceField(
        label='Latitude Column (Y)', 
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    coords_column = forms.ChoiceField(
        label='Coordinate List Column', 
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, columns=None, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [(col, col) for col in columns] if columns else []
        empty_choice = [('', '--- Select ---')]

        self.fields['name_column'].choices = empty_choice + choices
        self.fields['wkt_column'].choices = empty_choice + choices
        self.fields['x_column'].choices = empty_choice + choices
        self.fields['y_column'].choices = empty_choice + choices
        self.fields['coords_column'].choices = empty_choice + choices