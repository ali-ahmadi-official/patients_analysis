from collections import defaultdict
from django.db.models import Q, Avg
from .jalali import Persian

def convert_defaultdict_to_dict(data):
    if isinstance(data, dict):
        return {k: convert_defaultdict_to_dict(v) for k, v in data.items()}
    return data

def to_gregorian(date_str):
    try:
        return Persian(date_str).gregorian_datetime() if isinstance(date_str, str) else None
    except Exception:
        return None

def filter_by_date_range(queryset, start=None, end=None):
    start_dt = to_gregorian(start)
    end_dt = to_gregorian(end)

    filtered = []

    for obj in queryset:
        try:
            date_str = obj.patient_doctor_report.examination_date
            date = Persian(date_str).gregorian_datetime()

            if start_dt and end_dt:
                if start_dt <= date <= end_dt:
                    filtered.append(obj)
            else:
                filtered.append(obj)

        except:
            continue

    return filtered

def main_page_cards(patients):
    complete_patients = patients.filter(
        Q(patient_nurse_report__isnull=False) &
        Q(patient_doctor_report__isnull=False) &
        Q(patient_doctor_report__isnull=False) &
        Q(patient_mental_health_report__isnull=False) &
        Q(patient_nutrition_report__isnull=False)
    )

    men_count = complete_patients.filter(gender="مرد").count()
    women_count = complete_patients.filter(gender="زن").count()

    height_average = round(complete_patients.aggregate(avg_height=Avg('patient_nurse_report__height'))['avg_height'] or 0, 2)
    weight_average = round(complete_patients.aggregate(avg_weight=Avg('patient_nurse_report__weight'))['avg_weight'] or 0, 2)
    BMI_average = round(complete_patients.aggregate(avg_bmi=Avg('patient_nurse_report__BMI'))['avg_bmi'] or 0, 2)

    diabetes_count = complete_patients.filter(patient_nurse_report__diabetes=True).count()
    high_blood_pressure_count = complete_patients.filter(patient_nurse_report__high_blood_pressure=True).count()
    heart_disease_count = complete_patients.filter(patient_nurse_report__ischemic_heart_disease=True).count()
    smoking_count = complete_patients.filter(patient_nurse_report__smoking=True).count()
    asthma_count = complete_patients.filter(patient_nurse_report__asthma=True).count()
    allergy_count = complete_patients.filter(patient_nurse_report__allergy=True).count()
    menopause_count = complete_patients.filter(patient_nurse_report__menopause_in_women=True).count()
    disability_count = complete_patients.filter(patient_nurse_report__physical_disability=True).count()

    data = [
        {
            "name": "شمار بیماران",
            "result": patients.count(),
        },
        {
            "name": "شمار بیماران تکمیل فرم",
            "result": complete_patients.count(),
        },
        {
            "name": "شمار مردان",
            "result": men_count,
        },
        {
            "name": "شمار زنان",
            "result": women_count,
        },
        {
            "name": "میانگین قد",
            "result": height_average,
        },
        {
            "name": "میانگین وزن",
            "result": weight_average,
        },
        {
            "name": "میانگین توده بدنی",
            "result": BMI_average,
        },
        {
            "name": "شمار ابتلا به دیابت",
            "result": diabetes_count,
        },
        {
            "name": "شمار ابتلا به فشار خون بالا",
            "result": high_blood_pressure_count,
        },
        {
            "name": "شمار ابتلا به ایسکمیک قلبی",
            "result": heart_disease_count,
        },
        {
            "name": "شمار ابتلا به دخانیات",
            "result": smoking_count,
        },
        {
            "name": "شمار ابتلا به آسم",
            "result": asthma_count,
        },
        {
            "name": "شمار ابتلا به آلرژی",
            "result": allergy_count,
        },
        {
            "name": "شمار ابتلا به منوپوز",
            "result": menopause_count,
        },
        {
            "name": "شمار معلولیت جسمانی",
            "result": disability_count,
        }
    ]
    
    return data

def analyze_patient_data(patient_list):

    def init_stats():
        return {
            "total_count": 0,
            "diseases": {
                "diabetes": 0,
                "high_blood_pressure": 0,
                "ischemic_heart_disease": 0,
                "smoking": 0,
                "asthma": 0,
                "allergy": 0,
                "physical_disability": 0,
            },
            "mental_health": {
                "depression": defaultdict(int),
                "anxiety": defaultdict(int),
                "stress": defaultdict(int),
            },
            "nutrition": defaultdict(int),
        }

    men_stats = init_stats()
    women_stats = init_stats()

    for patient in patient_list:

        if patient.gender == "مرد":
            stats = men_stats
        else:
            stats = women_stats

        stats["total_count"] += 1

        try:
            nurse = patient.patient_nurse_report

            if nurse.diabetes:
                stats["diseases"]["diabetes"] += 1
            if nurse.high_blood_pressure:
                stats["diseases"]["high_blood_pressure"] += 1
            if nurse.ischemic_heart_disease:
                stats["diseases"]["ischemic_heart_disease"] += 1
            if nurse.smoking:
                stats["diseases"]["smoking"] += 1
            if nurse.asthma:
                stats["diseases"]["asthma"] += 1
            if nurse.allergy:
                stats["diseases"]["allergy"] += 1
            if nurse.physical_disability:
                stats["diseases"]["physical_disability"] += 1

        except:
            pass

        try:
            mental = patient.patient_mental_health_report

            stats["mental_health"]["depression"][mental.depression_analysis] += 1
            stats["mental_health"]["anxiety"][mental.anxiety_analysis] += 1
            stats["mental_health"]["stress"][mental.stress_analysis] += 1

        except:
            pass

        try:
            nutrition = patient.patient_nutrition_report
            stats["nutrition"][nutrition.analysis] += 1
        except:
            pass

    result = {
        "men": men_stats,
        "women": women_stats
    }

    return convert_defaultdict_to_dict(result)
