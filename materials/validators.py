from urllib.parse import urlparse

from rest_framework import serializers


def validate_youtube_url(value):
    if not value:
        return
    parsed_url = urlparse(value)
    domain = parsed_url.netloc.lower()
    if domain not in ("youtube.com", "www.youtube.com"):
        raise serializers.ValidationError(
            "Допускаются только ссылки на ресурс youtube.com."
        )
