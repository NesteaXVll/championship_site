# analyzer/admin.py
from django.contrib import admin
from .models import *

@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'middle_name']
    search_fields = ['last_name', 'first_name', 'middle_name']

@admin.register(Competence)
class CompetenceAdmin(admin.ModelAdmin):  
    list_display = ['name', 'block']    
    search_fields = ['name', 'block__name']  
    list_filter = ['block']

@admin.register(EducationalOrganization)
class EducationalOrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'municipality', 'type']
    search_fields = ['name']
    list_filter = ['municipality', 'type']

@admin.register(ChampionshipRole)
class ChampionshipRoleAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(ChampionshipType)
class ChampionshipTypeAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    list_display = ['participant', 'competency', 'year', 'place', 'org']
    list_filter = ['year', 'org__type__name']
    search_fields = ['participant__last_name','participant__first_name', 'competency__name', 'org__name']
    
    # Теперь все поля имеют свои ModelAdmin с search_fields
    autocomplete_fields = ['participant', 'role', 'competency', 'org', 'championship_type']

@admin.register(CompetenceBlock)
class CompetenceBlockAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(PartnerOffer)
class PartnerOfferAdmin(admin.ModelAdmin):
    list_display = ['partner_name', 'offer_type', 'participation']
    search_fields = [
        'partner_name', 
        'offer_type__name',
        'participation__participant__last_name',
        'participation__participant__first_name',
        'participation__competency__name'
    ]
    list_filter = ['offer_type']
    autocomplete_fields = ['participation', 'offer_type']

# Для остальных моделей
@admin.register(Municipality)
class MunicipalityAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(EducationOrgType)
class EducationOrgTypeAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(PartnerOfferType)
class PartnerOfferTypeAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

# Модели без autocomplete (если они не используются в autocomplete_fields)
@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ['participant', 'org', 'start_year']
    search_fields = ['participant__last_name', 'participant__first_name', 'org']
    autocomplete_fields = ['participant']

@admin.register(Employment)
class EmploymentAdmin(admin.ModelAdmin):
    list_display = ['participant', 'company_name', 'employment_year']
    search_fields = ['participant__last_name', 'participant__first_name', 'company_name']
    autocomplete_fields = ['participant']