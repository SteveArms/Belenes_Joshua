from django.utils.html import format_html


def url_optimizada(imagen):
    return imagen.build_url(fetch_format="auto", quality="auto")


def miniatura(imagen, lado=80):
    if not imagen:
        return "—"
    url = imagen.build_url(
        width=lado * 2, height=lado * 2, crop="fill", fetch_format="auto", quality="auto"
    )
    return format_html(
        '<img src="{}" alt="" width="{}" height="{}" style="object-fit: cover; border-radius: 4px">',
        url,
        lado,
        lado,
    )
