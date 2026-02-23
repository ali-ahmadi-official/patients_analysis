from django.shortcuts import render, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q, Sum, Value, CharField
from django.db.models.functions import Concat
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from page.dictionaries import filter_by_date_range, analyze_patient_data
from page.mixins import (
    AdminRequiredMixin, NurseRequiredMixin, NutritionistRequiredMixin, PsychologistRequiredMixin, DoctorRequiredMixin,
    admin_required
)
from .models import Patient, NurseReport, DoctorReport, ComboBoxReport, MentalHealthReport, NutritionReport
from .forms import (
    PatientForm, NurseReportForm, DoctorReportForm, ComboBoxReportForm, MentalHealthReportForm, NutritionReportForm,
    AnalyzePatientForm
)

class PatientListView(LoginRequiredMixin, ListView):
    model = Patient
    template_name = 'patients/patient_list.html'
    context_object_name = 'patients'
    ordering = ['-id']
    paginate_by = 100

    def get_queryset(self):
        queryset = super().get_queryset()

        queryset = queryset.annotate(
            total_score=Sum(
                F('patient_combo_box_report__point') +
                F('patient_mental_health_report__depression_point') +
                F('patient_mental_health_report__anxiety_point') +
                F('patient_mental_health_report__stress_point') +
                F('patient_nutrition_report__point')
            ),
            full_name=Concat(
                F('first_name'),
                Value(' '),
                F('last_name'),
                output_field=CharField()
            )
        )

        search_query = self.request.GET.get('q')
        national_code = self.request.GET.get('national_code')
        has_nurse = self.request.GET.get('has_nurse')
        has_doctor = self.request.GET.get('has_doctor')
        has_combo = self.request.GET.get('has_combo')
        has_mental = self.request.GET.get('has_mental')
        has_nutrition = self.request.GET.get('has_nutrition')
        total_status = self.request.GET.get('total_status')

        if search_query:
            queryset = queryset.filter(
                Q(full_name__icontains=search_query)
            )

        if national_code:
            queryset = queryset.filter(national_code=national_code)

        if has_nurse == 'ثبت شده':
            queryset = queryset.filter(patient_nurse_report__isnull=False)
        elif has_nurse == 'ثبت نشده':
            queryset = queryset.filter(patient_nurse_report__isnull=True)

        if has_doctor == 'ثبت شده':
            queryset = queryset.filter(patient_doctor_report__isnull=False)
        elif has_doctor == 'ثبت نشده':
            queryset = queryset.filter(patient_doctor_report__isnull=True)

        if has_combo == 'ثبت شده':
            queryset = queryset.filter(patient_doctor_report__isnull=False)
        elif has_combo == 'ثبت نشده':
            queryset = queryset.filter(patient_doctor_report__isnull=True)

        if has_mental == 'ثبت شده':
            queryset = queryset.filter(patient_mental_health_report__isnull=False)
        elif has_mental == 'ثبت نشده':
            queryset = queryset.filter(patient_mental_health_report__isnull=True)
            
        if has_nutrition == 'ثبت شده':
            queryset = queryset.filter(patient_nutrition_report__isnull=False)
        elif has_nutrition == 'ثبت نشده':
            queryset = queryset.filter(patient_nutrition_report__isnull=True)

        if total_status == 'نامشخص':
            queryset = queryset.filter(total_score__isnull=True)
        elif total_status == 'سبز (ریسک پائین)':
            queryset = queryset.filter(total_score__lte=0)
        elif total_status == 'زرد (ریسک متوسط)':
            queryset = queryset.filter(total_score__gt=0, total_score__lte=250)
        elif total_status == 'نارنجی (ریسک متوسط تا زیاد)':
            queryset = queryset.filter(total_score__gte=251, total_score__lte=500)
        elif total_status == 'قرمز (ریسک زیاد)':
            queryset = queryset.filter(total_score__gte=501, total_score__lte=750)
        elif total_status == 'قرمز تیره (بسیار زیاد)':
            queryset = queryset.filter(total_score__gte=751, total_score__lte=980)
        elif total_status == 'بنفش (خطرناک)':
            queryset = queryset.filter(total_score__gte=981)

        return queryset.distinct()

    def get_analysis(self, score):
        if score is None:
            return {"color": "#6c757d", "level": "نامشخص", "percent": "-", "advice": "فرم‌ها ناقص است"}

        if score <= 0:
            return {"color": "#28a745", "level": "سبز (ریسک پائین)", "percent": "کمتر از 1%", "advice": "آشنائی با علائم هشدار"}
        elif 0 < score <= 250:
            return {"color": "#ffc107", "level": "زرد (ریسک متوسط)", "percent": "1% تا 7%", "advice": "آشنائی با علائم هشدار و توصیه به اصلاح سبک زندگی"}
        elif 251 <= score <= 500:
            return {"color": "#fd7e14", "level": "نارنجی (ریسک متوسط تا زیاد)", "percent": "8% تا 14%", "advice": "آشنائی با علائم هشدار، توصیه به سبک زندگی و ویزیت متخصص قلب"}
        elif 501 <= score <= 750:
            return {"color": "#dc3545", "level": "قرمز (ریسک زیاد)", "percent": "15% تا 33%", "advice": "آشنائی با علائم هشدار، اصلاح سبک زندگی و ارجاع به متخصص قلب (تست ورزش و اکو)"}
        elif 751 <= score <= 980:
            return {"color": "#8b0000", "level": "قرمز تیره (بسیار زیاد)", "percent": "34% تا 56%", "advice": "آشنائی با علائم هشدار، اصلاح سبک زندگی و ارجاع فوری به متخصص قلب"}
        elif score >= 981:
            return {"color": "#6f42c1", "level": "بنفش (خطرناک)", "percent": "بالاتر از 56%", "advice": "وضعیت بحرانی، مراجعه فوری به اورژانس قلب"}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        patients = context['patients']

        for patient in patients:
            patient.analysis_data = self.get_analysis(patient.total_score)

        return context

