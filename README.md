# ⚡ Code Generator Pro  v1.0

Generador de scripts para **SQL Server · C# · Python · JavaScript**  
Tema oscuro · Paleta `#9D59C5 / #C559B6 / #C55981`

---

## Requisitos

- Python 3.8 o superior
- tkinter (incluido con Python en Windows)

## Ejecutar

```
run.bat
```
o directamente:
```
python code_generator.py
```

---

## Flujo de uso

| Paso | Acción |
|------|--------|
| 1 | Seleccionar lenguajes de salida (SQL, C#, Python, JS) |
| 2 | Ingresar letra de nomenclatura, nombre de tabla y base de datos |
| 3 | Marcar las operaciones CRUD deseadas |
| 4 | Agregar variantes WHERE adicionales si se necesitan |
| 5 | Escribir los campos (uno por línea) y pulsar **Cargar Campos** |
| 6 | Asignar tipos SQL Server y C# a cada campo |
| 7 | Pulsar **⚡ GENERAR CÓDIGO** |
| 8 | Pulsar **💾 Guardar Archivos** para exportar |

---

## Archivos generados

| Lenguaje | Archivo |
|----------|---------|
| SQL Server | `Tabla_StoredProcedures.sql` |
| C# | `Tabla_Repository.cs` |
| Python | `Tabla_repository.py` |
| JavaScript | `Tabla_repository.mjs` |
| JSON | `Tabla_schema.json` |

---

## Nomenclatura de Stored Procedures

```
{Letra}{Número}_{Operación}_{Tabla}_{CampoWhere}

Ejemplos:
  A1_CreateTable_Usuarios
  A2_SelectAll_Usuarios
  A3_SelectWhere_Usuarios_UsuarioId
  A4_Insert_Usuarios
  A5_Update_Usuarios_UsuarioId
  A6_DeleteAll_Usuarios
  A7_DeleteWhere_Usuarios_UsuarioId
  A8_CountRecords_Usuarios
```

---

## Estructura del proyecto

```
CodeGeneratorPro/
├── code_generator.py   ← Aplicación principal
├── run.bat             ← Lanzador Windows
├── requirements.txt    ← Dependencias
└── README.md           ← Este archivo
```
