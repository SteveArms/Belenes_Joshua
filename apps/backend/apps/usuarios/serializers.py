from django.core.validators import RegexValidator
from rest_framework import serializers

from apps.usuarios.models import Direccion, Usuario

validar_telefono = RegexValidator(
    r"^\+?[0-9][0-9 -]{5,18}$",
    "Ingresa un teléfono válido: solo números, espacios, guiones y un + inicial.",
)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False, write_only=True)


class RegistroSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False, write_only=True)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)


class CambiarPasswordSerializer(serializers.Serializer):
    password_actual = serializers.CharField(trim_whitespace=False, write_only=True)
    password_nueva = serializers.CharField(trim_whitespace=False, write_only=True)


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ["id", "email", "first_name", "last_name", "telefono", "fecha_creacion"]
        read_only_fields = fields


class PerfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ["id", "email", "first_name", "last_name", "telefono", "fecha_creacion"]
        read_only_fields = ["id", "email", "fecha_creacion"]
        extra_kwargs = {
            "first_name": {"allow_blank": False},
            "last_name": {"allow_blank": False},
            "telefono": {"validators": [validar_telefono]},
        }


class DireccionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Direccion
        fields = [
            "id",
            "nombre_destinatario",
            "direccion",
            "ciudad",
            "departamento",
            "referencia",
            "telefono",
            "es_principal",
        ]
        read_only_fields = ["id"]
        extra_kwargs = {"telefono": {"validators": [validar_telefono]}}
