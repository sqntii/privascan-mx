from privascan.checks import FAIL, PASS, WARN, run_all

GOOD_HTML = """
<html><body>
  <form action="/contacto" method="post">
    <input type="email" name="correo"><input name="nombre">
  </form>
  <footer><a href="/aviso-de-privacidad">Aviso de privacidad</a></footer>
</body></html>
"""

BAD_HTML = """
<html><body>
  <form action="http://ejemplo.mx/registro"><input name="telefono"></form>
</body></html>
"""

ALL_HEADERS = {
    "Strict-Transport-Security": "max-age=31536000",
    "Content-Security-Policy": "default-src 'self'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


def by_check(findings):
    return {f.check: f.status for f in findings}


def test_compliant_site_passes():
    r = by_check(run_all("https://ejemplo.mx", ALL_HEADERS, GOOD_HTML))
    assert r == {"https": PASS, "privacy_notice": PASS, "security_headers": PASS, "forms": PASS}


def test_insecure_site_fails():
    r = by_check(run_all("http://ejemplo.mx", {}, BAD_HTML))
    assert r == {"https": FAIL, "privacy_notice": FAIL, "security_headers": WARN, "forms": FAIL}


def test_form_without_personal_data_is_ignored():
    html = '<form action="http://ejemplo.mx/buscar"><input name="q"></form>'
    r = by_check(run_all("https://ejemplo.mx", ALL_HEADERS, html))
    assert r["forms"] == PASS
