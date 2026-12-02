import re

from rest_framework import serializers

from apps.contacto.models import MAX_MENSAJE, AsuntoMensaje


class CrearMensajeSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120)
    email = serializers.EmailField(max_length=254)
    telefono = serializers.CharField(max_length=20, required=False, allow_blank=True, default="")
    asunto = serializers.ChoiceField(choices=AsuntoMensaje.choices)
    mensaje = serializers.CharField(max_length=MAX_MENSAJE)

    def validate_telefono(self, valor):
        if not valor:
            return ""
        digitos = re.sub(r"[\s-]", "", valor)
        digitos = re.sub(r"^\+?51(?=9\d{8}$)", "", digitos)
        if not re.fullmatch(r"9\d{8}", digitos):
            raise serializers.ValidationError(
                "Escribe un celular de 9 dígitos que empiece con 9. Ej.: 987 654 321."
            )
        return digitos
