# analyzer/views.py
from django.shortcuts import render
from django.db.models import Count
from .models import (
    Participation, Participant, EducationalOrganization,
    Employment, Education
)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
import pandas as pd
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from datetime import datetime

def analytics_dashboard(request):
    # Получаем выбранный год из параметров запроса
    selected_year = request.GET.get('year', 'all')
    
    # Базовый queryset для фильтрации
    participations_queryset = Participation.objects.all()
    
    # Фильтруем по году если выбран конкретный год
    if selected_year != 'all':
        participations_queryset = participations_queryset.filter(year=selected_year)
    
    # 1. Количество всех участий (с фильтром)
    total_participations = participations_queryset.count()
    
    # 2. Количество уникальных участников (с фильтром)
    unique_participants = Participant.objects.filter(
        participation__in=participations_queryset
    ).distinct().count()
    
    # 3. Вся статистика по организациям (с фильтром)
    all_org_stats = participations_queryset.values(
        'org__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')

    if all_org_stats:
        for org in all_org_stats:
            org['percentage'] = (org['count'] / total_participations) * 100 if total_participations > 0 else 0
    
    # 4. Топ-10 организаций для диаграммы
    top_org_stats = list(all_org_stats[:10])
    top_org_stats.reverse()
    
    # 5. Создаем горизонтальную диаграмму для топ-10
    plt.figure(figsize=(17, 10))
    
    if top_org_stats:
        org_names = [item['org__name'] for item in top_org_stats]
        org_counts = [item['count'] for item in top_org_stats]
        
        percentages = [(count / total_participations) * 100 for count in org_counts] if total_participations > 0 else [0] * len(org_counts)
        
        bars = plt.barh(org_names, percentages, color='lightblue', edgecolor='black', height=0.7)
        
        for i, (bar, count, percent) in enumerate(zip(bars, org_counts, percentages)):
            org_name = org_names[i]
            if len(org_name) > 50:
                org_name = org_name[:47] + "..."
            
            text_x = percent / 2
            plt.text(text_x, bar.get_y() + bar.get_height()/2, 
                    f'{count} ({percent:.1f}%)', 
                    va='center', ha='center', fontsize=11, fontweight='bold',
                    color='black', bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9))
        
        year_title = f" за {selected_year} год" if selected_year != 'all' else " за все время"
        plt.xlabel('Процент от общего количества участий (%)', fontsize=12)
        plt.ylabel('Образовательные организации', fontsize=12)
        plt.title(f'Топ-10 организаций по количеству участий{year_title} (всего участий: {total_participations})', fontsize=14, fontweight='bold')
        plt.xlim(0, max(percentages) * 1.1 if percentages else 100)
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        
    else:
        plt.text(0.5, 0.5, 'Нет данных для отображения', 
                ha='center', va='center', transform=plt.gca().transAxes, fontsize=16)
        plt.title('Участия по образовательным организациям')
    
    # Конвертируем график в изображение для HTML
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    
    graphic = base64.b64encode(image_png)
    graphic = graphic.decode('utf-8')
    plt.close()

    # 6. Статистика по трудоустройству и обучению (ВСЕГДА за все время)
    total_unique_participants = Participant.objects.distinct().count()
    
    employed_count = Employment.objects.values('participant').distinct().count()
    studying_count = Education.objects.values('participant').distinct().count()
    both_count = Participant.objects.filter(
        employment__isnull=False,
        education__isnull=False
    ).distinct().count()
    
    employed_only = employed_count - both_count
    studying_only = studying_count - both_count
    neither_count = total_unique_participants - employed_count - studying_count + both_count
    
    # Создаем круговую диаграмму
    plt.figure(figsize=(10, 8))
    
    labels = ['Только трудоустройство', 'Только обучение', 'Трудоустройство и обучение', 'Не трудоустроены и не учатся']
    sizes = [employed_only, studying_only, both_count, neither_count]
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']
    
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    plt.axis('equal')
    
    buffer_pie = io.BytesIO()
    plt.savefig(buffer_pie, format='png', dpi=100, bbox_inches='tight')
    buffer_pie.seek(0)
    image_png_pie = buffer_pie.getvalue()
    buffer_pie.close()
    
    graphic_pie = base64.b64encode(image_png_pie)
    graphic_pie = graphic_pie.decode('utf-8')
    plt.close()
    
    # Получаем список всех годов для выпадающего списка
    available_years = Participation.objects.values_list('year', flat=True).distinct().order_by('-year')

    # 7. СТАТИСТИКА: Участники с несколькими участиями
    # Участники с 2 и более участиями
    participants_with_multiple_years = Participant.objects.annotate(
        unique_years_count=Count('participation__year', distinct=True)
    ).filter(
        unique_years_count__gt=1
    ).count()

    # Передаем данные в шаблон
    context = {
        'total_participations': total_participations,
        'unique_participants': unique_participants,
        'top_org_stats': all_org_stats[:10],
        'all_org_stats': all_org_stats,
        'graphic': graphic,
        'graphic_pie': graphic_pie,
        'employment_stats': {
            'employed_only': employed_only,
            'studying_only': studying_only, 
            'both_count': both_count,
            'neither_count': neither_count,
            'total': total_unique_participants
        },
        'available_years': available_years,
        'selected_year': selected_year,
        'participants_with_multiple': participants_with_multiple_years
    }
    
    return render(request, 'analytics.html', context)

