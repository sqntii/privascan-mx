# PrivaScan MX

**Open-source scanner that checks websites for basic compliance with Mexico's personal data protection law (LFPDPPP), mapped to ISO/IEC 27002 controls.**

*[Español abajo](#español)*

Most privacy scanners are built for GDPR or CCPA. PrivaScan MX focuses on Mexican regulation and on the needs of small and medium businesses, freelance developers and students who can't afford a commercial compliance audit.

> ⚠️ Early-stage project (v0.1.0). It flags common issues; it is **not** legal advice and does not replace a full compliance review.

## What it checks

| Check | What it looks for | Reference |
|---|---|---|
| `https` | Site is served over HTTPS | ISO 27002 8.24 |
| `privacy_notice` | Visible link to the *aviso de privacidad* | LFPDPPP |
| `security_headers` | HSTS, CSP, X-Content-Type-Options, X-Frame-Options | ISO 27002 8.24 / 8.28 |
| `forms` | Forms collecting personal data (email, phone, name, RFC, CURP) submit over HTTPS | LFPDPPP / ISO 27002 8.24 |

## Install

```bash
git clone https://github.com/<your-user>/privascan-mx.git
cd privascan-mx
pip install -e .
```

## Usage

```bash
privascan ejemplo.com.mx          # human-readable report
privascan ejemplo.com.mx --json   # JSON output for CI pipelines
```

Exit codes: `0` no failures, `1` at least one FAIL, `2` connection error.

Example output:

```
PrivaScan MX — https://ejemplo.com.mx/

[OK]  https: El sitio se sirve por HTTPS.
[X]   privacy_notice: No se encontró un enlace visible al aviso de privacidad.
[!]   security_headers: Faltan 2 encabezados de seguridad.
      - content-security-policy → ISO 27002 8.28 (codificación segura)
      - x-frame-options → ISO 27002 8.28 (codificación segura)
[OK]  forms: Los formularios con datos personales usan HTTPS (o no se encontraron).
```

## Roadmap

- [x] v0.1 — Core checks + CLI + JSON output
- [ ] Cookie and third-party tracker detection (before consent)
- [ ] Privacy notice content analysis (required sections: identity, purposes, ARCO rights)
- [ ] HTML report export
- [ ] GitHub Action for automatic checks on every deploy
- [ ] Multi-page crawling

## Development

```bash
pip install -e ".[dev]"
pytest
```

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). To report a vulnerability, see [SECURITY.md](SECURITY.md).

## License

MIT

---

## Español

**PrivaScan MX** es una herramienta de código abierto que revisa si un sitio web cumple con lo básico de la LFPDPPP: HTTPS, aviso de privacidad visible, encabezados de seguridad y formularios que envían datos personales de forma segura. Cada hallazgo se relaciona con controles de ISO/IEC 27002.

Está pensada para PyMEs, desarrolladores independientes y estudiantes en México y Latinoamérica.

```bash
pip install -e .
privascan ejemplo.com.mx
```

> Proyecto en etapa temprana. No es asesoría legal.
