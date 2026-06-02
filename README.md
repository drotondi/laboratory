# Dashboard de Salud — Damián Rotondi

Tablero personal de análisis de laboratorio, estilo Ornament. Muestra la evolución
temporal de cada marcador con su rango de referencia.

## Estructura del repositorio

```
/  (raíz del repo)
├── index.html          ← el dashboard (no se toca nunca)
├── data.json           ← los datos (esto es lo único que se actualiza)
├── labs_rotondi.xlsx   ← base de datos fuente (Excel)
├── excel_to_json.py    ← convierte el Excel en data.json
└── README.md           ← este archivo
```

El `index.html` lee el `data.json` que esté en la misma carpeta. Por eso, para
actualizar el tablero solo hay que reemplazar el `data.json`. El HTML queda fijo.

---

## Cómo publicarlo en GitHub Pages

1. Creá un repositorio nuevo en GitHub (recomendado: **privado**).
2. Subí estos archivos (arrastrá y soltá en la web de GitHub):
   `index.html`, `data.json`, `labs_rotondi.xlsx`, `excel_to_json.py`, `README.md`
3. En el repo: **Settings → Pages**.
4. En "Build and deployment", Source = **Deploy from a branch**.
5. Branch = **main**, carpeta = **/ (root)**. Guardá (Save).
6. Esperá 1-2 minutos. GitHub te da una URL del tipo:
   `https://TU-USUARIO.github.io/NOMBRE-DEL-REPO/`
7. Listo. Esa es tu dirección permanente del dashboard.

> Nota: en repos privados, GitHub Pages funciona con cuenta gratuita y solo
> vos (y a quien invites) pueden ver el sitio.

---

## Cómo actualizar con un análisis nuevo

El flujo cuando llega un PDF nuevo:

```
1.  Le paso el PDF nuevo a Claude.
2.  Claude actualiza labs_rotondi.xlsx (agrega el estudio y sus valores).
3.  Claude regenera data.json.
4.  Yo reemplazo en GitHub el data.json viejo por el nuevo
    (y opcionalmente el .xlsx).
5.  El dashboard se actualiza solo en 1-2 minutos.
```

No hay que tocar el `index.html` nunca.

### Si querés regenerar el JSON vos mismo

Con Python instalado, parado en la carpeta del repo:

```bash
pip install pandas openpyxl
python excel_to_json.py labs_rotondi.xlsx data.json
```

---

## Cómo probarlo en tu compu antes de subirlo

Si abrís `index.html` con doble clic, **el navegador bloquea la carga del
data.json** (es una restricción de seguridad para archivos locales). Para verlo
funcionando en local, levantá un mini-servidor:

```bash
# parado en la carpeta de los archivos:
python -m http.server 8000
```

Después abrí en el navegador: `http://localhost:8000`

(En GitHub Pages esto no hace falta: ahí se sirve por HTTP y carga directo.)

---

## Estructura del Excel (base de datos)

- **Datos**: una fila por cada medición (formato largo). Tabla principal.
- **Catálogo**: maestro de marcadores — nombre único, unidad, categoría, rangos.
- **Labs**: metadata de cada estudio (fecha, laboratorio, médico).
- **LÉEME**: notas internas.

La columna *Fuera_Rango* del Excel se calcula sola (BAJO / OK / ALTO).

---

## Aviso

Los rangos de referencia se unificaron a un criterio único y son **orientativos**.
No siempre coinciden con los de cada laboratorio. Este tablero no reemplaza la
consulta con un profesional médico.