#--------------------------------------------------------------------------------------

def export_all_organizations_excel(request):
    """Экспорт таблицы со статистикой по организациям в Excel"""
    
    # Получаем выбранный год из параметров запроса
    selected_year = request.GET.get('year', 'all')
    
    # Базовый queryset для фильтрации (такая же логика как в analytics_dashboard)
    participations_queryset = Participation.objects.all()
    
    # Фильтруем по году если выбран конкретный год
    if selected_year != 'all':
        participations_queryset = participations_queryset.filter(year=selected_year)
    
    # Используем ту же логику, что и в analytics_dashboard (с фильтром)
    all_org_stats = participations_queryset.values(
        'org__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')
    
    total_participations = participations_queryset.count()
    
    # Добавляем проценты (от отфильтрованных данных)
    for org in all_org_stats:
        org['percentage'] = (org['count'] / total_participations) * 100 if total_participations > 0 else 0
    
    # Создаем простую таблицу для Excel
    data = []
    for i, org in enumerate(all_org_stats, 1):
        data.append({
            '№': i,
            'Организация': org['org__name'],
            'Количество участий': org['count'],
            'Процент от общего': f"{org['percentage']:.2f}%"
        })
    
    # Создаем Excel файл с учетом года в названии
    if selected_year != 'all':
        filename = f"organizations_stats_{selected_year}_year_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
        sheet_name = f'Статистика за {selected_year} год'
    else:
        filename = f"organizations_stats_all_time_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
        sheet_name = 'Статистика за все время'
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    df = pd.DataFrame(data)
    df.to_excel(response, sheet_name=sheet_name, index=False)
    
    return response

    #--------------------------------------------------------------------------------------
def export_employed_only_excel(request):
    """Экспорт участников только с трудоустройством"""
    employed_only_participants = Participant.objects.filter(
        employment__isnull=False,
        education__isnull=True
    ).distinct()
    
    data = []
    for participant in employed_only_participants:
        employments = Employment.objects.filter(participant=participant)
        for employment in employments:
            data.append({
                'ФИО': f"{participant.last_name} {participant.first_name} {participant.middle_name or ''}",
                'Компания': employment.company_name,
                'Должность': employment.position or '',
                'Год трудоустройства': employment.employment_year or ''
            })
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"только_трудоустроены_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    df = pd.DataFrame(data)
    df.to_excel(response, sheet_name='Только трудоустроены', index=False)
    return response

