# Threat model: Link shortener

| ID | Element | STRIDE | Threat | Severity | Mitigation | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T-1 | Redirect API | Spoofing | Open redirect to phishing sites | high | Target URL checked against a deny list on create | mitigated |
