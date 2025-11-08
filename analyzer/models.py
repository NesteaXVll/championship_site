from django.db import models

class Participant(models.Model):
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    middle_name = models.CharField(max_length=100, blank=True, null=True, verbose_name='Отчество')
    
    class Meta:
        db_table = 'participants'
        verbose_name = 'Участник'
        verbose_name_plural = 'Участники'
    
    def __str__(self):
        return f"{self.last_name} {self.first_name} {self.middle_name}"

class CompetenceBlock(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name='Блок компетенции')
    
    class Meta:
        db_table = 'competence_blocks'
        verbose_name = 'Блок компетенции'
        verbose_name_plural = 'Блоки компетенций'
    
    def __str__(self):
        return self.name

class Competence(models.Model):
    block = models.ForeignKey(CompetenceBlock, on_delete=models.CASCADE, db_column='block_id', verbose_name='Блок компетенции')
    name = models.CharField(max_length=200, unique=True, verbose_name='Компетенция')
    
    class Meta:
        db_table = 'competencies'
        verbose_name = 'Компетенция'
        verbose_name_plural = 'Компетенции'
    
    def __str__(self):
        return self.name

class Municipality(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name='Муниципалитет')
    
    class Meta:
        db_table = 'municipality'
        verbose_name = 'Муниципалитет'
        verbose_name_plural = 'Муниципалитет'
    
    def __str__(self):
        return self.name

class EducationOrgType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Тип образовательной организации')
    
    class Meta:
        db_table = 'education_org_types'
        verbose_name = 'Тип образовательной организации'
        verbose_name_plural = 'Типы образовательных организаций'
    
    def __str__(self):
        return self.name

class EducationalOrganization(models.Model):
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, db_column='municipality_id', verbose_name='Муниципалитет')
    type = models.ForeignKey(EducationOrgType, on_delete=models.CASCADE, db_column='type_id', verbose_name='Тип образовательной организации')
    name = models.CharField(max_length=300, verbose_name='Название')
    
    class Meta:
        db_table = 'educational_organizations'
        verbose_name = 'Образовательная организация'
        verbose_name_plural = 'Образовательные организации'
    
    def __str__(self):
        return self.name

class Education(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, db_column='participant_id', verbose_name='ФИО')
    org = models.CharField(max_length=300, blank=True, null=True, verbose_name='Организация')
    class_course = models.CharField(max_length=50, blank=True, null=True, verbose_name='Класс/Курс')
    start_year = models.IntegerField(blank=True, null=True, verbose_name='Начало обучения')
    end_year = models.IntegerField(blank=True, null=True, verbose_name='Конец обучения')
    specialization = models.CharField(max_length=300, blank=True, null=True, verbose_name='Направление (если есть)')
    
    class Meta:
        db_table = 'educations'
        verbose_name = 'Продолжение обучения'
        verbose_name_plural = 'Продолжение обучения'
    
    def __str__(self):
        return f"{self.participant} - {self.org}"

class Employment(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, db_column='participant_id', verbose_name='ФИО')
    company_name = models.CharField(max_length=300, verbose_name='Компания')
    position = models.CharField(max_length=200, blank=True, null=True, verbose_name='Должность')
    employment_year = models.IntegerField(blank=True, null=True, verbose_name='Год трудоустройства')
    
    class Meta:
        db_table = 'employments'
        verbose_name = 'Трудоустройство'
        verbose_name_plural = 'Трудоустройства'
    
    def __str__(self):
        return f"{self.participant} - {self.company_name}"

class ChampionshipRole(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Роль')
    
    class Meta:
        db_table = 'championship_roles'
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли в чемпионате'
    
    def __str__(self):
        return self.name

class PartnerOfferType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Тип')
    
    class Meta:
        db_table = 'partner_offer_types'
        verbose_name = 'Тип предложения'
        verbose_name_plural = 'Типы предложений партнеров'
    
    def __str__(self):
        return self.name

class ChampionshipType(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Тип чемпионата')
    
    class Meta:
        db_table = 'championship_types'
        verbose_name = 'Тип чемпионата'
        verbose_name_plural = 'Типы чемпионатов'
    
    def __str__(self):
        return self.name

class Participation(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, db_column='participant_id', verbose_name='ФИО')
    role = models.ForeignKey(ChampionshipRole, on_delete=models.CASCADE, db_column='role_id', verbose_name='Роль')
    competency = models.ForeignKey(Competence, on_delete=models.CASCADE, db_column='competency_id', verbose_name='Компетенция')
    org = models.ForeignKey(EducationalOrganization, on_delete=models.CASCADE, db_column='org_id', verbose_name='ОО')
    championship_type = models.ForeignKey(ChampionshipType, on_delete=models.CASCADE, db_column='championship_type_id', verbose_name='Тип чемпионата')
    year = models.IntegerField(verbose_name='Год')
    place = models.IntegerField(verbose_name='Результат (место)')
    
    class Meta:
        db_table = 'participations'
        verbose_name = 'Участие'
        verbose_name_plural = 'Участия'
    
    def __str__(self):
        return f"{self.participant} - {self.competency} ({self.year})"

class PartnerOffer(models.Model):
    participation = models.ForeignKey(Participation, on_delete=models.CASCADE, db_column='participation_id', verbose_name='Участник')
    partner_name = models.CharField(max_length=200, verbose_name='Партнер')
    offer_type = models.ForeignKey(PartnerOfferType, on_delete=models.CASCADE, db_column='offer_type_id', verbose_name='Тип')
    
    class Meta:
        db_table = 'partner_offers'
        verbose_name = 'Партнерское предложение'
        verbose_name_plural = 'Партнерские предложения'
    
    def __str__(self):
        return f"{self.partner_name} - {self.offer_type}"