def export_studying_only_excel(request):
    """Экспорт участников только с обучением"""
    studying_only_participants = Participant.objects.filter(
        education__isnull=False,
        employment__isnull=True
    ).distinct()
    
    data = []
    for participant in studying_only_participants:
        educations = Education.objects.filter(participant=participant)
        for education in educations:
            data.append({
                'ФИО': f"{participant.last_name} {participant.first_name} {participant.middle_name or ''}",
                'Организация': education.org or '',
                'Класс/Курс': education.class_course or '',
                'Начало обучения': education.start_year or '',
                'Конец обучения': education.end_year or '',
                'Специализация': education.specialization or ''
            })
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"только_обучаются_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    df = pd.DataFrame(data)
    df.to_excel(response, sheet_name='Только обучаются', index=False)
    return response

def export_both_employed_studying_excel(request):
    """Экспорт участников с трудоустройством и обучением"""
    both_participants = Participant.objects.filter(
        employment__isnull=False,
        education__isnull=False
    ).distinct()
    
    data = []
    for participant in both_participants:
        employments = Employment.objects.filter(participant=participant)
        educations = Education.objects.filter(participant=participant)
        
        for employment in employments:
            for education in educations:
                data.append({
                    'ФИО': f"{participant.last_name} {participant.first_name} {participant.middle_name or ''}",
                    'Компания': employment.company_name,
                    'Должность': employment.position or '',
                    'Год трудоустройства': employment.employment_year or '',
                    'Учебная организация': education.org or '',
                    'Класс/Курс': education.class_course or '',
                    'Начало обучения': education.start_year or '',
                    'Конец обучения': education.end_year or '',
                    'Специализация': education.specialization or ''
                })
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"трудоустроены_и_учатся_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    df = pd.DataFrame(data)
    df.to_excel(response, sheet_name='Трудоустроены и учатся', index=False)
    return response

def export_neither_employed_nor_studying_excel(request):
    """Экспорт участников без трудоустройства и обучения"""
    neither_participants = Participant.objects.filter(
        employment__isnull=True,
        education__isnull=True
    ).distinct()
    
    data = []
    for participant in neither_participants:
        data.append({
            'ФИО': f"{participant.last_name} {participant.first_name} {participant.middle_name or ''}"
        })
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"не_трудоустроены_и_не_учатся_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    df = pd.DataFrame(data)
    df.to_excel(response, sheet_name='Не трудоустроены и не учатся', index=False)
    return response




def export_repeat_participants_excel(request):
    """Экспорт участников с участиями в разных годах"""
    # Участники, которые участвовали в 2+ разных годах
    repeat_participants = Participant.objects.annotate(
        unique_years_count=Count('participation__year', distinct=True)
    ).filter(
        unique_years_count__gt=1
    ).prefetch_related(
        'participation_set',
        'employment_set', 
        'education_set'
    )
    
    data = []
    for participant in repeat_participants:
        # Годы участий (уникальные)
        participation_years = sorted(set(
            participation.year for participation in participant.participation_set.all()
        ))
        years_str = ', '.join(map(str, participation_years))
        
        # Количество уникальных годов участия
        years_count = len(participation_years)
        
        # Информация о трудоустройстве
        employments = participant.employment_set.all()
        employment_info = ""
        if employments:
            employment_info = "; ".join([
                f"{emp.company_name} ({emp.position or 'должность не указана'})" 
                for emp in employments
            ])
        
        # Информация об обучении
        educations = participant.education_set.all()
        education_info = ""
        if educations:
            education_info = "; ".join([
                f"{edu.org or 'организация не указана'} ({edu.specialization or 'специализация не указана'})"
                for edu in educations
            ])
        
        data.append({
            'ФИО': f"{participant.last_name} {participant.first_name} {participant.middle_name or ''}",
            'Количество годов участия': years_count,
            'Годы участий': years_str,
            'Трудоустройство': employment_info,
            'Обучение': education_info
        })
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    filename = f"повторно_участвующие_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    df = pd.DataFrame(data)
    df.to_excel(response, sheet_name='Повторно участвующие', index=False)
    return response