class PatientCreateView(LoginRequiredMixin, NurseRequiredMixin, CreateView):
    model = Patient
    form_class = PatientForm
    template_name = 'patients/patient_form.html'

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.id})

class PatientUpdateView(LoginRequiredMixin, NurseRequiredMixin, UpdateView):
    model = Patient
    form_class = PatientForm
    template_name = 'patients/patient_form.html'

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.id})

class PatientDeleteView(LoginRequiredMixin, AdminRequiredMixin, DeleteView):
    model = Patient
    template_name = 'patients/patient_confirm_delete.html'
    success_url = reverse_lazy('patient_list')

class NurseReportCreateView(LoginRequiredMixin, NurseRequiredMixin, CreateView):
    model = NurseReport
    form_class = NurseReportForm
    template_name = 'nurse_reports/nurse_report_form.html'

    def form_valid(self, form):
        patient_id = self.kwargs.get('pk')
        patient_obj = get_object_or_404(Patient, pk=patient_id)
        
        form.instance.patient = patient_obj
        
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class NurseReportUpdateView(LoginRequiredMixin, NurseRequiredMixin, UpdateView):
    model = NurseReport
    form_class = NurseReportForm
    template_name = 'nurse_reports/nurse_report_form.html'

    def get_object(self, queryset=None):
        patient_id = self.kwargs.get('pk')
        return get_object_or_404(NurseReport, patient__id=patient_id)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class DoctorReportCreateView(LoginRequiredMixin, DoctorRequiredMixin, CreateView):
    model = DoctorReport
    form_class = DoctorReportForm
    template_name = 'doctor_reports/doctor_report_form.html'

    def form_valid(self, form):
        patient_id = self.kwargs.get('pk')
        patient_obj = get_object_or_404(Patient, pk=patient_id)
        
        form.instance.patient = patient_obj
        
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class DoctorReportUpdateView(LoginRequiredMixin, DoctorRequiredMixin, UpdateView):
    model = DoctorReport
    form_class = DoctorReportForm
    template_name = 'doctor_reports/doctor_report_form.html'

    def get_object(self, queryset=None):
        patient_id = self.kwargs.get('pk')
        return get_object_or_404(DoctorReport, patient__id=patient_id)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class ComboBoxReportCreateView(LoginRequiredMixin, NurseRequiredMixin, CreateView):
    model = ComboBoxReport
    form_class = ComboBoxReportForm
    template_name = 'combobox_reports/combobox_report_form.html'

    def form_valid(self, form):
        patient_id = self.kwargs.get('pk')
        patient_obj = get_object_or_404(Patient, pk=patient_id)
        
        form.instance.patient = patient_obj
        
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class ComboBoxReportUpdateView(LoginRequiredMixin, NurseRequiredMixin, UpdateView):
    model = ComboBoxReport
    form_class = ComboBoxReportForm
    template_name = 'combobox_reports/combobox_report_form.html'

    def get_object(self, queryset=None):
        patient_id = self.kwargs.get('pk')
        return get_object_or_404(ComboBoxReport, patient__id=patient_id)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class MentalHealthReportCreateView(LoginRequiredMixin, PsychologistRequiredMixin, CreateView):
    model = MentalHealthReport
    form_class = MentalHealthReportForm
    template_name = 'mental_health_reports/mental_health_report_form.html'

    def form_valid(self, form):
        patient_id = self.kwargs.get('pk')
        patient_obj = get_object_or_404(Patient, pk=patient_id)
        
        form.instance.patient = patient_obj
        
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class MentalHealthReportUpdateView(LoginRequiredMixin, PsychologistRequiredMixin, UpdateView):
    model = MentalHealthReport
    form_class = MentalHealthReportForm
    template_name = 'mental_health_reports/mental_health_report_form.html'

    def get_object(self, queryset=None):
        patient_id = self.kwargs.get('pk')
        return get_object_or_404(MentalHealthReport, patient__id=patient_id)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class NutritionReportCreateView(LoginRequiredMixin, NutritionistRequiredMixin, CreateView):
    model = NutritionReport
    form_class = NutritionReportForm
    template_name = 'nutrition_reports/nutrition_report_form.html'

    def form_valid(self, form):
        patient_id = self.kwargs.get('pk')
        patient_obj = get_object_or_404(Patient, pk=patient_id)
        
        form.instance.patient = patient_obj
        
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

