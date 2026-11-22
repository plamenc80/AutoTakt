"""
Middleware на уеб слоя:
- StatusPagesMiddleware: празен отговор с код за грешка (405, 400 ...) се показва като страницата на сайта;
- CanonicalUrlMiddleware: адресите не зависят от главни/малки букви, „/Index“ и наклонена черта накрая -
  пренасочване към каноничния адрес.
"""
import re

from django.http import HttpResponsePermanentRedirect
from django.shortcuts import render
from django.urls import Resolver404, get_resolver, resolve


class StatusPagesMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        is_html_request = "application/json" not in request.headers.get("Accept", "") and not request.path.startswith("/api/")
        if 400 <= response.status_code < 600 and not response.content and is_html_request:
            code = response.status_code
            title = {404: "Страницата не е намерена", 403: "Достъпът е забранен"}.get(code, "Възникна грешка")
            return render(request, "home/status_code.html", {"title": title, "code": code}, status=code)
        return response


def _route_patterns():
    """Всички адреси като регулярни изрази без значение от главни/малки букви: (израз, канонична форма)."""
    patterns = []

    def walk(items, prefix=""):
        for item in items:
            if hasattr(item, "url_patterns"):
                walk(item.url_patterns, prefix + str(item.pattern))
                continue
            route = prefix + str(item.pattern)
            parts = re.split(r"(<int:\w+>)", route)
            regex = "".join(r"(\d+)" if part.startswith("<int:") else re.escape(part) for part in parts)
            patterns.append((re.compile(f"^{regex}$", re.IGNORECASE), parts))
    walk(get_resolver().url_patterns)
    return patterns


class CanonicalUrlMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.patterns = None

    def __call__(self, request):
        if request.method in ("GET", "HEAD"):
            try:
                resolve(request.path_info)
            except Resolver404:
                target = self.canonical(request.path_info)
                if target:
                    query = request.META.get("QUERY_STRING")
                    return HttpResponsePermanentRedirect(target + (f"?{query}" if query else ""))
        return self.get_response(request)

    def canonical(self, path):
        candidate = path.strip("/")
        if candidate.lower().endswith("/index"):
            candidate = candidate[: -len("/index")]
        elif candidate.lower() == "index":
            candidate = ""
        if self.patterns is None:
            self.patterns = _route_patterns()
        for regex, parts in self.patterns:
            match = regex.match(candidate)
            if match:
                ids = iter(match.groups())
                rebuilt = "".join(next(ids) if part.startswith("<int:") else part for part in parts)
                if "/" + rebuilt != path:
                    return "/" + rebuilt
        return None
