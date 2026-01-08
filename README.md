# MercadoLibre Data & AI Services Challenge

**Autor:** Nicolas Nieto

Solución al desafío técnico de MercadoLibre para el área de Data & AI Services.

## Contenido

| Parte | Descripción | Archivos |
|-------|-------------|----------|
| **parte1_dashboards_duplicados** | Gestión de Dashboards Duplicados | `parte1_dashboards_duplicados.html` |
| **Parte 2** | Enriquecimiento de Descripciones con GenAI | `parte2_*.ipynb`, `flask/` |

---

## Parte 1: Dashboards Duplicados

Diseño de solución para detectar y gestionar dashboards duplicados en un entorno Data Mesh.

### Archivos
- `parte1_dashboards_duplicados.html` - Documentación técnica completa

### Puntos clave
- Modelo de datos: dashboard_asset, semantic_signature, duplicate_candidate, action_audit
- Algoritmo de detección: blocking + similarity scoring (Jaccard)
- Alineación con Data Mesh: federated governance, domain ownership

---

## Parte 2: Enriquecimiento con GenAI

Pipeline para extraer productos de MercadoLibre y enriquecer descripciones usando OpenAI GPT.

### Opción A: Google Colab (Recomendado)

1. Subir `parte2_enriquecimiento_genai.ipynb` a Google Colab
2. Configurar Secrets (🔑 panel izquierdo):
   - `MELI_APP_ID`
   - `MELI_CLIENT_SECRET`
   - `MELI_REDIRECT_URI`
   - `OPENAI_API_KEY`
3. Ejecutar celdas en orden

### Opción B: App Flask (Local)

```bash
cd flask
pip install flask requests openai
python app.py
```

O en Windows: doble click en `iniciar.bat`

Abrir http://localhost:5000

### Obtener credenciales

**MercadoLibre:**
1. Ir a https://developers.mercadolibre.com.ar/devcenter
2. Crear nueva aplicación
3. Copiar App ID y Client Secret
4. Configurar Redirect URI

**OpenAI:**
1. Ir a https://platform.openai.com/api-keys
2. Crear nueva API key

---

## Documentación adicional

| Archivo | Descripción |
|---------|-------------|
| `parte2_documentacion_tecnica.html` | Arquitectura y detalles técnicos |

---

## Estructura del proyecto

```
.
├── parte1_dashboards_duplicados.html
├── parte2_enriquecimiento_genai.ipynb
├── parte2_documentacion_tecnica.html
├── flask/
│   ├── app.py
│   ├── iniciar.bat
│   └── templates/
│       ├── index.html
│       └── docs.html
└── README.md
```

---

## Tecnologías utilizadas

- Python 3.x
- Flask
- OpenAI API (GPT-4o-mini)
- MercadoLibre API (OAuth 2.0)
- Google Colab

---

## Licencia

Este proyecto fue desarrollado como parte de un desafío técnico.
