# Instrucciones para Agentes (AI Assistant Guide)

Si eres un **agente de IA** encargado de leer, modificar o extender la base del código ubicada en `src/`, aquí tienes la información fundamental que debes conocer para navegar y entender la arquitectura técnica elegida.

## Stack & Frameworks

- **Model Context Protocol**: Todas las abstracciones usan el paquete oficial [`mcp`](https://pypi.org/project/mcp/).
- **Web/Transporte HTTP**: Se emplea [FastAPI](https://fastapi.tiangolo.com/) y su middleware CORS mediante `uvicorn`. El transporte SSE recae directamente nativo y provisto por `SseServerTransport` de MCP.
- **Procesamiento Markdown**: Utilizamos `python-frontmatter` puro. La metadata es estructurada estrictamente bajo los modelos Pydantic ubicados en `domain/models.py`.
- **Testing**: Pruebas basadas en `pytest` y `pytest-asyncio` (`src/tests/`).

## Diseño Estructural

El código fue dividido respetando límites definidos; **evita mezclar responsabilidades transversales** al hacer refactors o agregar features.

- **`domain/` (Dominio de contenido)**: No dejes que dependa de FastAPI ni SDKs de red. Contiene `loader.py` encargado de parsear `.md`, extraer títulos genéricos a partir de _id_ (siempre utilizando `-` para espacios) y soportar _search matching_ por "AND" / "OR" (`tags`).
- **`server/` (Protocolo y Endpoints)**: 
  - `mcp_server.py`: Actúa como una fachada que instancía `mcp.server.Server`. Mantiene 3 colecciones en memoria de `loader.py`.
  - `tools.py`: Contiene exclusivamente los decoradores `@app.server.call_tool()`.
  - `resources.py`: Registra y propaga URIs como `skills://id`.
  - `transport.py`: Únicamente monta la aplicación `SseServerTransport` dentro de un contexto `FastAPI` (junto con el registro del endpoint estático `GET /health` obligatorio).
- **`main.py`**: El Entrypoint absoluto que direcciona hacia `stdio_server` o `FastAPI` dependiendo de la existencia de `os.environ.get("PORT")`.

## Reglas Inquebrantables a Respetar

1. **In-Memory Loader**: Los contenidos en la base de archivos **sólo** se parsean y se cargan al inicializar el servidor (`mcp_server.py => ContentLoader.load_all()`). Se requiere un reinicio si se realizan cambios a un Markdown en caliente (el _hot reloading_ es anti-patrón de arquitectura para este PRD). 
2. **Control de Errores**: Nunca falles agresivamente (raise / crash) si un `.md` se encuentra roto (sin description o sin YAML correcto); `loader.py` debe ignorarlo (skip) y reportar warnings a stdio silenciosamente. 
3. **Paths y Absolutos**: Cuando generes archivos u obtengas metadata, asume que el contexto y carpeta de contenido reside directamente en `../content/` (el raíz del repo general, no el de `src/`).
