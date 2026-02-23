from django.db import models

class Patient(models.Model):
    GENDER_CHOICES = [
        ("مرد", "مرد"),
        ("زن", "زن")
    ]

    MARITAL_STATUS_CHOICES = [
        ("مجرد", "مجرد"),
        ("متاهل", "متاهل")
    ]

    EDUCATION_CHOICES = [
        ('بی‌سواد', 'بی‌سواد'),
        ('ابتدایی', 'ابتدایی'),
        ('راهنمایی', 'راهنمایی'),
        ('دبیرستان', 'دبیرستان'),
        ('دیپلم', 'دیپلم'),
        ('کاردانی', 'کاردانی'),
        ('کارشناسی', 'کارشناسی'),
        ('کارشناسی ارشد', 'کارشناسی ارشد'),
        ('دکترا', 'دکترا'),
        ('پست‌دکترا', 'پست‌دکترا'),
    ]

    first_name = models.CharField(verbose_name='نام', max_length=100)
    last_name = models.CharField(verbose_name='نام خانوادگی', max_length=100)
    father_name = models.CharField(verbose_name='نام پدر', max_length=100)
    national_code = models.CharField(verbose_name='کد ملی', max_length=10, unique=True)
    birth_date = models.CharField(verbose_name='تاریخ تولد', max_length=10)
    gender = models.CharField(verbose_name='جنسیت', max_length=3, choices=GENDER_CHOICES)
    marital_status = models.CharField(verbose_name='وضعیت تاهل', max_length=10, choices=MARITAL_STATUS_CHOICES)
    number_of_children = models.IntegerField(verbose_name='تعداد فرزند')
    education = models.CharField(verbose_name='تحصیلات', max_length=100, choices=EDUCATION_CHOICES)
    job = models.CharField(verbose_name='شغل', max_length=100)

    class Meta:
        verbose_name = 'بیمار'
        verbose_name_plural = 'بیماران'

    def __str__(self):
        return f'بیمار {self.first_name} {self.last_name} با کد ملی {self.national_code}'

class NurseReport(models.Model):
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='patient_nurse_report', verbose_name='بیمار')

    height = models.IntegerField(verbose_name='قد (سانتی متر)')
    weight = models.FloatField(verbose_name='وزن (کیلوگرم)')
    BMI = models.FloatField(verbose_name='شاخص توده بدنی', null=True, blank=True)
    abdominal_circumference = models.IntegerField(verbose_name='دور شکم (سانتی متر)')
    hips_circumference = models.IntegerField(verbose_name='دور باسن (سانتی متر)')
    WHR = models.FloatField(verbose_name='نسبت دور شکم به دور باسن', null=True, blank=True)

    # Disease records
    diabetes = models.BooleanField(verbose_name='دیابت', default=False)
    high_blood_pressure = models.BooleanField(verbose_name='فشار خون بالا', default=False)
    ischemic_heart_disease = models.BooleanField(verbose_name='بیماری ایسکمیک قلبی', default=False)
    smoking = models.BooleanField(verbose_name='مصرف دخانیات', default=False)
    asthma = models.BooleanField(verbose_name='آسم', default=False)
    allergy = models.BooleanField(verbose_name='آلرژی', default=False)
    menopause_in_women = models.BooleanField(verbose_name='منوپوز در بانوان', default=False)
    other_diseases = models.TextField(verbose_name='سایر بیماری ها', null=True, blank=True)
    physical_disability = models.BooleanField(verbose_name='معلولیت جسمانی', default=False)

    # Record blood pressure
    systolic_1 = models.IntegerField(verbose_name='سیستولیک نوبت اول')
    diastolic_1 = models.IntegerField(verbose_name='دیاستولیک نوبت اول')
    systolic_2 = models.IntegerField(verbose_name='سیستولیک نوبت دوم')
    diastolic_2 = models.IntegerField(verbose_name='دیاستولیک نوبت دوم')

    # Test results
    FBS = models.IntegerField(verbose_name='FBS')
    HbA1c = models.FloatField(verbose_name='HbA1c')
    LDL = models.IntegerField(verbose_name='LDL')
    HDL = models.IntegerField(verbose_name='HDL')
    other_tests = models.TextField(verbose_name='سایر آزمایشات', null=True, blank=True)

    class Meta:
        verbose_name = 'فرم پرستاری'
        verbose_name_plural = 'فرم های پرستاری'

    def __str__(self):
        return f'فرم پرستاری {self.patient}'

    def save(self, *args, **kwargs):
        if self.height and self.weight:
            try:
                height_in_meter = self.height / 100
                self.BMI = round(self.weight / (height_in_meter ** 2), 2)
            except ZeroDivisionError:
                self.BMI = None
        else:
            self.BMI = None

        if self.abdominal_circumference and self.hips_circumference:
            try:
                self.WHR = round(
                    self.abdominal_circumference / self.hips_circumference, 2
                )
            except ZeroDivisionError:
                self.WHR = None
        else:
            self.WHR = None

        super().save(*args, **kwargs)

