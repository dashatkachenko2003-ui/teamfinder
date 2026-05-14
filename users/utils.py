from django.core.exceptions import ValidationError
from django.core.paginator import Paginator

PAGINATION_COUNT = 12

GITHUB_PREFIXES = (
    'https://github.com/',
    'http://github.com/',
)


def paginate_queryset(request, queryset, per_page=PAGINATION_COUNT):
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(request.GET.get('page'))


def validate_github_url(url):
    if not url:
        return url

    if not url.startswith(GITHUB_PREFIXES):
        raise ValidationError('Введите корректную ссылку Github')

    return url
