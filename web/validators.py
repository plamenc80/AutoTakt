"""Изисквания за паролата: поне 8 символа, цифра, главна и малка латинска буква."""
from django.core.exceptions import ValidationError


class DigitAndUppercaseValidator:
    def validate(self, password, user=None):
        problems = []
        if not any(c.isdigit() for c in password):
            problems.append(ValidationError("Паролата трябва да съдържа поне една цифра.", code="password_no_digit"))
        if not any("A" <= c <= "Z" for c in password):
            problems.append(ValidationError("Паролата трябва да съдържа поне една главна латинска буква.", code="password_no_upper"))
        if not any("a" <= c <= "z" for c in password):
            problems.append(ValidationError("Паролата трябва да съдържа поне една малка латинска буква.", code="password_no_lower"))
        if problems:
            raise ValidationError(problems)

    def get_help_text(self):
        return "Поне една цифра, една главна и една малка латинска буква."