class DoctorReport(models.Model):
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='patient_doctor_report', verbose_name='بیمار')

    examination_date = models.CharField(verbose_name='تاریخ معاینه', max_length=10)
    heart = models.TextField(verbose_name='نکات مثبت در معاینه قلب', null=True, blank=True)
    lung = models.TextField(verbose_name='نکات مثبت در معاینه ریه', null=True, blank=True)
    belly = models.TextField(verbose_name='نکات مثبت در معاینه شکم', null=True, blank=True)
    thyroid = models.TextField(verbose_name='نکات مثبت در معاینه تیروئید', null=True, blank=True)
    ECG = models.TextField(verbose_name='نکات مثبت در ECG', null=True, blank=True)
    others = models.TextField(verbose_name='نکات مثبت در سایر معاینات و آزمایشات', null=True, blank=True)

    class Meta:
        verbose_name = 'فرم پزشکی'
        verbose_name_plural = 'فرم های پزشکی'

    def __str__(self):
        return f'فرم پزشکی {self.patient}'
    
class ComboBoxReport(models.Model):
    HIGH_BLOOD_PRESSURE_CHOICES = [
        ('100', 'غیر کمپلیکه – تحت درمان – کمتر از ۵ سال از زمان تشخیص'),
        ('130', 'غیر کمپلیکه – تحت درمان – بیش از ۵ سال از زمان تشخیص'),
        ('130.0', 'غیر کمپلیکه – درمان نشده و یا درمان نامنظم – کمتر از ۵ سال از زمان تشخیص'),
        ('150', 'غیر کمپلیکه – درمان نشده و یا درمان نامنظم – بیش از ۵ سال از زمان تشخیص'),
        ('200', 'کمپلیکه – تحت درمان – کمتر از ۵ سال از زمان تشخیص'),
        ('220', 'کمپلیکه – تحت درمان – بیش از ۵ سال از زمان تشخیص'),
        ('250', 'کمپلیکه – درمان نشده و یا درمان نامنظم – کمتر از ۵ سال از زمان تشخیص'),
        ('270', 'کمپلیکه – درمان نشده و یا درمان نامنظم – بیش از ۵ سال از زمان تشخیص'),
    ]

    DIABETES_CHOICES = [
        ('160', 'غیر کمپلیکه – تحت درمان – کمتر از ۵ سال از زمان تشخیص'),
        ('180', 'غیر کمپلیکه – تحت درمان – بیش از ۵ سال از زمان تشخیص'),
        ('200', 'غیر کمپلیکه – درمان نشده و یا درمان نامنظم – کمتر از ۵ سال از زمان تشخیص'),
        ('220', 'غیر کمپلیکه – درمان نشده و یا درمان نامنظم – بیش از ۵ سال از زمان تشخیص'),
        ('220.0', 'کمپلیکه – تحت درمان – کمتر از ۵ سال از زمان تشخیص'),
        ('240', 'کمپلیکه – تحت درمان – بیش از ۵ سال از زمان تشخیص'),
        ('270', 'کمپلیکه – درمان نشده و یا درمان نامنظم – کمتر از ۵ سال از زمان تشخیص'),
        ('300', 'کمپلیکه – درمان نشده و یا درمان نامنظم – بیش از ۵ سال از زمان تشخیص'),
    ]

    HYPERLIPIDEMIA_CHOICES = [
        ('100', 'LDL بالا – تحت درمان و کنترل شده'),
        ('150', 'LDL بالا – درمان نشده و یا درمان نامنظم'),
        ('150.0', 'LDL بالا در افراد دیابتی و یا فشارخون بالا – تحت درمان و کنترل شده'),
        ('250', 'LDL بالا در افراد دیابتی و یا فشارخون بالا – درمان نشده و یا درمان نامنظم'),
    ]

    SMOKING_CHOICES = [
        ('30', 'Passive Smoker'),
        ('100', 'Active Smoker (کمتر از 20 P/Y) - بیش از ۳ سال از ترک گذشته'),
        ('120', 'Active Smoker (کمتر از 20 P/Y) - کمتر از ۳ سال از ترک گذشته'),
        ('250', 'Active Smoker (کمتر از 20 P/Y) - کماکان سیگاری است'),
        ('110', 'Active Smoker (بیشتر از 20 P/Y) - بیش از ۳ سال از ترک گذشته'),
        ('150', 'Active Smoker (بیشتر از 20 P/Y) - کمتر از ۳ سال از ترک گذشته'),
        ('300', 'Active Smoker (بیشتر از 20 P/Y) - کماکان سیگاری است'),
    ]

    FAMILY_HISTORY_CHOICES = [
        ('0', 'سابقه بیماری قبلی در خود فرد - سابقه بیماری مادرزادی قلبی، دریچه‌ای، اندوکاردیت و ...'),
        ('300', 'سابقه بیماری قبلی در خود فرد - سابقه قطعی بیماری عروق کرونر و/یا ترومبوز شریانی'),
        ('220', 'سابقه بیماری قبلی در خود فرد - سابقه عمل جراحی CABG و کمتر از ۵ سال از عمل گذشته'),
        ('250', 'سابقه بیماری قبلی در خود فرد - سابقه عمل جراحی CABG و بیش از ۵ سال از عمل گذشته'),
        ('210', 'سابقه بیماری قبلی در خود فرد - سابقه تعبیه استنت، بالون و ...'),
        ('70', 'سابقه بیماری قبلی در خود فرد - سابقه مشکوک درگیری عروق کرونر'),
        ('50', 'سابقه بیماری قبلی در خود فرد - سابقه بیماری ترومبوتیک عروق وریدی (VTE)'),
        ('150', 'سابقه در اقوام درجه اول - سابقه بیماری عروق کرونر در یکی از بستگان درجه اول'),
        ('250.0', 'سابقه در اقوام درجه اول - سابقه بیماری عروق کرونر در بیش از یکی از بستگان درجه اول'),
    ]

    DAILY_ACTIVITY_CHOICES = [
        ('150', 'معلولیت یا ناتوانی جسمانی منجر به محدودیت فعالیتهای بدنی'),
        ('70', 'فعالیت روزانه کم و بدون فعالیت ورزشی روزانه و منظم'),
        ('30', 'فعالیت روزانه کم و همراه با فعالیت ورزشی کم و یا نامنظم'),
        ('0', 'فعالیت روزانه کم و همراه با فعالیت ورزشی روزانه و منظم'),
        ('0.0', 'فعالیت روزانه معمول و بدون فعالیت ورزشی روزانه و منظم'),
        ('-30', 'فعالیت روزانه معمول و همراه با فعالیت ورزشی کم و یا نامنظم'),
        ('-50', 'فعالیت روزانه معمول و همراه با فعالیت ورزشی روزانه و منظم'),
        ('-30.0', 'فعالیت روزانه بالا و بدون فعالیت ورزشی روزانه و منظم'),
        ('-50.0', 'فعالیت روزانه بالا و همراه با فعالیت ورزشی کم و یا نامنظم'),
        ('-100', 'فعالیت روزانه بالا و همراه با فعالیت ورزشی روزانه و منظم'),
        ('0.1', 'ورزشکار حرفه‌ای'),
    ]

    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='patient_combo_box_report', verbose_name='بیمار')

    high_blood_pressure = models.CharField(verbose_name='فشار خون بالا', max_length=10, choices=HIGH_BLOOD_PRESSURE_CHOICES)
    diabetes = models.CharField(verbose_name='دیابت', max_length=10, choices=DIABETES_CHOICES)
    hyperlipidemia = models.CharField(verbose_name='هیپرلیپیدمی', max_length=10, choices=HYPERLIPIDEMIA_CHOICES)
    smoking = models.CharField(verbose_name='مصرف دخانیات', max_length=10, choices=SMOKING_CHOICES)
    family_history = models.CharField(verbose_name='سابقه خانوادگی', max_length=10, choices=FAMILY_HISTORY_CHOICES)
    daily_activity = models.CharField(verbose_name='فعالیت روزانه', max_length=10, choices=DAILY_ACTIVITY_CHOICES)

    point = models.IntegerField(verbose_name='امتیاز فرم های Combo Box', null=True, blank=True)

    class Meta:
        verbose_name = 'فرم Combo Box'
        verbose_name_plural = 'فرم های Combo Box'

    def __str__(self):
        return f'فرم Combo Box {self.patient}'
    
    def save(self, *args, **kwargs):
        high_blood_pressure_point = int(float(self.high_blood_pressure))
        diabetes_point = int(float(self.diabetes))
        hyperlipidemia_point = int(float(self.hyperlipidemia))
        smoking_point = int(float(self.smoking))
        family_history_point = int(float(self.family_history))
        daily_activity_point = int(float(self.daily_activity))

        self.point = high_blood_pressure_point + diabetes_point + hyperlipidemia_point + smoking_point + family_history_point + daily_activity_point

        super().save(*args, **kwargs)

