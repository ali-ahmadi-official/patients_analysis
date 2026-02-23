from django.urls import path
from .views import (
    PatientListView, PatientCreateView, patient_detail, PatientUpdateView, PatientDeleteView,
    NurseReportCreateView, NurseReportUpdateView,
    DoctorReportCreateView, DoctorReportUpdateView,
    ComboBoxReportCreateView, ComboBoxReportUpdateView,
    MentalHealthReportCreateView, MentalHealthReportUpdateView,
    NutritionReportCreateView, NutritionReportUpdateView,
    analyze_patient_view
)

urlpatterns = [
    path('', PatientListView.as_view(), name='patient_list'),
    path('create/', PatientCreateView.as_view(), name='patient_create'),
    path('<int:pk>/', patient_detail, name='patient_detail'),
    path('<int:pk>/update/', PatientUpdateView.as_view(), name='patient_update'),
    path('<int:pk>/delete/', PatientDeleteView.as_view(), name='patient_delete'),

    path('<int:pk>/nurse_report/create/', NurseReportCreateView.as_view(), name='nurse_report_create'),
    path('<int:pk>/nurse_report/update/', NurseReportUpdateView.as_view(), name='nurse_report_update'),

    path('<int:pk>/doctor_report/create/', DoctorReportCreateView.as_view(), name='doctor_report_create'),
    path('<int:pk>/doctor_report/update/', DoctorReportUpdateView.as_view(), name='doctor_report_update'),

    path('<int:pk>/combobox_report/create/', ComboBoxReportCreateView.as_view(), name='combobox_report_create'),
    path('<int:pk>/combobox_report/update/', ComboBoxReportUpdateView.as_view(), name='combobox_report_update'),

    path('<int:pk>/mental_health_report/create/', MentalHealthReportCreateView.as_view(), name='mental_health_report_create'),
    path('<int:pk>/mental_health_report/update/', MentalHealthReportUpdateView.as_view(), name='mental_health_report_update'),

    path('<int:pk>/nutrition_report/create/', NutritionReportCreateView.as_view(), name='nutrition_report_create'),
    path('<int:pk>/nutrition_report/update/', NutritionReportUpdateView.as_view(), name='nutrition_report_update'),

    path('analysis/', analyze_patient_view, name='analyze_patient_view'),
]