# MCP Lazy Context Server (Python SDK)

This `src/` directory contains the Python implementation of the Model Context Protocol (MCP) Lazy Context server. It relies on the [official python-mcp](https://github.com/modelcontextprotocol/python-sdk) y `FastAPI` para ofrecer la capa web.

## Requisitos

- **Python**: 3.10+ recomendado.
- **Pip**: Para gestión de paquetes.

## Instalación y Configuración

El código procesa archivos `.md` de la carpeta `content/{skills,rules,agents}` relative a la raíz del repositorio, es decir, la estructura de carpetas esperada debe verse así:
```text
/
├── content/    <-- (Donde está el contenido en formato Markdown)
│   ├── skills/
│   ├── rules/
│   └── agents/
└── src/        <-- (Estás aquí)
    ├── domain/
    ├── server/
    └── main.py
```

Para instalar las dependencias localmente, crea un entorno virtual (recomendado) y usa `pip`:

```bash
cd src
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Para desarrollo / pruebas automatizadas
pip install -r requirements-dev.txt
```

## Ejecución

El servidor inicializa el contenido una única vez, al arrancar, cargándolo en memoria para maximizar el rendimiento.

### Stdio Transport (Modo de Consola)

Especial para clientes de línea de comandos, herramientas MCP embebidas, o agentes locales:

```bash
# Sin definir PORT, el servidor levantará en modo stdio
python3 main.py
```

### HTTP Transport (SSE Mode)

Si deseas utilizar transporte Streamable HTTP (SSE), exporta la variable `PORT`. 

```bash
# Exportando PORT, invocará uvicorn (vía FastAPI) automáticamente
PORT=8080 python3 main.py
```
Por defecto habilita CORS cross-domain universal (`*`), pero puedes limitarlo con `CORS_ORIGIN=http://client.local`

## Testing Automatizado

La batería de pruebas utiliza `pytest` y evalúa el correcto parseo, _tag match filtering_ robusto y validaciones. 

```bash
pytest tests/
```