class MentalHealthReport(models.Model):
    CHOICES = [
        ('0', 'اصلاً'),
        ('1', 'تاحدی'),
        ('2', 'زیاد'),
        ('3', 'کاملاً'),
    ]

    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='patient_mental_health_report', verbose_name='بیمار')

    field_1 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس کمبود انرژی")
    field_2 = models.CharField(max_length=1, choices=CHOICES, verbose_name="ناتوانی در لذت بردن")
    field_3 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس بی‌ارزشی")
    field_4 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس پوچی یا درماندگی")
    field_5 = models.CharField(max_length=1, choices=CHOICES, verbose_name="ناامیدی نسبت به آینده")
    field_6 = models.CharField(max_length=1, choices=CHOICES, verbose_name="بی‌انگیزگی")
    field_7 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس یأس")
    field_8 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس ترس یا وحشت")
    field_9 = models.CharField(max_length=1, choices=CHOICES, verbose_name="تپش قلب شدید")
    field_10 = models.CharField(max_length=1, choices=CHOICES, verbose_name="نگرانی شدید بدون دلیل")
    field_11 = models.CharField(max_length=1, choices=CHOICES, verbose_name="لرزش یا تعریق")
    field_12 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس از دست دادن کنترل")
    field_13 = models.CharField(max_length=1, choices=CHOICES, verbose_name="نگرانی در بیشتر روزها")
    field_14 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس اینکه اتفاق بدی در راه است")
    field_15 = models.CharField(max_length=1, choices=CHOICES, verbose_name="مشکل در آرام بودن")
    field_16 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس فشار در کارهای معمولی")
    field_17 = models.CharField(max_length=1, choices=CHOICES, verbose_name="تحریک‌پذیری")
    field_18 = models.CharField(max_length=1, choices=CHOICES, verbose_name="بی‌تحملی نسبت به مشکلات کوچک")
    field_19 = models.CharField(max_length=1, choices=CHOICES, verbose_name="مشکل در آرام شدن")
    field_20 = models.CharField(max_length=1, choices=CHOICES, verbose_name="احساس تحت فشار بودن")
    field_21 = models.CharField(max_length=1, choices=CHOICES, verbose_name="مشکل در تمرکز")

    depression_point = models.IntegerField(verbose_name='امتیاز افسردگی', null=True, blank=True)
    depression_analysis = models.CharField(verbose_name='آنالیز افسردگی', max_length=50, null=True, blank=True)
    anxiety_point = models.IntegerField(verbose_name='امتیاز اضطراب', null=True, blank=True)
    anxiety_analysis = models.CharField(verbose_name='آنالیز اضطراب', max_length=50, null=True, blank=True)
    stress_point = models.IntegerField(verbose_name='امتیاز استرس', null=True, blank=True)
    stress_analysis = models.CharField(verbose_name='آنالیز استرس', max_length=50, null=True, blank=True)

    class Meta:
        verbose_name = "فرم ارزیابی سلامت روان"
        verbose_name_plural = "فرم‌ های ارزیابی سلامت روان"

    def __str__(self):
        return f"فرم ارزیابی {self.patient}"
    
    def save(self, *args, **kwargs):
        depression_fields = [
            int(self.field_1), int(self.field_2), int(self.field_3),
            int(self.field_4), int(self.field_5), int(self.field_6),
            int(self.field_7),
        ]

        anxiety_fields = [
            int(self.field_8), int(self.field_9), int(self.field_10),
            int(self.field_11), int(self.field_12), int(self.field_13),
            int(self.field_14),
        ]

        stress_fields = [
            int(self.field_15), int(self.field_16), int(self.field_17),
            int(self.field_18), int(self.field_19), int(self.field_20),
            int(self.field_21),
        ]

        self.depression_point = sum(depression_fields) * 2
        self.anxiety_point = sum(anxiety_fields) * 2
        self.stress_point = sum(stress_fields) * 2

        if self.depression_point <= 9:
            self.depression_analysis = "نرمال"
        elif 10 <= self.depression_point <= 13:
            self.depression_analysis = "خفیف"
        elif 14 <= self.depression_point <= 20:
            self.depression_analysis = "متوسط"
        elif 21 <= self.depression_point <= 27:
            self.depression_analysis = "شدید"
        else:
            self.depression_analysis = "بسیار شدید"

        # تحلیل اضطراب
        if self.anxiety_point <= 7:
            self.anxiety_analysis = "نرمال"
        elif 8 <= self.anxiety_point <= 9:
            self.anxiety_analysis = "خفیف"
        elif 10 <= self.anxiety_point <= 14:
            self.anxiety_analysis = "متوسط"
        elif 15 <= self.anxiety_point <= 19:
            self.anxiety_analysis = "شدید"
        else:
            self.anxiety_analysis = "بسیار شدید"

        # تحلیل استرس
        if self.stress_point <= 14:
            self.stress_analysis = "نرمال"
        elif 15 <= self.stress_point <= 18:
            self.stress_analysis = "خفیف"
        elif 19 <= self.stress_point <= 25:
            self.stress_analysis = "متوسط"
        elif 26 <= self.stress_point <= 33:
            self.stress_analysis = "شدید"
        else:
            self.stress_analysis = "بسیار شدید"

        super().save(*args, **kwargs)

