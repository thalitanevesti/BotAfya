# UniBot Afya - versão final

Chatbot web simples para suporte DTI.

## Rodar localmente

```cmd
pip install -r requirements.txt
python app.py
```

Acesse:

```text
http://localhost:5000
```

Para outro computador na mesma rede:

```text
http://SEU_IP:5000
```

## Railway / Render

O projeto já inclui:

- `Procfile`
- `requirements.txt`
- `runtime.txt`

Start command:

```cmd
gunicorn app:app
```
