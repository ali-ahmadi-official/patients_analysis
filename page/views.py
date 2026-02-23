from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from patient.models import Patient
from .models import CustomUser
from .forms import CustomUserCreationForm, CustomUserChangeForm, LoginForm
from .mixins import AdminRequiredMixin
from .dictionaries import main_page_cards

def custom_login_view(request):
    form = LoginForm()

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect('main')
            else:
                form.add_error(None, 'نام کاربری یا رمز عبور اشتباه است.')

    return render(request, 'registration/login.html', {'form': form})

@login_required
def main(request):
    patients = Patient.objects.all()
    cards = main_page_cards(patients)

    latest_patients = patients.order_by('-id')[:5].annotate(
        total_score=Sum(
            F('patient_combo_box_report__point') +
            F('patient_mental_health_report__depression_point') +
            F('patient_mental_health_report__anxiety_point') +
            F('patient_mental_health_report__stress_point') +
            F('patient_nutrition_report__point')
        )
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

    for patient in latest_patients:
        patient.analysis_data = get_analysis(patient.total_score)

    return render(request, 'pages/main.html', {'patients': latest_patients, "cards": cards})

class CustomUserListView(AdminRequiredMixin, ListView):
    model = CustomUser
    context_object_name = 'users'
    template_name = 'users/user_list.html'
    ordering = ['-id']
    paginate_by = 100

class CustomUserCreateView(AdminRequiredMixin, CreateView):
    model = CustomUser
    form_class = CustomUserCreationForm
    template_name = 'users/user_create.html'
    success_url = reverse_lazy('user_list')

class CustomUserUpdateView(AdminRequiredMixin, UpdateView):
    model = CustomUser
    form_class = CustomUserChangeForm
    template_name = 'users/user_update.html'
    success_url = reverse_lazy('user_list')

class CustomUserDeleteView(AdminRequiredMixin, DeleteView):
    model = CustomUser
    context_object_name = 'user'
    template_name = 'users/user_confirm_delete.html'
    success_url = reverse_lazy('user_list')