class NutritionReportUpdateView(LoginRequiredMixin, NutritionistRequiredMixin, UpdateView):
    model = NutritionReport
    form_class = NutritionReportForm
    template_name = 'nutrition_reports/nutrition_report_form.html'

    def get_object(self, queryset=None):
        patient_id = self.kwargs.get('pk')
        return get_object_or_404(NutritionReport, patient__id=patient_id)

    def get_success_url(self):
        return reverse('patient_detail', kwargs={'pk': self.object.patient.id})

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(
        Patient.objects.annotate(
            total_score=Sum(
                F('patient_combo_box_report__point') +
                F('patient_mental_health_report__depression_point') +
                F('patient_mental_health_report__anxiety_point') +
                F('patient_mental_health_report__stress_point') +
                F('patient_nutrition_report__point')
            )
        ),
        id=pk
    )

    def get_analysis(score):
        if score is None:
            return {"color": "#6c757d", "level": "نامشخص", "percent": "-", "advice": "فرم‌ها ناقص است"}

        if score <= 0:
            return {"color": "#28a745", "level": "سبز (ریسک پائین)", "percent": "کمتر از 1%", "advice": "آشنائی با علائم هشدار"}
        elif 0 < score <= 250:
            return {"color": "#ffc107", "level": "زرد (ریسک متوسط)", "percent": "1% تا 7%", "advice": "آشنائی با علائم هشدار و توصیه به اصلاح سبک زندگی"}
        elif 251 <= score <= 500:
            return {"color": "#fd7e14", "level": "نارنجی (ریسک متوسط تا زیاد)", "percent": "8% تا 14%", "advice": "آشنائی با علائم هشدار، توصیه به سبک زندگی و ویزیت متخصص قلب"}
        elif 501 <= score <= 750:
            return {"color": "#dc3545", "level": "قرمز (ریسک زیاد)", "percent": "15% تا 33%", "advice": "آشنائی با علائم هشدار، اصلاح سبک زندگی و ارجاع به متخصص قلب (تست ورزش و اکو)"}
        elif 751 <= score <= 980:
            return {"color": "#8b0000", "level": "قرمز تیره (بسیار زیاد)", "percent": "34% تا 56%", "advice": "آشنائی با علائم هشدار، اصلاح سبک زندگی و ارجاع فوری به متخصص قلب"}
        elif score >= 981:
            return {"color": "#6f42c1", "level": "بنفش (خطرناک)", "percent": "بالاتر از 56%", "advice": "وضعیت بحرانی، مراجعه فوری به اورژانس قلب"}

    patient.analysis_data = get_analysis(patient.total_score)

    context = {
        'patient': patient,
    }

    return render(request, 'patients/patient_detail.html', context)

