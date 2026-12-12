# Exemplo sintético — path traversal

Vulnerabilidade **sintética e intencional** apenas para demonstrar/testar o OSPH. Não é código de produção.

- `app.py` vulnerável: junta entrada do usuário sem confinamento.
- `test_app.py` regressão: espera `ValueError` em `../secret.txt`.
- `fix.patch` correção mínima: resolve caminho e exige ficar dentro da base.

```bash
osph validate-patch examples/synthetic_vuln examples/synthetic_vuln/fix.patch \
  --allow-exec --test-cmd "python3 -m unittest discover -v"
# Esperado: BEFORE FAIL / AFTER PASS
```
