from django.contrib import messages
from django.db import DatabaseError
from django.shortcuts import redirect, render

from .forms import PartnerForm
from .models import Partner

DATABASE_ERROR_TEXT = ('Не удалось связаться с базой данных. Проверьте, что сервер PostgreSQL '
                       'запущен, и обновите страницу.')


def render_error(request, error_text):
    return render(request, 'partners/error.html', {'error_text': error_text}, status=500)


def partner_list(request):
    try:
        partners = list(Partner.objects.select_related('partner_type').order_by('company_name'))
    except DatabaseError:
        return render_error(request, DATABASE_ERROR_TEXT)
    return render(request, 'partners/partner_list.html', {'partners': partners})


def get_partner_or_none(request, partner_id):
    try:
        return Partner.objects.select_related('partner_type').get(pk=partner_id)
    except Partner.DoesNotExist:
        messages.error(request, f'Партнёр с номером {partner_id} не найден. '
                                'Возможно, он был удалён. Выберите партнёра из списка.')
        return None


def save_partner_form(request, form, success_text):
    """Общая логика сохранения для добавления и редактирования."""
    if form.is_valid():
        form.save()
        messages.info(request, success_text)
        return True
    error_lines = [f'«{form.fields[name].label}»: {" ".join(errors)}'
                   for name, errors in form.errors.items()]
    messages.error(request, 'Данные не сохранены. Исправьте поля, выделенные красным: ' + ' '.join(error_lines))
    return False


def partner_create(request):
    try:
        form = PartnerForm(request.POST or None)
        if request.method == 'POST':
            name = request.POST.get('company_name', '').strip()
            if save_partner_form(request, form, f'Партнёр «{name}» добавлен.'):
                return redirect('partners:partner_list')
        return render(request, 'partners/partner_form.html',
                      {'form': form, 'page_title': 'Добавление партнёра'})
    except DatabaseError:
        return render_error(request, DATABASE_ERROR_TEXT)


def partner_edit(request, partner_id):
    try:
        partner = get_partner_or_none(request, partner_id)
        if partner is None:
            return redirect('partners:partner_list')
        # instance подставляет в поля текущие данные партнёра из базы
        form = PartnerForm(request.POST or None, instance=partner)
        if request.method == 'POST':
            if save_partner_form(request, form, f'Изменения партнёра «{partner.company_name}» сохранены.'):
                return redirect('partners:partner_list')
        return render(request, 'partners/partner_form.html',
                      {'form': form, 'page_title': 'Редактирование партнёра'})
    except DatabaseError:
        return render_error(request, DATABASE_ERROR_TEXT)


def partner_sales(request, partner_id):
    try:
        partner = get_partner_or_none(request, partner_id)
        if partner is None:
            return redirect('partners:partner_list')
        sales = partner.sales.select_related('product').order_by('-sale_date')
        return render(request, 'partners/partner_sales.html', {
            'partner': partner,
            'sales': list(sales),
            'total_sales': partner.get_total_sales(),
        })
    except DatabaseError:
        return render_error(request, DATABASE_ERROR_TEXT)


from .models import Product, ProductType, MaterialType
from .services import calculate_material


def product_list(request):
    products = Product.objects.all().select_related('product_type', 'material_type')
    return render(request, 'partners/product_list.html', {'products': products})


def calculator(request):
    product_types = ProductType.objects.all()
    material_types = MaterialType.objects.all()
    result = None

    if request.method == 'POST':
        try:
            pt_id = int(request.POST.get('product_type'))
            mt_id = int(request.POST.get('material_type'))
            qty = int(request.POST.get('quantity'))
            p1 = float(request.POST.get('param1'))
            p2 = float(request.POST.get('param2'))

            result = calculate_material(pt_id, mt_id, qty, p1, p2)
        except (ValueError, TypeError):
            messages.error(request, 'Все поля должны быть заполнены числами.')
            result = -1

    return render(
        request, 'partners/calculator.html', {
            'product_types': product_types,
            'material_types': material_types,
            'result': result
        }
    )