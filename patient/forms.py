from django import forms
from .models import (
    Patient, NurseReport, DoctorReport, 
    ComboBoxReport, MentalHealthReport, NutritionReport
)

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = '__all__'
        widgets = {
            'birth_date': forms.TextInput(attrs={'class': 'form-control', 'data-jdp': '', 'autocomplete': 'off'}),
        }

class NurseReportForm(forms.ModelForm):
    class Meta:
        model = NurseReport
        exclude = ['patient', 'BMI', 'WHR']
        widgets = {
            'other_diseases': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'other_tests': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

class DoctorReportForm(forms.ModelForm):
    class Meta:
        model = DoctorReport
        exclude = ['patient']
        widgets = {
            'examination_date': forms.TextInput(attrs={'class': 'form-control', 'data-jdp': '', 'autocomplete': 'off'}),
            'heart': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'lung': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'belly': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'thyroid': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'ECG': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'others': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

class ComboBoxReportForm(forms.ModelForm):
    class Meta:
        model = ComboBoxReport
        exclude = ['patient', 'point']
        widgets = {
            'high_blood_pressure': forms.Select(attrs={'class': 'form-control'}),
            'diabetes': forms.Select(attrs={'class': 'form-control'}),
            'hyperlipidemia': forms.Select(attrs={'class': 'form-control'}),
            'smoking': forms.Select(attrs={'class': 'form-control'}),
            'family_history': forms.Select(attrs={'class': 'form-control'}),
            'daily_activity': forms.Select(attrs={'class': 'form-control'}),
        }

class MentalHealthReportForm(forms.ModelForm):
    class Meta:
        model = MentalHealthReport
        exclude = [
            'patient', 'depression_point', 'depression_analysis', 
            'anxiety_point', 'anxiety_analysis', 'stress_point', 'stress_analysis'
        ]
        widgets = {
            f'field_{i}': forms.Select(attrs={'class': 'form-control'}) for i in range(1, 22)
        }

class NutritionReportForm(forms.ModelForm):
    class Meta:
        model = NutritionReport
        exclude = ['patient', 'point', 'analysis']
        widgets = {
            f'field_{i}': forms.Select(attrs={'class': 'form-control'}) for i in range(1, 15)
        }

class AnalyzePatientForm(forms.Form):
    TOTAL_STATUS_CHOICES = [
        ("", "---------"),
        ("سبز (ریسک پائین)", "سبز (ریسک پائین)"),
        ("زرد (ریسک متوسط)", "زرد (ریسک متوسط)"),
        ("نارنجی (ریسک متوسط تا زیاد)", "نارنجی (ریسک متوسط تا زیاد)"),
        ("قرمز (ریسک زیاد)", "قرمز (ریسک زیاد)"),
        ("قرمز تیره (بسیار زیاد)", "قرمز تیره (بسیار زیاد)"),
        ("بنفش (خطرناک)", "بنفش (خطرناک)"),
    ]

    start = forms.CharField(label="تاریخ شروع", required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'data-jdp': '', 'autocomplete': 'off'}))
    end = forms.CharField(label="تاریخ پایان", required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'data-jdp': '', 'autocomplete': 'off'}))
    total_status = forms.ChoiceField(label="وضعیت نهایی", choices=TOTAL_STATUS_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-control'}))
