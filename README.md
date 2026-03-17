# Invoices Analytics

Prueba técnica de análisis de datos sobre un dataset de facturas.

## Tecnologías utilizadas
- Python (pandas, plotly, fastapi, psycopg2, sqlalchemy)
- PostgreSQL
- Jupyter Notebook

## Estructura del proyecto
```
invoices-analytics/
├── data/
│   └── invoices_clean.csv
├── notebooks/
│   └── 01_limpieza.ipynb
│   └── 02_visualizaciones.ipynb
├── api/
│   ├── main.py
│   └── database.py
├── sql/
│   ├── ddl.sql
│   └── migrar_data.py
└── README.md
```

## Dependencias

Se recomienda crear un entorno virtual antes de instalar:
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
```

Instala las dependencias:
```bash
pip install -r requirements.txt
```

## Instalación

1. Clona el repositorio
```bash
git clone https://github.com/tu-usuario/invoices-analytics.git
```

2. Instala las dependencias
```bash
pip install pandas plotly fastapi uvicorn sqlalchemy psycopg2-binary
```

3. Configura la base de datos PostgreSQL y actualiza las credenciales en `.env`
## Variables de entorno

Este proyecto usa variables de entorno para proteger las credenciales de la base de datos.

Crea un archivo `.env` en la raíz del proyecto con la siguiente estructura:
```
DB_HOST=localhost
DB_NAME=invoices_db
DB_USER=tu_usuario
DB_PASSWORD=tu_password
```

> El archivo `.env` no se incluye en el repositorio por seguridad. 
> Nunca compartas ni subas este archivo a GitHub.

4. Crea las tablas
```bash
psql -U postgres -d analytics_inovices -f sql/ddl.sql
```

5. Carga los datos
```bash
python sql/migrar_data.py
```

6. Corre la API
```bash
cd api
uvicorn main:app --reload
```

## Decisiones técnicas

**Limpieza de datos**
- `unit_price` tenía 3 formatos distintos (`$`, `USD`, sin prefijo) — se estandarizó a float64
- `issue_date` tenía formatos `/` y `-` mezclados — se estandarizó a datetime64
- 501 fechas con mes 13 (valor imposible) — convertidas a NaT, no recuperables
- 140 duplicados exactos eliminados
- `customer_name` estandarizado con str.title() por inconsistencias de capitalización
- `total` nulo calculado con qty × unit_price cuando ambos valores estaban disponibles

**Modelado de datos**
- Se diseñó un star schema con 4 dimensiones y 1 tabla de hechos
- Tipos de datos optimizados: SMALLINT para qty/año/mes, NUMERIC(10,2) para precios
- Foreign keys para garantizar integridad referencial

**API REST**
- FastAPI por generación automática de Swagger en `/docs`
- Pydantic models como DTOs para validación y documentación del response
- Parámetros bind en queries para prevenir inyección SQL

**Visualización**
- Plotly por interactividad (hover, zoom) vs matplotlib/seaborn que son estáticos