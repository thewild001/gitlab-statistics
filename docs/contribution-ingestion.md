# GitLab contribution ingestion

- Backfill inicial acotado por `GITLAB_CONTRIBUTION_BACKFILL_DAYS` (90 días por defecto).
- Reconciliación incremental por proyecto cada `GITLAB_CONTRIBUTION_SYNC_INTERVAL_SECONDS` (900 segundos por defecto), con solapamiento de tres días e idempotencia por proyecto + SHA.
- Ejecuta manualmente `python manage.py sync_gitlab_contributions` para iniciar o repetir la ingesta.
- Se conservan fechas de autoría y commit separadas. Los commits sin identidad GitLab inequívoca quedan sin vincular; no se emparejan autores por nombre.
- El correo del autor no se almacena en claro: se conserva únicamente una huella HMAC dependiente de `SECRET_KEY`. No debe usarse como identificador público ni para mostrar información personal.
- Las estadísticas de additions/deletions quedan nulas hasta que se incorpore una consulta de detalle por SHA; no se inventan ni se interpretan como productividad.
- Los webhooks Push aceleran la reconciliación, pero la ingesta periódica y el backfill son el mecanismo de completitud. La ventana de backfill limita la cobertura histórica inicial.
