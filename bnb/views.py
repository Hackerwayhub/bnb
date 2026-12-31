import logging

from django.shortcuts import render

logger = logging.getLogger(__name__)


def custom_bad_request(request, exception=None):
    """400 — malformed request (bad query, invalid cookie, etc.)."""
    logger.warning("400 Bad Request: %s — %s", request.path, exception)
    return render(request, "400.html", status=400)


def custom_permission_denied(request, exception=None):
    """403 — authenticated but not allowed (ownership, CSRF, etc.)."""
    logger.warning("403 Forbidden: %s — %s", request.path, exception)
    return render(request, "403.html", status=403)


def custom_page_not_found(request, exception=None):
    """404 — missing listing / removed resource / unknown URL."""
    logger.info("404 Not Found: %s — %s", request.path, exception)
    return render(request, "404.html", status=404)


def custom_server_error(request):
    """
    500 — unhandled exception.

    The response itself must never raise. If the 500 template fails
    for any reason (e.g. static file lookup, broken DB, broken session),
    we fall back to a minimal inline response so the user still gets a
    proper 500 status instead of a debug traceback or a connection reset.
    """
    logger.error("500 Server Error: %s", request.path, exc_info=True)
    try:
        return render(request, "500.html", status=500)
    except Exception:
        logger.exception("500.html itself failed to render — using fallback")
        from django.http import HttpResponse
        return HttpResponse(
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<title>Server Error</title></head>"
            "<body style='font-family:system-ui,sans-serif;text-align:center;"
            "padding:80px 20px;background:#1a1a1a;color:#f7f5f2;'>"
            "<h1 style='font-size:120px;margin:0;color:#FF6B6B;'>500</h1>"
            "<p style='font-size:18px;'>Something went wrong on our end. "
            "Please try again shortly.</p>"
            "<a href='/' style='display:inline-block;margin-top:24px;"
            "padding:12px 28px;background:#D32F2F;color:#fff;"
            "border-radius:10px;text-decoration:none;font-weight:600;'>"
            "Go to Homepage</a></div></body></html>",
            status=500,
            content_type="text/html; charset=utf-8",
        )