def analyze_patient(start, end, total_status):
    def get_analysis(score):
        if score is None:
            return {"color": "#6c757d", "level": "نامشخص", "percent": "-", "advice": "فرم‌ها ناقص است"}

        if score <= 0:
            return {"color": "#28a745", "level": "سبز (ریسک پائین)", "percent": "کمتر از 1%", "advice": "آشنائی با علائم هشدار"}
        elif 0 < score <= 250:
            return {"color": "#ffc107", "level": "زرد (ریسک متوسط)", "percent": "1% تا 7%", "advice": "آشنائی با علائم هشدار و توصیه به اصلاح سبک زندگی"}
        elif 251 <= score <= 500:
            return {"color": "#fd7e14", "level": "نارنجی (ریسک متوسط تا زیاد)", "percent": "8% تا 14%", "advice": "آشنائی با علائم هشدار، توصیه به سبک زندگی و ویزیت متخصص قلب"}
        elif 501 <= score <= 750:
            return {"color": "#dc3545", "level": "قرمز (ریسک زیاد)", "percent": "15% تا 33%", "advice": "آشنائی با علائم هشدار، اصلاح سبک زندگی و ارجاع به متخصص قلب (تست ورزش و اکو)"}
        elif 751 <= score <= 980:
            return {"color": "#8b0000", "level": "قرمز تیره (بسیار زیاد)", "percent": "34% تا 56%", "advice": "آشنائی با علائم هشدار، اصلاح سبک زندگی و ارجاع فوری به متخصص قلب"}
        elif score >= 981:
            return {"color": "#6f42c1", "level": "بنفش (خطرناک)", "percent": "بالاتر از 56%", "advice": "وضعیت بحرانی، مراجعه فوری به اورژانس قلب"}

    complete_patients = Patient.objects.filter(
        patient_nurse_report__isnull=False,
        patient_doctor_report__isnull=False,
        patient_combo_box_report__isnull=False,
        patient_mental_health_report__isnull=False,
        patient_nutrition_report__isnull=False,
    )

    finally_patients = complete_patients.annotate(
        total_score=Sum(
            F('patient_combo_box_report__point') +
            F('patient_mental_health_report__depression_point') +
            F('patient_mental_health_report__anxiety_point') +
            F('patient_mental_health_report__stress_point') +
            F('patient_nutrition_report__point')
        )
    )
    
    for patient in finally_patients:
        patient.analysis_data = get_analysis(patient.total_score)

    if total_status == 'سبز (ریسک پائین)':
        finally_patients = finally_patients.filter(total_score__lte=0)
    elif total_status == 'زرد (ریسک متوسط)':
        finally_patients = finally_patients.filter(total_score__gt=0, total_score__lte=250)
    elif total_status == 'نارنجی (ریسک متوسط تا زیاد)':
        finally_patients = finally_patients.filter(total_score__gte=251, total_score__lte=500)
    elif total_status == 'قرمز (ریسک زیاد)':
        finally_patients = finally_patients.filter(total_score__gte=501, total_score__lte=750)
    elif total_status == 'قرمز تیره (بسیار زیاد)':
        finally_patients = finally_patients.filter(total_score__gte=751, total_score__lte=980)
    elif total_status == 'بنفش (خطرناک)':
        finally_patients = finally_patients.filter(total_score__gte=981)

    finally_patients = filter_by_date_range(finally_patients, start, end)

    return analyze_patient_data(finally_patients)

@login_required
@admin_required
def analyze_patient_view(request):
    if request.method == 'POST':
        form = AnalyzePatientForm(request.POST)
        if form.is_valid():
            start = form.cleaned_data['start']
            end = form.cleaned_data['end']
            total_status = form.cleaned_data['total_status']

            name = ["آنالیز بیماران"]

            def name_creator(start, end, total_status):
                if start and end:
                    name.append(f"از تاریخ {start} تا {end}")
                else:
                    name.append("بدون محدودیت زمانی")

                if total_status:
                    name.append(f"در وضعیت امتیازی {total_status}")
                else:
                    name.append("در همه وضعیت های امتیازی")

            name_creator(start, end, total_status)
            
            result = {
                "analysis": analyze_patient(start, end, total_status),
                "name": " ".join(name),
            }

            context = {
                'form': form,
                'result': result,
            }
            return render(request, 'patients/analyze_result.html', context)
    else:
        form = AnalyzePatientForm()

    return render(request, 'patients/analyze_form.html', {'form': form})
