"""
Формите (валидация на въведените данни). Имената на полетата (FullName, LicensePlate, Form.Car.Make)
съвпадат с HTML формите, JavaScript-а и тестовете от край до край.
В шаблоните: {{ form|val:"Make" }} - стойността, {{ form|err:"Make" }} - грешката.
"""
from decimal import Decimal

from django import forms


class BgForm(forms.Form):
    """Форма с префикс, разделен с точка („Form.Car.Make“) вместо тире, и удобен достъп до стойностите."""

    def add_prefix(self, field_name):
        return f"{self.prefix}.{field_name}" if self.prefix else field_name

    def value(self, name):
        if self.is_bound:
            raw = self.data.get(self.add_prefix(name))
            return "" if raw is None else raw
        initial = self.initial.get(name, self.fields[name].initial if name in self.fields else None)
        if initial is None:
            return ""
        if isinstance(initial, (Decimal, float)):
            return f"{Decimal(str(initial)).normalize():f}"  # 12.50 → „12.5“, без запетая и без експонента
        return initial

    def error(self, name):
        errors = self.errors.get(name) if self.is_bound else None
        return errors[0] if errors else ""

    def non_field_errors_list(self):
        return list(self.non_field_errors()) if self.is_bound else []


class DecimalCommaField(forms.DecimalField):
    """
    Десетично число с точка или със запетая („27,5“ - така се пише на български). Полетата в шаблоните са
    текстови (inputmode="decimal"), защото числовото поле на браузъра превръща „27,5“ в 275.
    """

    def to_python(self, value):
        if isinstance(value, str):
            value = value.strip().replace(" ", "").replace("\u00a0", "").replace(",", ".")
        return super().to_python(value)


def required(message):
    return {"required": message}


def int_messages(field_label, required_message=None):
    messages = {"invalid": f"Полето „{field_label}“ трябва да е число.",
                "min_value": f"Невалидна стойност за „{field_label}“.", "max_value": f"Невалидна стойност за „{field_label}“."}
    if required_message:
        messages["required"] = required_message
    return messages
