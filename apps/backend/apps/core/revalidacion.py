"""Avisa al frontend (Next.js) de que su caché de datos públicos quedó desactualizada."""

import json
import logging
import threading
import urllib.request

from django.conf import settings
from django.db import transaction

logger = logging.getLogger(__name__)
TIEMPO_ESPERA = 3


def _enviar(url, secreto, etiquetas):
    peticion = urllib.request.Request(
        url,
        data=json.dumps({"tags": etiquetas}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {secreto}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=TIEMPO_ESPERA):
            pass
    except OSError as error:
        # Si falla, la caché se renueva sola por tiempo; no debe romper el cambio.
        logger.warning("No se pudo revalidar el frontend (%s): %s", etiquetas, error)


def revalidar_frontend(*etiquetas):
    url, secreto = settings.FRONTEND_REVALIDACION_URL, settings.REVALIDACION_SECRETO
    if not (url and secreto):
        return
    lista = sorted(set(etiquetas))
    # Tras el commit y en segundo plano: el panel no espera a Next.js.
    transaction.on_commit(
        lambda: threading.Thread(target=_enviar, args=(url, secreto, lista), daemon=True).start()
    )
