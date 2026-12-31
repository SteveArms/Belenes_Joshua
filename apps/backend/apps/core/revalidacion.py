"""Avisa al frontend (Next.js) de que su caché de datos públicos quedó desactualizada."""

import json
import logging
import threading
import time
import urllib.error
import urllib.request

from django.conf import settings
from django.db import transaction

logger = logging.getLogger(__name__)
TIEMPO_ESPERA = 3
# Segundos entre intentos: cubren un reinicio corto de Next.js, como un despliegue.
ESPERAS_REINTENTO = (1, 3)


def _es_definitivo(error):
    # Un 4xx (secreto o etiqueta incorrectos) no se arregla reintentando.
    return isinstance(error, urllib.error.HTTPError) and error.code < 500


def _enviar(url, secreto, etiquetas):
    peticion = urllib.request.Request(
        url,
        data=json.dumps({"tags": etiquetas}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {secreto}"},
        method="POST",
    )
    for intento, espera in enumerate((*ESPERAS_REINTENTO, None), start=1):
        try:
            with urllib.request.urlopen(peticion, timeout=TIEMPO_ESPERA):
                return True
        except OSError as error:
            if _es_definitivo(error):
                logger.error("El frontend rechazó la revalidación (%s): %s", etiquetas, error)
                return False
            if espera is None:
                # Se rinde: la caché se renueva sola por tiempo y el cambio ya está guardado.
                logger.warning(
                    "No se pudo revalidar el frontend tras %s intentos (%s): %s",
                    intento,
                    etiquetas,
                    error,
                )
                return False
            time.sleep(espera)


def revalidar_frontend(*etiquetas, esperar=False):
    """esperar=True envía sin hilo: un comando terminaría antes que el hilo."""
    url, secreto = settings.FRONTEND_REVALIDACION_URL, settings.REVALIDACION_SECRETO
    if not (url and secreto):
        return
    lista = sorted(set(etiquetas))
    if esperar:
        transaction.on_commit(lambda: _enviar(url, secreto, lista))
        return
    # Tras el commit y en segundo plano: el panel no espera a Next.js.
    transaction.on_commit(
        lambda: threading.Thread(target=_enviar, args=(url, secreto, lista), daemon=True).start()
    )