class NutritionReport(models.Model):
    CHOICES = [
        ('0', 'بندرت یا هرگز'),
        ('1', '1 تا 2 بار در هفته'),
        ('2', '3 تا 6 بار در هفته'),
        ('3', 'هر روز هفته'),
    ]

    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='patient_nutrition_report', verbose_name='بیمار')

    field_1 = models.CharField(max_length=1, choices=CHOICES, verbose_name="سبزیجات برگدار و غیرنشاسته‌ای")
    field_2 = models.CharField(max_length=1, choices=CHOICES, verbose_name="سبزیجات نشاسته‌ای")
    field_3 = models.CharField(max_length=1, choices=CHOICES, verbose_name="میوه تازه")
    field_4 = models.CharField(max_length=1, choices=CHOICES, verbose_name="غلات کامل")
    field_5 = models.CharField(max_length=1, choices=CHOICES, verbose_name="غلات تصفیه‌شده")
    field_6 = models.CharField(max_length=1, choices=CHOICES, verbose_name="لبنیات کم‌چرب یا جایگزین غنی‌شده")
    field_7 = models.CharField(max_length=1, choices=CHOICES, verbose_name="پروتئین‌های کم‌چرب")
    field_8 = models.CharField(max_length=1, choices=CHOICES, verbose_name="گوشت قرمز و فرآوری‌شده")
    field_9 = models.CharField(max_length=1, choices=CHOICES, verbose_name="حبوبات (عدس، لوبیا، نخود)")
    field_10 = models.CharField(max_length=1, choices=CHOICES, verbose_name="آجیل و دانه‌ها")
    field_11 = models.CharField(max_length=1, choices=CHOICES, verbose_name="روغن‌های سالم (مثل روغن زیتون)")
    field_12 = models.CharField(max_length=1, choices=CHOICES, verbose_name="غذاهای سرخ‌شده یا فست‌فود")
    field_13 = models.CharField(max_length=1, choices=CHOICES, verbose_name="نوشیدنی‌های شیرین")
    field_14 = models.CharField(max_length=1, choices=CHOICES, verbose_name="شیرینی‌ها و تنقلات شیرین")

    point = models.IntegerField(verbose_name='امتیاز تغذیه', null=True, blank=True)
    analysis = models.CharField(verbose_name='آنالیز تغذیه', max_length=50, null=True, blank=True)

    class Meta:
        verbose_name = "فرم ارزیابی تغذیه"
        verbose_name_plural = "فرم‌ های ارزیابی تغذیه"

    def __str__(self):
        return f"فرم ارزیابی تغذیه {self.patient}"
    
    def save(self, *args, **kwargs):
        positive_fields = [
            int(self.field_1),
            int(self.field_3),
            int(self.field_4),
            int(self.field_6),
            int(self.field_7),
            int(self.field_9),
            int(self.field_10),
            int(self.field_11),
        ]

        negative_fields = [
            int(self.field_2),
            int(self.field_5),
            int(self.field_8),
            int(self.field_12),
            int(self.field_13),
            int(self.field_14),
        ]

        positive_score = sum(positive_fields)
        negative_score = sum([-value for value in negative_fields])

        total_score = positive_score + negative_score

        self.point = total_score

        diet_percent = (total_score / 24) * 100

        if diet_percent >= 70:
            self.analysis = "الگوی تغذیه سالم"
        elif 40 <= diet_percent < 70:
            self.analysis = "متوسط (نیاز به اصلاح تغذیه‌ای)"
        else:
            self.analysis = "نیاز به مداخله تغذیه‌ای یا مشاوره تخصصی"

        super().save(*args, **kwargs)
