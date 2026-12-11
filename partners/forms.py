from django import forms

from .models import Partner, PartnerType


class PartnerForm(forms.ModelForm):
    partner_type = forms.ModelChoiceField(
        queryset=PartnerType.objects.order_by('name'),
        label='Тип партнёра',
        empty_label='— выберите тип —',
        error_messages={'required': 'Выберите тип партнёра из списка.'},
    )
    rating = forms.IntegerField(
        label='Рейтинг',
        min_value=0,
        error_messages={
            'required': 'Укажите рейтинг партнёра.',
            'invalid': 'Рейтинг должен быть целым числом, например 5.',
            'min_value': 'Рейтинг не может быть отрицательным. Введите число от 0 и больше.',
        },
    )

    class Meta:
        model = Partner
        fields = ['company_name', 'partner_type', 'rating', 'legal_address',
                  'inn', 'director_name', 'phone', 'email']
        labels = {
            'company_name': 'Наименование',
            'legal_address': 'Адрес',
        }
        error_messages = {
            'company_name': {'required': 'Введите наименование компании.'},
            'legal_address': {'required': 'Введите юридический адрес.'},
            'inn': {'required': 'Введите ИНН.'},
            'director_name': {'required': 'Введите ФИО директора.'},
            'phone': {'required': 'Введите телефон компании.'},
            'email': {'required': 'Введите email компании.',
                      'invalid': 'Email указан неверно. Пример правильного адреса: info@sport.ru'},
        }

    def clean_inn(self):
        inn = self.cleaned_data['inn'].strip()
        # ИНН юрлица содержит 10 цифр, ИНН индивидуального предпринимателя — 12
        if not inn.isdigit() or len(inn) not in (10, 12):
            raise forms.ValidationError('ИНН должен состоять из 10 или 12 цифр, без пробелов и букв.')
        return inn

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        digits_count = sum(symbol.isdigit() for symbol in phone)
        if digits_count < 10:
            raise forms.ValidationError('Телефон должен содержать не меньше 10 цифр, например +7 913 452 18 30.')
        return phone

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Единый стиль для всех полей формы
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form_input'
