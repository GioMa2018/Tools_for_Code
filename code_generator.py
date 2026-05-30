#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════╗
║            CODE GENERATOR PRO  v1.0                      ║
║     SQL Server  •  C#  •  Python  •  JavaScript          ║
╚══════════════════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import re
import json as json_lib
from datetime import datetime

# ══════════════════════════════════════════════════════════════
# PALETA DE COLORES
# ══════════════════════════════════════════════════════════════
C = {
    'bg':         '#0D0D1A',
    'bg2':        '#111128',
    'card':       '#161630',
    'input':      '#1C1C3A',
    'border':     '#2D2D58',
    'primary':    '#9D59C5',
    'secondary':  '#C559B6',
    'accent':     '#C55981',
    'text':       '#E8E8F5',
    'text2':      '#8888AA',
    'text3':      '#50508A',
    'white':      '#FFFFFF',
    'success':    '#4ECDC4',
    'warning':    '#FFE66D',
    'error':      '#FF6B6B',
    'kw':         '#BD93F9',
    'str_color':  '#50FA7B',
    'cmt':        '#6272A4',
    'param':      '#FFB86C',
    'number':     '#F1FA8C',
}

# ══════════════════════════════════════════════════════════════
# TIPOS DE DATOS
# ══════════════════════════════════════════════════════════════
SQL_TYPES = [
    'int', 'bigint', 'smallint', 'tinyint',
    'varchar(50)', 'varchar(100)', 'varchar(255)', 'varchar(MAX)',
    'nvarchar(50)', 'nvarchar(100)', 'nvarchar(255)', 'nvarchar(MAX)',
    'char(10)', 'nchar(10)', 'text', 'ntext',
    'decimal(18,2)', 'numeric(18,2)', 'float', 'real',
    'money', 'smallmoney', 'bit',
    'datetime', 'datetime2', 'date', 'time', 'smalldatetime',
    'binary(16)', 'varbinary(MAX)',
    'uniqueidentifier', 'xml', 'image',
]

CS_TYPES = [
    'string', 'int', 'long', 'short', 'byte',
    'decimal', 'double', 'float', 'bool', 'char',
    'DateTime', 'DateTimeOffset', 'TimeSpan',
    'byte[]', 'Guid', 'object',
    'int?', 'long?', 'decimal?', 'double?',
    'DateTime?', 'bool?', 'Guid?',
]

# ══════════════════════════════════════════════════════════════
# DEFINICIÓN DE OPERACIONES
# ══════════════════════════════════════════════════════════════
OPERATIONS = [
    (1, 'Create_Table',  'Create Table',     False),
    (2, 'Select_All',    'Select *',          False),
    (3, 'Select',  'Select * / Where',  True),
    (4, 'Insert',       'Insert',            False),
    (5, 'Update',       'Update',            True),
    (6, 'Delete_All',    'Delete All',        False),
    (7, 'Delete',  'Delete / Where',    True),
    (8, 'Count_Records', 'Count Records',     False),
]

SQL_KEYWORDS = [
    'CREATE', 'PROCEDURE', 'AS', 'BEGIN', 'END', 'TRANSACTION',
    'TRY', 'CATCH', 'SELECT', 'FROM', 'WHERE', 'INSERT', 'INTO',
    'VALUES', 'UPDATE', 'SET', 'DELETE', 'TABLE', 'COUNT', 'DECLARE',
    'PRINT', 'COMMIT', 'GO', 'AND', 'OR', 'NOT', 'NULL', 'TOP',
    'ORDER', 'BY', 'GROUP', 'HAVING', 'JOIN', 'LEFT', 'RIGHT',
    'INNER', 'OUTER', 'ON', 'DISTINCT', 'ALL', 'nvarchar', 'varchar',
    'int', 'bit', 'datetime', 'uniqueidentifier', 'MAX', 'CONCAT',
    'ERROR_PROCEDURE', 'ERROR_MESSAGE',
]


# ══════════════════════════════════════════════════════════════
# GENERADOR SQL
# ══════════════════════════════════════════════════════════════
class SQLGenerator:

    def _sp_name(self, letter, op_num, op_key, table, where_fields=None):
        name = f"{letter}{op_num}_{op_key}_{table}"
        if where_fields:
            name += '_' + '_'.join(where_fields)
        return name

    def _wrap_sp(self, sp_name, params, body):
        if params:
            formatted = []
            for i, p in enumerate(params):
                comma = ',' if i < len(params) - 1 else ''
                formatted.append(f"{p}{comma}")
            params_block = '\n'.join(formatted) + '\n'
        else:
            params_block = ''

        return (
            f"Create Procedure  {sp_name}\n"
            f"{params_block}"
            f"As\n"
            f"Begin\n"
            f"\tBegin transaction\n"
            f"\t\tBegin Try\n"
            f"\n"
            f"\t\t {body}\n"
            f"\n"
            f"\t\tEnd Try\n"
            f"\t\tBegin Catch\n"
            f"\t\t\tDeclare @mensaje nvarchar(MAX)\n"
            f"\t\t\tSet @mensaje = (Select(Concat(' Procedimiento: ', ERROR_PROCEDURE(), '- Error: ', ERROR_MESSAGE())));\n"
            f"\t\t\tPrint(@mensaje)\n"
            f"\t\tEnd Catch\n"
            f"\tCommit Transaction\n"
            f"End\n"
            f"GO\n"
        )

    def _gen_create_table(self, table, fields):
        lines = []
        for i, f in enumerate(fields):
            comma = ',' if i < len(fields) - 1 else ''
            lines.append(f"\t\t\t{f['name']} {f['sql_type']}{comma}")
        body = (
            f"CREATE TABLE [dbo].[{table}] (\n"
            + '\n'.join(lines) + '\n'
            + f"\t\t )"
        )
        return [], body

    def _gen_select_all(self, table):
        return [], f"SELECT * FROM [dbo].[{table}]"

    def _gen_select_where(self, table, fields, where_fields):
        params, where_clauses = [], []
        for wf in where_fields:
            st = next((f['sql_type'] for f in fields if f['name'].lower() == wf.lower()), 'nvarchar(MAX)')
            params.append(f"@{wf} {st}")
            where_clauses.append(f"{wf} = @{wf}")
        where_str = '\n\t\t\t AND '.join(where_clauses)
        body = f"SELECT * FROM [dbo].[{table}]\n\t\t WHERE {where_str}"
        return params, body

    def _gen_insert(self, table, fields):
        params = [f"@{f['name']} {f['sql_type']}" for f in fields]
        cols = ',\n\t\t\t\t'.join(f['name'] for f in fields)
        vals = ',\n\t\t\t\t'.join(f"@{f['name']}" for f in fields)
        body = (
            f"INSERT INTO [dbo].[{table}] (\n"
            f"\t\t\t\t{cols}\n"
            f"\t\t\t)\n"
            f"\t\t VALUES (\n"
            f"\t\t\t\t{vals}\n"
            f"\t\t\t)"
        )
        return params, body

    def _gen_update(self, table, fields, where_fields):
        all_params = {f['name']: f['sql_type'] for f in fields}
        for wf in where_fields:
            if wf not in all_params:
                all_params[wf] = 'nvarchar(MAX)'
        params = [f"@{n} {t}" for n, t in all_params.items()]
        set_fields = [f for f in fields if f['name'] not in where_fields]
        if not set_fields:
            set_fields = list(fields)
        set_str = ',\n\t\t\t\t'.join(f"{f['name']} = @{f['name']}" for f in set_fields)
        where_str = '\n\t\t\t AND '.join(f"{wf} = @{wf}" for wf in where_fields)
        body = (
            f"UPDATE [dbo].[{table}]\n"
            f"\t\t SET {set_str}\n"
            f"\t\t WHERE {where_str}"
        )
        return params, body

    def _gen_delete_all(self, table):
        return [], f"DELETE FROM [dbo].[{table}]"

    def _gen_delete_where(self, table, fields, where_fields):
        params, where_clauses = [], []
        for wf in where_fields:
            st = next((f['sql_type'] for f in fields if f['name'].lower() == wf.lower()), 'nvarchar(MAX)')
            params.append(f"@{wf} {st}")
            where_clauses.append(f"{wf} = @{wf}")
        where_str = '\n\t\t\t AND '.join(where_clauses)
        body = f"DELETE FROM [dbo].[{table}]\n\t\t WHERE {where_str}"
        return params, body

    def _gen_count_records(self, table):
        body = f"SELECT COUNT(*) AS TotalRecords\n\t\t FROM [dbo].[{table}]"
        return [], body

    def generate(self, config):
        letter = config['letter'].upper()
        table  = f"{letter}_{config['table']}"
        fields = config['fields']
        ops    = config['operations']
        sep    = '─' * 62

        parts = [
            f"-- {sep}",
            f"-- ⚡ CODE GENERATOR PRO",
            f"-- Tabla     : [{table}]",
            f"-- Generado  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"-- {sep}",
            "",
        ]

        # Op 1 - Create Table
        if ops.get(1):
            sp = self._sp_name(letter, 1, 'Create_Table', table)
            p, b = self._gen_create_table(table, fields)
            parts.append(self._wrap_sp(sp, p, b))

        # Op 2 - Select *
        if ops.get(2):
            sp = self._sp_name(letter, 2, 'Select_All', table)
            p, b = self._gen_select_all(table)
            parts.append(self._wrap_sp(sp, p, b))

        # Op 3 - Select * / Where
        if ops.get(3):
            w_ops = config.get('select_where_ops', [])
            if not w_ops and fields:
                w_ops = [[fields[0]['name']]]
            for wf in w_ops:
                if wf:
                    sp = self._sp_name(letter, 3, 'Select', table, wf)
                    p, b = self._gen_select_where(table, fields, wf)
                    parts.append(self._wrap_sp(sp, p, b))

        # Op 4 - Insert
        if ops.get(4):
            sp = self._sp_name(letter, 4, 'Insert', table)
            p, b = self._gen_insert(table, fields)
            parts.append(self._wrap_sp(sp, p, b))

        # Op 5 - Update
        if ops.get(5):
            u_ops = config.get('update_ops', [])
            if not u_ops and fields:
                u_ops = [[fields[0]['name']]]
            for wf in u_ops:
                if wf:
                    sp = self._sp_name(letter, 5, 'Update', table, wf)
                    p, b = self._gen_update(table, fields, wf)
                    parts.append(self._wrap_sp(sp, p, b))

        # Op 6 - Delete All
        if ops.get(6):
            sp = self._sp_name(letter, 6, 'Delete_All', table)
            p, b = self._gen_delete_all(table)
            parts.append(self._wrap_sp(sp, p, b))

        # Op 7 - Delete / Where
        if ops.get(7):
            d_ops = config.get('delete_where_ops', [])
            if not d_ops and fields:
                d_ops = [[fields[0]['name']]]
            for wf in d_ops:
                if wf:
                    sp = self._sp_name(letter, 7, 'Delete', table, wf)
                    p, b = self._gen_delete_where(table, fields, wf)
                    parts.append(self._wrap_sp(sp, p, b))

        # Op 8 - Count Records
        if ops.get(8):
            sp = self._sp_name(letter, 8, 'Count_Records', table)
            p, b = self._gen_count_records(table)
            parts.append(self._wrap_sp(sp, p, b))

        return '\n'.join(parts)


# ══════════════════════════════════════════════════════════════
# GENERADOR C# ADO.NET
# ══════════════════════════════════════════════════════════════
class CSharpGenerator:

    # ── Conversiones SqlDataReader → tipo C# ─────────────────
    _READER = {
        'string':         'reader["{n}"].ToString()',
        'int':            'Convert.ToInt32(reader["{n}"])',
        'long':           'Convert.ToInt64(reader["{n}"])',
        'short':          'Convert.ToInt16(reader["{n}"])',
        'byte':           'Convert.ToByte(reader["{n}"])',
        'decimal':        'Convert.ToDecimal(reader["{n}"])',
        'double':         'Convert.ToDouble(reader["{n}"])',
        'float':          'Convert.ToSingle(reader["{n}"])',
        'bool':           'Convert.ToBoolean(reader["{n}"])',
        'char':           'reader["{n}"].ToString()[0]',
        'DateTime':       'Convert.ToDateTime(reader["{n}"])',
        'DateTimeOffset': 'DateTimeOffset.Parse(reader["{n}"].ToString())',
        'TimeSpan':       'TimeSpan.Parse(reader["{n}"].ToString())',
        'Guid':           'Guid.Parse(reader["{n}"].ToString())',
        'byte[]':         '(byte[])reader["{n}"]',
        'object':         'reader["{n}"]',
    }

    def _read_expr(self, field):
        n   = field['name']
        typ = field['cs_type']
        if typ.endswith('?'):
            base = typ[:-1]
            inner = self._READER.get(base, 'reader["{n}"].ToString()').replace('{n}', n)
            return f'reader["{n}"] == DBNull.Value ? ({typ})null : ({base}){inner}'
        return self._READER.get(typ, 'reader["{n}"].ToString()').replace('{n}', n)

    # ── Wrapper exacto del usuario ────────────────────────────
    def _wrap(self, ret_type, func_name, extra_params, database, body):
        params = 'Type_Chart Chart, Type_Operation_Sql Operation'
        if extra_params:
            params += f', {extra_params}'
        indent = '                    '
        return (
            f'        public static {ret_type} {func_name}({params}) {{\n'
            f'            try {{\n'
            f'                using (SqlConnection Conexion = new SqlConnection(\n'
            f'                    Sql_Connection.Cadena_Conexion("{database}"))) {{\n'
            f'                    SqlCommand OrdenSql = new SqlCommand(\n'
            f'                        Get_Name_Stored_Procedure(Chart, Operation), Conexion);\n'
            f'                    OrdenSql.CommandType = CommandType.StoredProcedure;\n'
            f'\n'
            f'{body}\n'
            f'                }}\n'
            f'            }} catch (Exception e) {{\n'
            f'                throw new Exception(string.Format(\n'
            f'                    "Error {func_name}: {{0}} - {{1}}", e.Source, e.Message));\n'
            f'            }}\n'
            f'        }}'
        )

    # ── Cuerpos por tipo de operación ────────────────────────
    def _body_nonquery(self, param_fields=None):
        lines = []
        if param_fields:
            for f in param_fields:
                lines.append(
                    f'                    OrdenSql.Parameters.AddWithValue('
                    f'"@{f["name"]}", modelo.{f["name"]});')
        lines += [
            '                    Conexion.Open();',
            '                    return OrdenSql.ExecuteNonQuery();',
        ]
        return '\n'.join(lines)

    def _body_nonquery_direct(self, where_fields):
        """Para Delete/Where con params directos (no modelo)"""
        lines = [
            f'                    OrdenSql.Parameters.AddWithValue("@{f["name"]}", {f["name"]});'
            for f in where_fields
        ]
        lines += [
            '                    Conexion.Open();',
            '                    return OrdenSql.ExecuteNonQuery();',
        ]
        return '\n'.join(lines)

    def _body_select(self, table, fields, where_fields=None):
        model = f'{table}Model'
        add_params = ''
        if where_fields:
            add_params = '\n'.join(
                f'                    OrdenSql.Parameters.AddWithValue("@{f["name"]}", {f["name"]});'
                for f in where_fields
            ) + '\n'

        reads = '\n'.join(
            f'                            {f["name"]} = {self._read_expr(f)},'
            for f in fields
        )
        return (
            f'{add_params}'
            f'                    List<{model}> lista = new List<{model}>();\n'
            f'                    Conexion.Open();\n'
            f'                    SqlDataReader reader = OrdenSql.ExecuteReader();\n'
            f'                    while (reader.Read()) {{\n'
            f'                        lista.Add(new {model} {{\n'
            f'{reads}\n'
            f'                        }});\n'
            f'                    }}\n'
            f'                    return lista;'
        )

    def _body_count(self):
        return (
            '                    Conexion.Open();\n'
            '                    return Convert.ToInt32(OrdenSql.ExecuteScalar());'
        )

    # ── Modelo ────────────────────────────────────────────────
    def _gen_model(self, table, fields):
        props = '\n'.join(
            f'        public {f["cs_type"]} {f["name"]} {{ get; set; }}'
            for f in fields
        )
        return f'    public class {table}Model {{\n{props}\n    }}'

    # ── Punto de entrada ─────────────────────────────────────
    def generate(self, config):
        letter = config['letter'].upper()
        table  = f"{letter}_{config['table']}"
        db     = config['database']
        fields = config['fields']
        ops    = config['operations']
        model  = f'{table}Model'
        sep    = '=' * 62

        header = (
            f'// {sep}\n'
            f'// {chr(0x26A1)} CODE GENERATOR PRO  --  C# ADO.NET\n'
            f'// Tabla    : {table}\n'
            f'// Database : {db}\n'
            f'// Generado : {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n'
            f'// {sep}\n\n'
            f'using System;\n'
            f'using System.Collections.Generic;\n'
            f'using System.Data;\n'
            f'using System.Data.SqlClient;\n\n'
            f'namespace Generated.Repository\n{{\n\n'
        )

        model_class = self._gen_model(table, fields)
        methods = []

        def fname(*parts):
            return '_'.join(str(p) for p in parts if p)

        # Op 1 — CreateTable
        if ops.get(1):
            methods.append(self._wrap(
                'int', fname('Create_Table', table),
                None, db, self._body_nonquery()))

        # Op 2 — SelectAll
        if ops.get(2):
            methods.append(self._wrap(
                f'List<{model}>', fname('Select_All', table),
                None, db, self._body_select(table, fields)))

        # Op 3 — SelectWhere (variantes)
        if ops.get(3):
            w_ops = config.get('select_where_ops', [])
            if not w_ops and fields:
                w_ops = [[fields[0]['name']]]
            for wf_names in w_ops:
                if not wf_names:
                    continue
                wf = [f for f in fields if f['name'] in wf_names]
                if not wf:
                    wf = [{'name': n, 'sql_type': 'nvarchar(MAX)', 'cs_type': 'string'} for n in wf_names]
                extra = ', '.join(f'{f["cs_type"]} {f["name"]}' for f in wf)
                fn = fname('Select', table, '_'.join(wf_names))
                methods.append(self._wrap(
                    f'List<{model}>', fn, extra, db,
                    self._body_select(table, fields, wf)))

        # Op 4 — Insert
        if ops.get(4):
            methods.append(self._wrap(
                'int', fname('Insert', table),
                f'{model} modelo', db, self._body_nonquery(fields)))

        # Op 5 — Update (variantes)
        if ops.get(5):
            u_ops = config.get('update_ops', [])
            if not u_ops and fields:
                u_ops = [[fields[0]['name']]]
            for wf_names in u_ops:
                if not wf_names:
                    continue
                fn = fname('Update', table, '_'.join(wf_names))
                methods.append(self._wrap(
                    'int', fn, f'{model} modelo', db,
                    self._body_nonquery(fields)))

        # Op 6 — DeleteAll
        if ops.get(6):
            methods.append(self._wrap(
                'int', fname('Delete_All', table),
                None, db, self._body_nonquery()))

        # Op 7 — DeleteWhere (variantes)
        if ops.get(7):
            d_ops = config.get('delete_where_ops', [])
            if not d_ops and fields:
                d_ops = [[fields[0]['name']]]
            for wf_names in d_ops:
                if not wf_names:
                    continue
                wf = [f for f in fields if f['name'] in wf_names]
                if not wf:
                    wf = [{'name': n, 'sql_type': 'nvarchar(MAX)', 'cs_type': 'string'} for n in wf_names]
                extra = ', '.join(f'{f["cs_type"]} {f["name"]}' for f in wf)
                fn = fname('Delete', table, '_'.join(wf_names))
                methods.append(self._wrap(
                    'int', fn, extra, db,
                    self._body_nonquery_direct(wf)))

        # Op 8 — CountRecords
        if ops.get(8):
            methods.append(self._wrap(
                'int', fname('Count_Records', table),
                None, db, self._body_count()))

        repo = (
            f'    public class {table}Repository {{\n\n'
            + '\n\n'.join(methods) + '\n\n'
            + '    }'
        )

        return header + model_class + '\n\n' + repo + '\n\n}'


CS_KEYWORDS = [
    'public', 'static', 'int', 'string', 'bool', 'void', 'return',
    'new', 'using', 'try', 'catch', 'throw', 'class', 'List',
    'SqlConnection', 'SqlCommand', 'SqlDataReader', 'CommandType',
    'Convert', 'Exception', 'namespace', 'var', 'null', 'true',
    'false', 'while', 'if', 'else', 'get', 'set', 'DBNull',
    'StoredProcedure', 'Open', 'Read', 'Add',
]


# ══════════════════════════════════════════════════════════════
# GENERADOR JAVASCRIPT (Node.js · ESM)
# ══════════════════════════════════════════════════════════════
class JavaScriptGenerator:

    # SQL Server type → mssql package type
    _MSSQL = {
        'int':              'sql.Int',
        'bigint':           'sql.BigInt',
        'smallint':         'sql.SmallInt',
        'tinyint':          'sql.TinyInt',
        'bit':              'sql.Bit',
        'float':            'sql.Float',
        'real':             'sql.Real',
        'money':            'sql.Money',
        'smallmoney':       'sql.SmallMoney',
        'datetime':         'sql.DateTime',
        'datetime2':        'sql.DateTime2',
        'date':             'sql.Date',
        'time':             'sql.Time',
        'smalldatetime':    'sql.SmallDateTime',
        'uniqueidentifier': 'sql.UniqueIdentifier',
        'xml':              'sql.Xml',
        'image':            'sql.Image',
        'text':             'sql.Text',
        'ntext':            'sql.NText',
    }

    def _mssql_type(self, sql_type):
        st = sql_type.strip()
        stl = st.lower()

        # Exact hit
        if stl in self._MSSQL:
            return self._MSSQL[stl]

        def _n(prefix, default='100'):
            if '(' in st:
                inner = st[st.index('(')+1 : st.index(')')]
                return 'sql.MAX' if inner.upper() == 'MAX' else inner
            return default

        if stl.startswith('varchar'):
            n = _n('varchar')
            return f'sql.VarChar({n})'
        if stl.startswith('nvarchar'):
            n = _n('nvarchar')
            return f'sql.NVarChar({n})'
        if stl.startswith('nchar'):
            return f'sql.NChar({_n("nchar", "10")})'
        if stl.startswith('char'):
            return f'sql.Char({_n("char", "10")})'
        if stl.startswith('decimal'):
            inner = st[st.index('(')+1:st.index(')')] if '(' in st else '18,2'
            return f'sql.Decimal({inner})'
        if stl.startswith('numeric'):
            inner = st[st.index('(')+1:st.index(')')] if '(' in st else '18,2'
            return f'sql.Numeric({inner})'
        if stl.startswith('varbinary'):
            n = _n('varbinary', 'sql.MAX')
            return f'sql.VarBinary({n})'
        if stl.startswith('binary'):
            return f'sql.Binary({_n("binary", "16")})'

        return 'sql.NVarChar(sql.MAX)'

    @staticmethod
    def _camel(name):
        return name[0].lower() + name[1:] if name else name

    # ── SP names object ───────────────────────────────────────
    def _sp_names_obj(self, letter, table, config):
        ops    = config['operations']
        fields = config['fields']

        def spn(num, key, wf=None):
            n = f'{letter}{num}_{key}_{table}'
            return n + ('_' + '_'.join(wf) if wf else '')

        entries = []
        if ops.get(1):
            entries.append(f"    Create_Table:             '{spn(1,'Create_Table')}'")
        if ops.get(2):
            entries.append(f"    Select_All:               '{spn(2,'Select_All')}'")
        if ops.get(3):
            for wf in (config.get('select_where_ops') or ([[fields[0]['name']]] if fields else [])):
                if wf:
                    k = 'Select_' + '_'.join(wf)
                    entries.append(f"    {k}:  '{spn(3,'Select',wf)}'")
        if ops.get(4):
            entries.append(f"    Insert:                  '{spn(4,'Insert')}'")
        if ops.get(5):
            for wf in (config.get('update_ops') or ([[fields[0]['name']]] if fields else [])):
                if wf:
                    k = 'Update_' + '_'.join(wf)
                    entries.append(f"    {k}:          '{spn(5,'Update',wf)}'")
        if ops.get(6):
            entries.append(f"    Delete_All:               '{spn(6,'Delete_All')}'")
        if ops.get(7):
            for wf in (config.get('delete_where_ops') or ([[fields[0]['name']]] if fields else [])):
                if wf:
                    k = 'Delete_' + '_'.join(wf)
                    entries.append(f"    {k}:  '{spn(7,'Delete',wf)}'")
        if ops.get(8):
            entries.append(f"    Count_Records:            '{spn(8,'Count_Records')}'")

        return (
            f'export const SP_{table} = {{\n'
            + ',\n'.join(entries) + '\n'
            + '};\n'
        )

    # ── Wrappers de cuerpo ────────────────────────────────────
    def _inputs_block(self, fields):
        lines = []
        for f in fields:
            name  = f['name']
            mtype = self._mssql_type(f['sql_type'])
            src   = f"modelo.{self._camel(name)}" if f.get('from_model') else self._camel(name)
            lines.append(f"            .input('{name}', {mtype}, {src})")
        return '\n'.join(lines)

    def _body_select(self, sp_name, where_fields=None, all_fields=None, from_model=False):
        lines = [
            '        const pool = await getConnection();',
            '        const result = await pool.request()',
        ]
        if where_fields:
            for f in where_fields:
                f2 = dict(f)
                f2['from_model'] = from_model
                lines.append(
                    f"            .input('{f['name']}', {self._mssql_type(f['sql_type'])}, "
                    f"{'modelo.' if from_model else ''}{self._camel(f['name'])})"
                )
        lines += [f"            .execute('{sp_name}');", '        return result.recordset;']
        return '\n'.join(lines)

    def _body_nonquery(self, sp_name, param_fields=None, from_model=False):
        lines = [
            '        const pool = await getConnection();',
            '        const result = await pool.request()',
        ]
        if param_fields:
            for f in param_fields:
                src = f"modelo.{self._camel(f['name'])}" if from_model else self._camel(f['name'])
                lines.append(
                    f"            .input('{f['name']}', {self._mssql_type(f['sql_type'])}, {src})"
                )
        lines += [f"            .execute('{sp_name}');", '        return result.rowsAffected[0];']
        return '\n'.join(lines)

    def _body_count(self, sp_name):
        return (
            '        const pool = await getConnection();\n'
            '        const result = await pool.request()\n'
            f"            .execute('{sp_name}');\n"
            '        return result.recordset[0]?.TotalRecords ?? 0;'
        )

    # ── Función async ─────────────────────────────────────────
    def _func(self, name, js_params, body):
        param_str = ', '.join(js_params)
        return (
            f'export async function {name}({param_str}) {{\n'
            f'    try {{\n'
            f'{body}\n'
            f'    }} catch (error) {{\n'
            f'        throw new Error(`Error {name}: ${{error.message}}`);\n'
            f'    }}\n'
            f'}}'
        )

    # ── Divisor de sección ────────────────────────────────────
    @staticmethod
    def _div(num, label):
        dash = '─' * max(1, 58 - len(label))
        return f'// ── Op {num}: {label} {dash}'

    # ── Punto de entrada ─────────────────────────────────────
    def generate(self, config):
        letter = config['letter'].upper()
        table  = f"{letter}_{config['table']}"
        db     = config['database']
        fields = config['fields']
        ops    = config['operations']
        sep    = '=' * 62

        def spn(num, key, wf=None):
            n = f'{letter}{num}_{key}_{table}'
            return n + ('_' + '_'.join(wf) if wf else '')

        def resolve_where(op_num, key):
            lst = config.get(key, [])
            return lst if lst else ([[fields[0]['name']]] if fields else [])

        header = (
            f'// {sep}\n'
            f'// ⚡ CODE GENERATOR PRO  --  JavaScript / Node.js\n'
            f'// Tabla    : {table}\n'
            f'// Database : {db}\n'
            f'// Generado : {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n'
            f'// {sep}\n\n'
            f"import sql from 'mssql';\n"
            f"import {{ getConnection }} from '../config/database.mjs';\n"
        )

        sp_obj = self._sp_names_obj(letter, table, config)
        parts  = [header + '\n' + sp_obj]

        # Op 1 — CreateTable
        if ops.get(1):
            body = self._body_nonquery(spn(1, 'Create_Table'))
            parts.append(self._div(1, 'Create Table') + '\n'
                         + self._func(f'createTable_{table}', [], body))

        # Op 2 — SelectAll
        if ops.get(2):
            body = self._body_select(spn(2, 'Select_All'))
            parts.append(self._div(2, 'Select All') + '\n'
                         + self._func(f'selectAll_{table}', [], body))

        # Op 3 — SelectWhere
        if ops.get(3):
            for wf_names in resolve_where(3, 'select_where_ops'):
                if not wf_names:
                    continue
                wf = [f for f in fields if f['name'] in wf_names] or \
                     [{'name': n, 'sql_type': 'nvarchar(MAX)'} for n in wf_names]
                js_p = [self._camel(f['name']) for f in wf]
                body = self._body_select(spn(3, 'Select', wf_names), wf)
                fn   = f'selectWhere_{table}_' + '_'.join(wf_names)
                parts.append(self._div(3, 'Select Where (' + ', '.join(wf_names) + ')') + '\n'
                             + self._func(fn, js_p, body))

        # Op 4 — Insert
        if ops.get(4):
            body = self._body_nonquery(spn(4, 'Insert'), fields, from_model=True)
            # JSDoc hint
            props = ', '.join(f'{self._camel(f["name"])}: {f["cs_type"]}' for f in fields)
            jsdoc = f'/** @param {{{{ {props} }}}} modelo */'
            parts.append(self._div(4, 'Insert') + '\n' + jsdoc + '\n'
                         + self._func(f'insert_{table}', ['modelo'], body))

        # Op 5 — Update
        if ops.get(5):
            for wf_names in resolve_where(5, 'update_ops'):
                if not wf_names:
                    continue
                body = self._body_nonquery(spn(5, 'Update', wf_names), fields, from_model=True)
                fn   = f'update_{table}_' + '_'.join(wf_names)
                props = ', '.join(f'{self._camel(f["name"])}: {f["cs_type"]}' for f in fields)
                jsdoc = f'/** @param {{{{ {props} }}}} modelo */'
                parts.append(self._div(5, 'Update (' + ', '.join(wf_names) + ')') + '\n'
                             + jsdoc + '\n' + self._func(fn, ['modelo'], body))

        # Op 6 — DeleteAll
        if ops.get(6):
            body = self._body_nonquery(spn(6, 'Delete_All'))
            parts.append(self._div(6, 'Delete All') + '\n'
                         + self._func(f'deleteAll_{table}', [], body))

        # Op 7 — DeleteWhere
        if ops.get(7):
            for wf_names in resolve_where(7, 'delete_where_ops'):
                if not wf_names:
                    continue
                wf = [f for f in fields if f['name'] in wf_names] or \
                     [{'name': n, 'sql_type': 'nvarchar(MAX)'} for n in wf_names]
                js_p = [self._camel(f['name']) for f in wf]
                body = self._body_nonquery(spn(7, 'Delete', wf_names), wf)
                fn   = f'deleteWhere_{table}_' + '_'.join(wf_names)
                parts.append(self._div(7, 'Delete Where (' + ', '.join(wf_names) + ')') + '\n'
                             + self._func(fn, js_p, body))

        # Op 8 — CountRecords
        if ops.get(8):
            body = self._body_count(spn(8, 'Count_Records'))
            parts.append(self._div(8, 'Count Records') + '\n'
                         + self._func(f'countRecords_{table}', [], body))

        return '\n\n'.join(parts) + '\n'


JS_KEYWORDS_PRIMARY = [
    'export', 'import', 'from', 'const', 'let', 'var',
    'async', 'await', 'function', 'return', 'try', 'catch',
    'throw', 'new', 'if', 'else', 'while', 'for', 'of', 'in',
    'null', 'undefined', 'true', 'false',
]
JS_KEYWORDS_API = [
    'sql', 'getConnection', 'pool', 'request', 'execute',
    'input', 'recordset', 'rowsAffected', 'Error',
]


# ══════════════════════════════════════════════════════════════
# GENERADOR PYTHON (pyodbc)
# ══════════════════════════════════════════════════════════════
class PythonGenerator:
    """
    Genera repositorio Python usando pyodbc + dataclasses.
    Convenciones:
      - PascalCase  → snake_case para nombres de métodos y atributos
      - Type hints  en todos los métodos
      - @dataclass  para el modelo
      - Context manager  (with get_connection())
      - ODBC escape syntax  {CALL sp_name (?,?,...)}
    """

    # SQL Server → Python type hint
    _PY_TYPE = {
        'int':              'int',
        'bigint':           'int',
        'smallint':         'int',
        'tinyint':          'int',
        'bit':              'bool',
        'float':            'float',
        'real':             'float',
        'money':            'Decimal',
        'smallmoney':       'Decimal',
        'decimal':          'Decimal',
        'numeric':          'Decimal',
        'datetime':         'datetime',
        'datetime2':        'datetime',
        'date':             'date',
        'time':             'time',
        'smalldatetime':    'datetime',
        'uniqueidentifier': 'str',
        'xml':              'str',
        'text':             'str',
        'ntext':            'str',
        'image':            'bytes',
    }

    def _py_type(self, sql_type: str) -> str:
        st = sql_type.strip().lower()
        if st in self._PY_TYPE:
            return self._PY_TYPE[st]
        for prefix, typ in [
            ('varchar',   'str'),   ('nvarchar',  'str'),
            ('char',      'str'),   ('nchar',     'str'),
            ('binary',    'bytes'), ('varbinary', 'bytes'),
            ('decimal',   'Decimal'),('numeric',  'Decimal'),
        ]:
            if st.startswith(prefix):
                return typ
        return 'str'

    @staticmethod
    def _snake(name: str) -> str:
        """PascalCase / camelCase → snake_case"""
        s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', name)
        s = re.sub(r'([a-z\d])([A-Z])',     r'\1_\2', s)
        return s.lower()

    def _sp_call(self, sp_name: str, n_params: int) -> str:
        if n_params == 0:
            return f'{{CALL {sp_name}}}'
        marks = ', '.join(['?'] * n_params)
        return f'{{CALL {sp_name} ({marks})}}'

    # ── Imports necesarios según tipos ────────────────────────
    def _needed_imports(self, fields):
        types = {self._py_type(f['sql_type']) for f in fields}
        extras = []
        if 'Decimal'  in types: extras.append('from decimal import Decimal')
        if 'datetime' in types or 'date' in types or 'time' in types:
            parts = []
            if 'datetime' in types: parts.append('datetime')
            if 'date'     in types: parts.append('date')
            if 'time'     in types: parts.append('time')
            extras.append('from datetime import ' + ', '.join(parts))
        return extras

    # ── Modelo dataclass ──────────────────────────────────────
    def _gen_model(self, table: str, fields: list) -> str:
        lines = []
        for f in fields:
            py_t  = self._py_type(f['sql_type'])
            snake = self._snake(f['name'])
            lines.append(f'    {snake}: Optional[{py_t}] = None')
        props = '\n'.join(lines)
        return (
            f'@dataclass\n'
            f'class {table}Model:\n'
            f'{props}\n'
        )

    # ── Cuerpo de método no-query ─────────────────────────────
    def _body_nonquery(self, sp_name: str, param_fields=None, from_model=False):
        ind = '                    '   # 20 spaces — alinea bajo el primer arg
        if param_fields:
            marks = ', '.join(['?'] * len(param_fields))
            call  = f'{{CALL {sp_name} ({marks})}}'
            if from_model:
                arg_lines = (',\n' + ind).join(
                    f'modelo.{self._snake(f["name"])}' for f in param_fields
                )
            else:
                arg_lines = (',\n' + ind).join(
                    self._snake(f['name']) for f in param_fields
                )
            exec_line = (
                f'                cursor.execute(\n'
                f'                    "{call}",\n'
                f'                    {arg_lines}\n'
                f'                )'
            )
        else:
            call      = f'{{CALL {sp_name}}}'
            exec_line = f'                cursor.execute("{call}")'

        return (
            f'            with get_connection() as conn:\n'
            f'                cursor = conn.cursor()\n'
            f'{exec_line}\n'
            f'                conn.commit()\n'
            f'                return cursor.rowcount'
        )

    # ── Cuerpo de método select ───────────────────────────────
    def _body_select(self, sp_name: str, table: str, fields: list,
                     where_fields=None):
        model = f'{table}Model'
        if where_fields:
            marks = ', '.join(['?'] * len(where_fields))
            call  = f'{{CALL {sp_name} ({marks})}}'
            args  = ', '.join(self._snake(f['name']) for f in where_fields)
            exec_line = f'                cursor.execute("{call}", {args})'
        else:
            call      = f'{{CALL {sp_name}}}'
            exec_line = f'                cursor.execute("{call}")'

        map_lines = '\n'.join(
            f'                        {self._snake(f["name"])}=row.{f["name"]},'
            for f in fields
        )
        return (
            f'            with get_connection() as conn:\n'
            f'                cursor = conn.cursor()\n'
            f'{exec_line}\n'
            f'                rows = cursor.fetchall()\n'
            f'                return [\n'
            f'                    {model}(\n'
            f'{map_lines}\n'
            f'                    )\n'
            f'                    for row in rows\n'
            f'                ]'
        )

    # ── Cuerpo count ──────────────────────────────────────────
    def _body_count(self, sp_name: str):
        call = f'{{CALL {sp_name}}}'
        return (
            f'            with get_connection() as conn:\n'
            f'                cursor = conn.cursor()\n'
            f'                cursor.execute("{call}")\n'
            f'                row = cursor.fetchone()\n'
            f'                return int(row[0]) if row else 0'
        )

    # ── Wrapper de método ─────────────────────────────────────
    def _method(self, name: str, params: str, ret_type: str, body: str) -> str:
        return (
            f'    @staticmethod\n'
            f'    def {name}({params}) -> {ret_type}:\n'
            f'        try:\n'
            f'{body}\n'
            f'        except Exception as e:\n'
            f'            raise Exception(f"Error {name}: {{e}}") from e\n'
        )

    # ── Divisor ───────────────────────────────────────────────
    @staticmethod
    def _div(num: int, label: str) -> str:
        dash = '─' * max(1, 56 - len(label))
        return f'    # ── Op {num}: {label} {dash}'

    # ── Punto de entrada ─────────────────────────────────────
    def generate(self, config: dict) -> str:
        letter = config['letter'].upper()
        table  = f"{letter}_{config['table']}"
        db     = config['database']
        fields = config['fields']
        ops    = config['operations']
        sep    = '=' * 62

        def spn(num, key, wf=None):
            n = f'{letter}{num}_{key}_{table}'
            return n + ('_' + '_'.join(wf) if wf else '')

        def resolve(key):
            lst = config.get(key, [])
            return lst if lst else ([[fields[0]['name']]] if fields else [])

        extra_imports = self._needed_imports(fields)
        imports_block = '\n'.join(extra_imports) + ('\n' if extra_imports else '')

        header = (
            f'# {sep}\n'
            f'# ⚡ CODE GENERATOR PRO  --  Python / pyodbc\n'
            f'# Tabla    : {table}\n'
            f'# Database : {db}\n'
            f'# Generado : {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n'
            f'# {sep}\n\n'
            f'import pyodbc\n'
            f'from dataclasses import dataclass\n'
            f'from typing import List, Optional\n'
            f'{imports_block}\n'
            f'# ── Cadena de conexión ─────────────────────────────────────\n'
            f'CONNECTION_STRING = (\n'
            f'    "DRIVER={{ODBC Driver 17 for SQL Server}};"\n'
            f'    "SERVER=tu_servidor;"\n'
            f'    "DATABASE={db};"\n'
            f'    "Trusted_Connection=yes;"\n'
            f')\n\n'
            f'def get_connection() -> pyodbc.Connection:\n'
            f'    return pyodbc.connect(CONNECTION_STRING)\n'
        )

        model_str = self._gen_model(table, fields)

        methods = []

        # Op 1 — CreateTable
        if ops.get(1):
            body = self._body_nonquery(spn(1, 'Create_Table'))
            methods.append(
                self._div(1, 'Create Table') + '\n' +
                self._method('create_table', '', 'int', body))

        # Op 2 — SelectAll
        if ops.get(2):
            body = self._body_select(spn(2, 'Select_All'), table, fields)
            methods.append(
                self._div(2, 'Select All') + '\n' +
                self._method('select_all', '',
                             f'List[{table}Model]', body))

        # Op 3 — SelectWhere
        if ops.get(3):
            for wf_names in resolve('select_where_ops'):
                if not wf_names:
                    continue
                wf     = [f for f in fields if f['name'] in wf_names] or \
                         [{'name': n, 'sql_type': 'nvarchar(MAX)'} for n in wf_names]
                params = ', '.join(
                    f'{self._snake(f["name"])}: {self._py_type(f["sql_type"])}'
                    for f in wf
                )
                fn   = 'select_where_' + '_'.join(self._snake(n) for n in wf_names)
                body = self._body_select(spn(3, 'Select', wf_names),
                                         table, fields, wf)
                methods.append(
                    self._div(3, 'Select Where (' + ', '.join(wf_names) + ')') + '\n' +
                    self._method(fn, params, f'List[{table}Model]', body))

        # Op 4 — Insert
        if ops.get(4):
            body = self._body_nonquery(spn(4, 'Insert'), fields, from_model=True)
            methods.append(
                self._div(4, 'Insert') + '\n' +
                self._method('insert', f'modelo: {table}Model', 'int', body))

        # Op 5 — Update
        if ops.get(5):
            for wf_names in resolve('update_ops'):
                if not wf_names:
                    continue
                fn   = 'update_' + '_'.join(self._snake(n) for n in wf_names)
                body = self._body_nonquery(spn(5, 'Update', wf_names),
                                           fields, from_model=True)
                methods.append(
                    self._div(5, 'Update (' + ', '.join(wf_names) + ')') + '\n' +
                    self._method(fn, f'modelo: {table}Model', 'int', body))

        # Op 6 — DeleteAll
        if ops.get(6):
            body = self._body_nonquery(spn(6, 'Delete_All'))
            methods.append(
                self._div(6, 'Delete All') + '\n' +
                self._method('delete_all', '', 'int', body))

        # Op 7 — DeleteWhere
        if ops.get(7):
            for wf_names in resolve('delete_where_ops'):
                if not wf_names:
                    continue
                wf     = [f for f in fields if f['name'] in wf_names] or \
                         [{'name': n, 'sql_type': 'nvarchar(MAX)'} for n in wf_names]
                params = ', '.join(
                    f'{self._snake(f["name"])}: {self._py_type(f["sql_type"])}'
                    for f in wf
                )
                fn   = 'delete_where_' + '_'.join(self._snake(n) for n in wf_names)
                body = self._body_nonquery(spn(7, 'Delete', wf_names), wf)
                methods.append(
                    self._div(7, 'Delete Where (' + ', '.join(wf_names) + ')') + '\n' +
                    self._method(fn, params, 'int', body))

        # Op 8 — CountRecords
        if ops.get(8):
            body = self._body_count(spn(8, 'Count_Records'))
            methods.append(
                self._div(8, 'Count Records') + '\n' +
                self._method('count_records', '', 'int', body))

        repo = (
            f'# ── Repositorio ────────────────────────────────────────────\n'
            f'class {table}Repository:\n\n'
            + '\n'.join(methods)
        )

        return header + '\n\n' + model_str + '\n' + repo


PY_KEYWORDS = [
    'import', 'from', 'class', 'def', 'return', 'try', 'except',
    'raise', 'with', 'as', 'if', 'else', 'elif', 'for', 'in',
    'and', 'or', 'not', 'None', 'True', 'False', 'pass', 'self',
    'static',
]
PY_DECORATORS = ['dataclass', 'staticmethod', 'property']
PY_BUILTINS   = [
    'int', 'str', 'bool', 'float', 'bytes', 'list', 'dict',
    'List', 'Optional', 'Decimal', 'datetime', 'date', 'time',
    'Exception', 'pyodbc',
]


# ══════════════════════════════════════════════════════════════
# GENERADOR JSON
# ══════════════════════════════════════════════════════════════
class JSONGenerator:
    """
    Genera un JSON con el esquema completo:
    metadatos, modelo de campos y lista de SPs.
    """
    def generate(self, config: dict) -> str:
        letter = config['letter'].upper()
        table  = f"{letter}_{config['table']}"
        db     = config['database']
        fields = config['fields']
        ops    = config['operations']

        _py = PythonGenerator()
        _js = JavaScriptGenerator()

        def spn(num, key, wf=None):
            n = f'{letter}{num}_{key}_{table}'
            return n + ('_' + '_'.join(wf) if wf else '')

        def resolve(key):
            lst = config.get(key, [])
            return lst if lst else ([[fields[0]['name']]] if fields else [])

        # Modelo enriquecido
        model = [
            {
                'field':   f['name'],
                'sqlType': f['sql_type'],
                'csType':  f['cs_type'],
                'pyType':  _py._py_type(f['sql_type']),
                'jsType':  _js._mssql_type(f['sql_type']),
            }
            for f in fields
        ]

        # SPs simples (sin WHERE extra)
        simple = [
            (1, 'Create_Table',  []),
            (2, 'Select_All',    []),
            (4, 'Insert',       fields),
            (6, 'Delete_All',    []),
            (8, 'Count_Records', []),
        ]
        sps = []
        for num, key, params in simple:
            if ops.get(num):
                sps.append({
                    'name':            spn(num, key),
                    'operation':       key,
                    'operationNumber': num,
                    'parameters': [
                        {'name': f['name'], 'sqlType': f['sql_type']}
                        for f in params
                    ],
                })

        # SPs con WHERE
        where_map = [
            (3, 'Select', 'select_where_ops', False),
            (5, 'Update',      'update_ops',       True),
            (7, 'Delete', 'delete_where_ops', False),
        ]
        for num, key, cfg_key, all_fields in where_map:
            if ops.get(num):
                for wf_names in resolve(cfg_key):
                    if not wf_names:
                        continue
                    wf = [f for f in fields if f['name'] in wf_names]
                    param_src = fields if all_fields else wf
                    sps.append({
                        'name':            spn(num, key, wf_names),
                        'operation':       key,
                        'operationNumber': num,
                        'whereFields':     wf_names,
                        'parameters': [
                            {'name': f['name'], 'sqlType': f['sql_type']}
                            for f in param_src
                        ],
                    })

        sps.sort(key=lambda x: x['operationNumber'])

        payload = {
            'generatedAt':    datetime.now().isoformat(timespec='seconds'),
            'configuration':  {'letter': letter, 'table': table, 'database': db},
            'model':          model,
            'storedProcedures': sps,
        }
        return json_lib.dumps(payload, indent=2, ensure_ascii=False)


# ══════════════════════════════════════════════════════════════
# WIDGETS PERSONALIZADOS
# ══════════════════════════════════════════════════════════════
class ScrollableFrame(tk.Frame):
    """Frame scrollable con scrollbar estilizada"""
    def __init__(self, parent, **kwargs):
        bg = kwargs.pop('bg', C['bg'])
        super().__init__(parent, bg=bg, **kwargs)

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.vsb = ttk.Scrollbar(self, orient='vertical',
                                  command=self.canvas.yview,
                                  style='Purple.Vertical.TScrollbar')
        self.canvas.configure(yscrollcommand=self.vsb.set)

        self.vsb.pack(side='right', fill='y')
        self.canvas.pack(side='left', fill='both', expand=True)

        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor='nw')

        self.inner.bind('<Configure>', self._on_inner)
        self.canvas.bind('<Configure>', self._on_canvas)
        self.canvas.bind('<Enter>',
                         lambda e: self.canvas.bind_all('<MouseWheel>', self._on_wheel))
        self.canvas.bind('<Leave>',
                         lambda e: self.canvas.unbind_all('<MouseWheel>'))

    def _on_inner(self, _):
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))

    def _on_canvas(self, e):
        self.canvas.itemconfig(self._win, width=e.width)

    def _on_wheel(self, e):
        self.canvas.yview_scroll(int(-1 * (e.delta / 120)), 'units')


class WhereOpRow(tk.Frame):
    """Fila para operaciones adicionales WHERE"""
    def __init__(self, parent, remove_cb, **kwargs):
        super().__init__(parent, bg=C['card'], **kwargs)
        self._remove_cb = remove_cb

        tk.Label(self, text='WHERE:', bg=C['card'],
                 fg=C['text2'], font=('Segoe UI', 9)).pack(side='left', padx=(12, 5), pady=6)

        self.entry = tk.Entry(self, bg=C['input'], fg=C['text'],
                              insertbackground=C['primary'],
                              relief='flat', font=('Consolas', 10), width=32)
        self.entry.pack(side='left', padx=4, pady=6, ipady=4)

        tk.Label(self, text='(separar campos por coma)',
                 bg=C['card'], fg=C['text3'],
                 font=('Segoe UI', 8, 'italic')).pack(side='left', padx=6)

        btn = tk.Button(self, text='✕', bg=C['accent'], fg=C['white'],
                        font=('Segoe UI', 9, 'bold'), relief='flat',
                        cursor='hand2', command=self._remove, padx=8, pady=1)
        btn.pack(side='right', padx=10)
        btn.bind('<Enter>', lambda e: btn.configure(bg='#A03060'))
        btn.bind('<Leave>', lambda e: btn.configure(bg=C['accent']))

    def _remove(self):
        self._remove_cb(self)

    def get_fields(self):
        raw = self.entry.get().strip()
        return [f.strip() for f in raw.split(',') if f.strip()] if raw else []


class FieldTypeRow(tk.Frame):
    """Fila campo + tipo SQL + tipo C#"""
    def __init__(self, parent, field_name, even=True, **kwargs):
        bg = C['card'] if even else C['input']
        super().__init__(parent, bg=bg, **kwargs)

        tk.Label(self, text=field_name, bg=bg, fg=C['text'],
                 font=('Consolas', 10), width=22, anchor='w'
                 ).pack(side='left', padx=(16, 10), pady=5)

        self.sql_var = tk.StringVar(value='nvarchar(100)')
        sql_cb = ttk.Combobox(self, textvariable=self.sql_var,
                               values=SQL_TYPES, width=20,
                               state='readonly', style='Dark.TCombobox')
        sql_cb.pack(side='left', padx=6, pady=5)

        self.cs_var = tk.StringVar(value='string')
        cs_cb = ttk.Combobox(self, textvariable=self.cs_var,
                              values=CS_TYPES, width=16,
                              state='readonly', style='Dark.TCombobox')
        cs_cb.pack(side='left', padx=6, pady=5)

    @property
    def data(self):
        return {
            'name':     self.field_name_value,
            'sql_type': self.sql_var.get(),
            'cs_type':  self.cs_var.get(),
        }


# ══════════════════════════════════════════════════════════════
# APLICACIÓN PRINCIPAL
# ══════════════════════════════════════════════════════════════
class CodeGeneratorApp:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title('⚡ Code Generator Pro')
        self.root.geometry('1160x820')
        self.root.minsize(900, 640)
        self.root.configure(bg=C['bg'])

        self._sql_gen    = SQLGenerator()
        self._cs_gen     = CSharpGenerator()
        self._js_gen     = JavaScriptGenerator()
        self._py_gen     = PythonGenerator()
        self._json_gen   = JSONGenerator()
        self._field_rows = []
        self._add_ops    = {3: [], 5: [], 7: []}

        # ── Variables de estado ──
        self.lang_sql    = tk.BooleanVar(value=True)
        self.lang_cs     = tk.BooleanVar(value=False)
        self.lang_py     = tk.BooleanVar(value=False)
        self.lang_js     = tk.BooleanVar(value=False)
        self.op_vars     = {op[0]: tk.BooleanVar(value=True) for op in OPERATIONS}
        self.json_var    = tk.BooleanVar(value=False)
        self.letter_var  = tk.StringVar(value='A')
        self.table_var   = tk.StringVar()
        self.db_var      = tk.StringVar()
        self._status_var = tk.StringVar(value='  ✦  Listo para generar')

        # Live-preview triggers
        self.letter_var.trace_add('write', self._refresh_preview)
        self.table_var.trace_add('write',  self._refresh_preview)
        for v in self.op_vars.values():
            v.trace_add('write', self._refresh_preview)

        self._setup_styles()
        self._build_ui()
        self.root.mainloop()

    # ─────────────────────────────────────────────────────────
    # ESTILOS
    # ─────────────────────────────────────────────────────────
    def _setup_styles(self):
        s = ttk.Style()
        s.theme_use('clam')

        # Scrollbar morada
        s.configure('Purple.Vertical.TScrollbar',
                    background=C['primary'],
                    troughcolor=C['bg2'],
                    bordercolor=C['bg2'],
                    arrowcolor=C['white'],
                    lightcolor=C['primary'],
                    darkcolor=C['secondary'],
                    gripcount=0, relief='flat')
        s.map('Purple.Vertical.TScrollbar',
              background=[('active', C['secondary']), ('pressed', C['accent'])])

        s.configure('Purple.Horizontal.TScrollbar',
                    background=C['primary'],
                    troughcolor=C['bg2'],
                    bordercolor=C['bg2'],
                    arrowcolor=C['white'],
                    lightcolor=C['primary'],
                    darkcolor=C['secondary'],
                    gripcount=0, relief='flat')
        s.map('Purple.Horizontal.TScrollbar',
              background=[('active', C['secondary']), ('pressed', C['accent'])])

        # Combobox oscuro
        s.configure('Dark.TCombobox',
                    fieldbackground=C['input'],
                    background=C['input'],
                    foreground=C['text'],
                    arrowcolor=C['primary'],
                    bordercolor=C['border'],
                    lightcolor=C['border'],
                    darkcolor=C['border'],
                    selectbackground=C['primary'])
        s.map('Dark.TCombobox',
              fieldbackground=[('readonly', C['input'])],
              foreground=[('readonly', C['text'])],
              selectbackground=[('readonly', C['primary'])])

        # Notebook
        s.configure('TNotebook',
                    background=C['bg'],
                    borderwidth=0,
                    tabmargins=[2, 2, 0, 0])
        s.configure('TNotebook.Tab',
                    background=C['card'],
                    foreground=C['text2'],
                    padding=[14, 6],
                    font=('Segoe UI', 10))
        s.map('TNotebook.Tab',
              background=[('selected', C['primary']), ('active', C['bg2'])],
              foreground=[('selected', C['white']), ('active', C['text'])])

    # ─────────────────────────────────────────────────────────
    # CONSTRUCCIÓN DE UI
    # ─────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()

        self._scroll = ScrollableFrame(self.root, bg=C['bg'])
        self._scroll.pack(fill='both', expand=True)

        p = self._scroll.inner

        self._build_sec_languages(p)
        self._build_sec_config(p)
        self._build_sec_operations(p)
        self._build_sec_additional(p)
        self._build_sec_fields_input(p)
        self._field_types_container = tk.Frame(p, bg=C['bg'])
        self._field_types_container.pack(fill='x', padx=20, pady=(6, 4))
        self._build_sec_output_options(p)
        self._build_sec_preview(p)
        self._build_generate_button(p)
        self._build_output_area(p)

        # ── Barra de estado (fija en el root, fuera del scroll) ──
        self._build_status_bar()

    # ── Header ───────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Canvas(self.root, height=68, bg=C['bg2'], highlightthickness=0)
        hdr.pack(fill='x')

        hdr.create_text(24, 28, anchor='w',
                        text='⚡ Code Generator Pro',
                        fill=C['primary'],
                        font=('Segoe UI', 20, 'bold'))
        hdr.create_text(26, 52, anchor='w',
                        text='SQL Server  •  C#  •  Python  •  JavaScript',
                        fill=C['text2'],
                        font=('Segoe UI', 9))

        # Línea degradada simulada
        bar = tk.Canvas(self.root, height=3, bg=C['bg'], highlightthickness=0)
        bar.pack(fill='x')
        bar.bind('<Configure>', lambda e: self._draw_gradient_bar(bar, e.width))

    def _draw_gradient_bar(self, canvas, width):
        canvas.delete('all')
        steps = max(1, width)
        colors = ['#9D59C5', '#B059BE', '#C559B6', '#C559A0', '#C55981']
        seg = width // len(colors)
        for i, col in enumerate(colors):
            canvas.create_rectangle(i * seg, 0, (i + 1) * seg + 2, 3,
                                    fill=col, outline='')

    # ── Barra de estado ──────────────────────────────────────
    def _build_status_bar(self):
        bar = tk.Frame(self.root, bg=C['bg2'], height=28)
        bar.pack(side='bottom', fill='x')
        bar.pack_propagate(False)

        # Línea separadora arriba
        tk.Frame(bar, bg=C['border'], height=1).pack(fill='x')

        inner = tk.Frame(bar, bg=C['bg2'])
        inner.pack(fill='x', padx=10)

        self._status_lbl = tk.Label(
            inner, textvariable=self._status_var,
            bg=C['bg2'], fg=C['text2'],
            font=('Segoe UI', 9))
        self._status_lbl.pack(side='left', pady=4)

        tk.Label(inner, text=f'Code Generator Pro  v1.0',
                 bg=C['bg2'], fg=C['text3'],
                 font=('Segoe UI', 8)).pack(side='right', pady=4)

    def _set_status(self, msg: str, color: str = None):
        self._status_var.set(f'  ✦  {msg}')
        self._status_lbl.configure(fg=color or C['text2'])
        self.root.update_idletasks()

    # ── Sección preview de SPs ────────────────────────────────
    def _build_sec_preview(self, parent):
        outer = tk.Frame(parent, bg=C['bg'])
        outer.pack(fill='x', padx=20, pady=(10, 4))

        tb = tk.Frame(outer, bg=C['accent'], height=30)
        tb.pack(fill='x')
        tb.pack_propagate(False)
        tk.Label(tb, text='  ⚡  Vista Previa — Nombres de Stored Procedures',
                 bg=C['accent'], fg=C['white'],
                 font=('Segoe UI', 10, 'bold')).pack(side='left', padx=8)

        content = tk.Frame(outer, bg=C['card'], pady=6)
        content.pack(fill='x')

        self._preview_text = tk.Text(
            content, bg=C['card'], fg=C['text2'],
            font=('Consolas', 9), relief='flat',
            height=4, state='disabled',
            wrap='none',
            insertbackground=C['primary'])
        self._preview_text.pack(fill='x', padx=14, pady=4)
        self._preview_text.tag_configure('sp', foreground=C['primary'])
        self._preview_text.tag_configure('num', foreground=C['accent'])

    def _refresh_preview(self, *_):
        letter = (self.letter_var.get().strip() or 'A').upper()
        table  = self.table_var.get().strip()  or '?Tabla'

        lines = []
        for num, key, label, _ in OPERATIONS:
            if self.op_vars[num].get():
                lines.append(f'  {letter}{num}  →  {letter}{num}_{key}_{table}')

        self._preview_text.configure(state='normal')
        self._preview_text.delete('1.0', 'end')
        needed_h = max(2, min(len(lines) + 1, 10))
        self._preview_text.configure(height=needed_h)

        for line in lines:
            parts = line.split('→')
            self._preview_text.insert('end', parts[0])
            self._preview_text.tag_add('num', f'end-{len(parts[0])+1}c', 'end')
            self._preview_text.insert('end', '→')
            self._preview_text.insert('end', parts[1] + '\n')
            # colorear nombre SP
            idx = self._preview_text.index('end-2l linestart')
            end = self._preview_text.index('end-2l lineend')
            self._preview_text.tag_add('sp', idx + '+5c', end)

        self._preview_text.configure(state='disabled')

    # ── Helper: section frame ─────────────────────────────────
    def _section(self, parent, title, color=None):
        color = color or C['primary']
        outer = tk.Frame(parent, bg=C['bg'])
        outer.pack(fill='x', padx=20, pady=(10, 4))

        title_bar = tk.Frame(outer, bg=color, height=30)
        title_bar.pack(fill='x')
        title_bar.pack_propagate(False)
        tk.Label(title_bar, text=f'  {title}',
                 bg=color, fg=C['white'],
                 font=('Segoe UI', 10, 'bold')).pack(side='left', padx=8)

        content = tk.Frame(outer, bg=C['card'], pady=8)
        content.pack(fill='x')
        return content

    # ── Helper: botón ─────────────────────────────────────────
    def _btn(self, parent, text, command, color=None, **kw):
        color = color or C['primary']
        b = tk.Button(parent, text=text, command=command,
                      bg=color, fg=C['white'],
                      font=('Segoe UI', 10, 'bold'),
                      relief='flat', cursor='hand2',
                      padx=14, pady=5, **kw)
        b.bind('<Enter>', lambda e, c=color: b.configure(bg=self._lighten(c)))
        b.bind('<Leave>', lambda e, c=color: b.configure(bg=c))
        return b

    def _lighten(self, hex_color):
        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        r = min(255, r + 30)
        g = min(255, g + 30)
        b = min(255, b + 30)
        return f'#{r:02x}{g:02x}{b:02x}'

    # ── Sección 1: Lenguajes ──────────────────────────────────
    def _build_sec_languages(self, parent):
        f = self._section(parent, '1.  Lenguajes de Salida')
        row = tk.Frame(f, bg=C['card'])
        row.pack(fill='x', padx=14)

        langs = [
            ('🗄  SQL Server', self.lang_sql,  C['primary']),
            ('⚙  C#',          self.lang_cs,   C['secondary']),
            ('🐍  Python',     self.lang_py,   C['accent']),
            ('🌐  JavaScript', self.lang_js,   '#F7DF1E'),
        ]
        for label, var, color in langs:
            cb = tk.Checkbutton(row, text=label, variable=var,
                                bg=C['card'], fg=color,
                                selectcolor=C['input'],
                                activebackground=C['card'],
                                activeforeground=color,
                                font=('Segoe UI', 11, 'bold'),
                                cursor='hand2')
            cb.pack(side='left', padx=22, pady=8)

    # ── Sección 2: Configuración ──────────────────────────────
    def _build_sec_config(self, parent):
        f = self._section(parent, '2.  Configuración General')
        row = tk.Frame(f, bg=C['card'])
        row.pack(fill='x', padx=14, pady=4)

        def labeled_entry(parent, label, var, width, is_letter=False):
            tk.Label(parent, text=label, bg=C['card'],
                     fg=C['text2'], font=('Segoe UI', 10)).pack(side='left', padx=(0, 5))
            e = tk.Entry(parent, textvariable=var, width=width,
                         bg=C['input'], fg=C['primary'] if is_letter else C['text'],
                         font=('Segoe UI', 12 if is_letter else 10,
                               'bold' if is_letter else 'normal'),
                         relief='flat', insertbackground=C['primary'],
                         justify='center' if is_letter else 'left')
            e.pack(side='left', padx=(0, 28), ipady=5)
            return e

        labeled_entry(row, 'Nomenclatura (Letra):', self.letter_var, 4, True)
        labeled_entry(row, 'Nombre de la Tabla:',   self.table_var,  26)
        labeled_entry(row, 'Base de Datos:',         self.db_var,     26)

    # ── Sección 3: Operaciones CRUD ───────────────────────────
    def _build_sec_operations(self, parent):
        f = self._section(parent, '3.  Operaciones CRUD', C['secondary'])
        grid = tk.Frame(f, bg=C['card'])
        grid.pack(fill='x', padx=14)

        for i, (num, key, label, has_where) in enumerate(OPERATIONS):
            row, col = divmod(i, 4)
            color = C['secondary'] if has_where else C['text']
            cb = tk.Checkbutton(grid, text=f'{num}. {label}',
                                variable=self.op_vars[num],
                                bg=C['card'], fg=color,
                                selectcolor=C['input'],
                                activebackground=C['card'],
                                activeforeground=color,
                                font=('Segoe UI', 10),
                                cursor='hand2')
            cb.grid(row=row, column=col, padx=12, pady=5, sticky='w')

    # ── Sección 4: Operaciones adicionales WHERE ──────────────
    def _build_sec_additional(self, parent):
        f = self._section(parent, '4.  Operaciones Adicionales (WHERE)', C['accent'])

        groups = [
            (3, '  Select * / Where  —  variantes adicionales'),
            (5, '  Update            —  variantes adicionales'),
            (7, '  Delete / Where   —  variantes adicionales'),
        ]
        for op_num, label in groups:
            self._additional_group(f, op_num, label)

    def _additional_group(self, parent, op_num, label):
        g = tk.Frame(parent, bg=C['card'])
        g.pack(fill='x', padx=14, pady=(4, 2))

        hdr = tk.Frame(g, bg=C['card'])
        hdr.pack(fill='x')
        tk.Label(hdr, text=label, bg=C['card'],
                 fg=C['secondary'], font=('Segoe UI', 10, 'bold')).pack(side='left')

        self._btn(hdr, '＋ Agregar',
                  lambda n=op_num: self._add_where_row(n),
                  color=C['primary']).pack(side='left', padx=10, pady=2)

        container = tk.Frame(g, bg=C['card'])
        container.pack(fill='x')
        setattr(self, f'_op_cont_{op_num}', container)

    def _add_where_row(self, op_num):
        cont = getattr(self, f'_op_cont_{op_num}')
        row = WhereOpRow(cont,
                         remove_cb=lambda r, n=op_num: self._rm_where_row(r, n))
        row.pack(fill='x', pady=2)
        self._add_ops[op_num].append(row)

    def _rm_where_row(self, row, op_num):
        if row in self._add_ops[op_num]:
            self._add_ops[op_num].remove(row)
        row.destroy()

    # ── Sección 5: Campos ─────────────────────────────────────
    def _build_sec_fields_input(self, parent):
        f = self._section(parent, '5.  Campos de la Tabla', C['primary'])

        tk.Label(f, text='Ingrese los nombres de los campos (uno por línea):',
                 bg=C['card'], fg=C['text2'],
                 font=('Segoe UI', 10)).pack(anchor='w', padx=14, pady=(4, 3))

        border = tk.Frame(f, bg=C['border'], padx=1, pady=1)
        border.pack(fill='x', padx=14, pady=(0, 6))

        self._fields_text = tk.Text(border, bg=C['input'], fg=C['text'],
                                    font=('Consolas', 11), relief='flat',
                                    insertbackground=C['primary'],
                                    selectbackground=C['primary'],
                                    selectforeground=C['white'],
                                    height=5, wrap='word')
        self._fields_text.pack(fill='x')
        self._fields_text.bind('<KeyRelease>', self._auto_resize)

        btn_row = tk.Frame(f, bg=C['card'])
        btn_row.pack(fill='x', padx=14, pady=4)
        self._btn(btn_row, '⟳   Cargar Campos', self._load_fields).pack(side='left')
        tk.Label(btn_row,
                 text='↑  Los tipos de datos se activarán debajo',
                 bg=C['card'], fg=C['text3'],
                 font=('Segoe UI', 8, 'italic')).pack(side='left', padx=14)

    def _auto_resize(self, _=None):
        lines = int(self._fields_text.index('end-1c').split('.')[0])
        self._fields_text.configure(height=max(4, min(lines + 1, 16)))

    # ── Cargar campos → tabla de tipos ────────────────────────
    def _load_fields(self):
        raw = self._fields_text.get('1.0', 'end').strip()
        if not raw:
            messagebox.showwarning('Sin campos', 'Ingrese al menos un campo.')
            return

        fields = [x.strip() for x in raw.splitlines() if x.strip()]

        for w in self._field_types_container.winfo_children():
            w.destroy()
        self._field_rows.clear()

        # Title bar
        tb = tk.Frame(self._field_types_container, bg=C['secondary'], height=30)
        tb.pack(fill='x')
        tb.pack_propagate(False)
        tk.Label(tb, text='  6.  Tipos de Datos por Campo',
                 bg=C['secondary'], fg=C['white'],
                 font=('Segoe UI', 10, 'bold')).pack(side='left', padx=8)

        content = tk.Frame(self._field_types_container, bg=C['card'], pady=6)
        content.pack(fill='x')

        # Encabezado
        hdr = tk.Frame(content, bg=C['border'])
        hdr.pack(fill='x', padx=14, pady=(4, 1))
        for txt, w in [('Campo', 22), ('Tipo SQL Server', 22), ('Tipo C#', 18)]:
            tk.Label(hdr, text=txt, bg=C['border'], fg=C['primary'],
                     font=('Segoe UI', 10, 'bold'),
                     width=w, anchor='w').pack(side='left', padx=8, pady=5)

        # Filas
        for i, name in enumerate(fields):
            bg = C['card'] if i % 2 == 0 else C['input']
            row_f = tk.Frame(content, bg=bg)
            row_f.pack(fill='x', padx=14, pady=1)

            tk.Label(row_f, text=name, bg=bg, fg=C['text'],
                     font=('Consolas', 10), width=22, anchor='w'
                     ).pack(side='left', padx=(14, 8), pady=5)

            sql_v = tk.StringVar(value='nvarchar(100)')
            ttk.Combobox(row_f, textvariable=sql_v, values=SQL_TYPES,
                         width=22, state='readonly',
                         style='Dark.TCombobox').pack(side='left', padx=6, pady=5)

            cs_v = tk.StringVar(value='string')
            ttk.Combobox(row_f, textvariable=cs_v, values=CS_TYPES,
                         width=18, state='readonly',
                         style='Dark.TCombobox').pack(side='left', padx=6, pady=5)

            self._field_rows.append((name, sql_v, cs_v))

    # ── Sección 7: Opciones salida ────────────────────────────
    def _build_sec_output_options(self, parent):
        f = self._section(parent, '7.  Opciones de Salida', C['accent'])
        row = tk.Frame(f, bg=C['card'])
        row.pack(fill='x', padx=14)
        tk.Checkbutton(row, text='📦  También exportar en JSON',
                       variable=self.json_var,
                       bg=C['card'], fg=C['success'],
                       selectcolor=C['input'],
                       activebackground=C['card'],
                       font=('Segoe UI', 10), cursor='hand2'
                       ).pack(side='left', padx=6, pady=8)

    # ── Botón Generar ─────────────────────────────────────────
    def _build_generate_button(self, parent):
        bar = tk.Frame(parent, bg=C['bg'])
        bar.pack(fill='x', padx=20, pady=14)

        self._btn(bar, '  ⚡  GENERAR CÓDIGO  ',
                  self._generate, C['primary']).pack(side='left', ipady=4)
        self._btn(bar, '  💾  Guardar Archivos  ',
                  self._save_files, C['accent']).pack(side='left', padx=12, ipady=4)
        self._btn(bar, '  🗑  Limpiar Todo  ',
                  self._clear_all, C['border']).pack(side='left', ipady=4)

    # ── Área de resultados ────────────────────────────────────
    def _build_output_area(self, parent):
        outer = tk.Frame(parent, bg=C['bg'])
        outer.pack(fill='x', padx=20, pady=(4, 50))

        tb = tk.Frame(outer, bg=C['primary'], height=30)
        tb.pack(fill='x')
        tb.pack_propagate(False)
        tk.Label(tb, text='  Resultado — Código Generado',
                 bg=C['primary'], fg=C['white'],
                 font=('Segoe UI', 10, 'bold')).pack(side='left', padx=8)

        self._nb = ttk.Notebook(outer)
        self._nb.pack(fill='both', padx=0, pady=0)

        self._out = {}
        tabs = [
            ('sql', '🗄  SQL',        'SQL Server Stored Procedures'),
            ('cs',  '⚙  C#',         'C# ADO.NET Repository'),
            ('py',  '🐍  Python',     'Python pyodbc Repository'),
            ('js',  '🌐  JavaScript', 'Node.js ESM Repository'),
            ('json','📦  JSON',        'JSON Schema / Metadata'),
        ]
        for key, label, tooltip in tabs:
            frame = tk.Frame(self._nb, bg=C['input'])
            self._nb.add(frame, text=f'  {label}  ')

            # Barra de herramientas del tab
            tab_bar = tk.Frame(frame, bg=C['card'], height=28)
            tab_bar.pack(fill='x')
            tab_bar.pack_propagate(False)

            tk.Label(tab_bar, text=f'  {tooltip}',
                     bg=C['card'], fg=C['text3'],
                     font=('Segoe UI', 8, 'italic')).pack(side='left', padx=6)

            # Botón copiar
            copy_btn = tk.Button(
                tab_bar, text='📋 Copiar',
                bg=C['card'], fg=C['text2'],
                font=('Segoe UI', 8), relief='flat',
                cursor='hand2',
                command=lambda k=key: self._copy_tab(k),
                padx=8, pady=1)
            copy_btn.pack(side='right', padx=6, pady=3)
            copy_btn.bind('<Enter>', lambda e, b=copy_btn: b.configure(bg=C['primary'], fg=C['white']))
            copy_btn.bind('<Leave>', lambda e, b=copy_btn: b.configure(bg=C['card'],    fg=C['text2']))

            # Contador de líneas
            self.__dict__[f'_lines_{key}'] = tk.StringVar(value='')
            tk.Label(tab_bar, textvariable=self.__dict__[f'_lines_{key}'],
                     bg=C['card'], fg=C['text3'],
                     font=('Segoe UI', 8)).pack(side='right', padx=4)

            txt = tk.Text(frame, bg=C['input'], fg=C['text'],
                          font=('Consolas', 10), relief='flat',
                          insertbackground=C['primary'],
                          selectbackground=C['primary'],
                          selectforeground=C['white'],
                          height=22, wrap='none',
                          state='disabled')

            vsb = ttk.Scrollbar(frame, orient='vertical', command=txt.yview,
                                style='Purple.Vertical.TScrollbar')
            hsb = ttk.Scrollbar(frame, orient='horizontal', command=txt.xview,
                                style='Purple.Horizontal.TScrollbar')
            txt.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

            hsb.pack(side='bottom', fill='x')
            vsb.pack(side='right',  fill='y')
            txt.pack(fill='both', expand=True)

            self._out[key] = txt

    # ─────────────────────────────────────────────────────────
    # LÓGICA
    # ─────────────────────────────────────────────────────────
    def _get_fields(self):
        return [
            {'name': name, 'sql_type': sv.get(), 'cs_type': cv.get()}
            for name, sv, cv in self._field_rows
        ]

    def _get_config(self):
        fields = self._get_fields()

        if not fields:
            raw = self._fields_text.get('1.0', 'end').strip()
            fields = [{'name': x.strip(), 'sql_type': 'nvarchar(100)', 'cs_type': 'string'}
                      for x in raw.splitlines() if x.strip()]

        def _collect(op_num):
            rows = []
            for r in self._add_ops.get(op_num, []):
                wf = r.get_fields()
                if wf:
                    rows.append(wf)
            return rows

        sw_ops = _collect(3)
        up_ops = _collect(5)
        dw_ops = _collect(7)

        # Defaults si no hay adicionales
        if not sw_ops and fields and self.op_vars[3].get():
            sw_ops = [[fields[0]['name']]]
        if not up_ops and fields and self.op_vars[5].get():
            up_ops = [[fields[0]['name']]]
        if not dw_ops and fields and self.op_vars[7].get():
            dw_ops = [[fields[0]['name']]]

        return {
            'letter':          self.letter_var.get().strip() or 'A',
            'table':           self.table_var.get().strip()  or 'Tabla',
            'database':        self.db_var.get().strip()     or 'Database',
            'fields':          fields,
            'operations':      {op[0]: self.op_vars[op[0]].get() for op in OPERATIONS},
            'select_where_ops': sw_ops,
            'update_ops':       up_ops,
            'delete_where_ops': dw_ops,
            'generate_json':    self.json_var.get(),
        }

    def _generate(self):
        cfg = self._get_config()
        if not cfg['fields']:
            messagebox.showwarning('Sin campos',
                                   'Ingrese y cargue los campos antes de generar.')
            return

        self._set_status('Generando código...', C['warning'])

        # Limpiar todos los tabs
        for txt in self._out.values():
            txt.configure(state='normal')
            txt.delete('1.0', 'end')

        langs_activos = []

        # SQL
        if self.lang_sql.get():
            code = self._sql_gen.generate(cfg)
            self._out['sql'].insert('1.0', code)
            self._highlight_sql(self._out['sql'])
            self._update_line_count('sql')
            langs_activos.append('SQL')

        # C#
        if self.lang_cs.get():
            code = self._cs_gen.generate(cfg)
            self._out['cs'].insert('1.0', code)
            self._highlight_cs(self._out['cs'])
            self._update_line_count('cs')
            langs_activos.append('C#')

        # JavaScript
        if self.lang_js.get():
            code = self._js_gen.generate(cfg)
            self._out['js'].insert('1.0', code)
            self._highlight_js(self._out['js'])
            self._update_line_count('js')
            langs_activos.append('JavaScript')

        # Python
        if self.lang_py.get():
            code = self._py_gen.generate(cfg)
            self._out['py'].insert('1.0', code)
            self._highlight_py(self._out['py'])
            self._update_line_count('py')
            langs_activos.append('Python')

        # JSON (siempre que esté marcado, independiente de lenguaje)
        if self.json_var.get():
            code = self._json_gen.generate(cfg)
            self._out['json'].insert('1.0', code)
            self._highlight_json(self._out['json'])
            self._update_line_count('json')
            langs_activos.append('JSON')

        # Readonly
        for txt in self._out.values():
            txt.configure(state='disabled')

        ops_count = sum(1 for v in self.op_vars.values() if v.get())
        resumen   = ' · '.join(langs_activos) or 'Ningún lenguaje seleccionado'
        self._set_status(
            f'Generado  —  {ops_count} operaciones  |  {resumen}',
            C['success'])

    def _update_line_count(self, key: str):
        txt   = self._out[key]
        lines = int(txt.index('end-1c').split('.')[0])
        var   = self.__dict__.get(f'_lines_{key}')
        if var:
            var.set(f'{lines} líneas  ')

    def _copy_tab(self, key: str):
        content = self._out[key].get('1.0', 'end').strip()
        if not content:
            self._set_status('Tab vacío — genera el código primero', C['warning'])
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self._set_status(f'Copiado al portapapeles  [{key.upper()}]', C['success'])

    def _clear_all(self):
        if not messagebox.askyesno('Limpiar todo',
                                   '¿Deseas limpiar todos los campos y resultados?'):
            return
        # Campos
        self._fields_text.delete('1.0', 'end')
        self.table_var.set('')
        self.db_var.set('')
        self.letter_var.set('A')
        # Tipos de datos
        for w in self._field_types_container.winfo_children():
            w.destroy()
        self._field_rows.clear()
        # Operaciones adicionales
        for op_num in (3, 5, 7):
            for row in list(self._add_ops[op_num]):
                row.destroy()
            self._add_ops[op_num].clear()
        # Output
        for txt in self._out.values():
            txt.configure(state='normal')
            txt.delete('1.0', 'end')
            txt.configure(state='disabled')
        for key in self._out:
            var = self.__dict__.get(f'_lines_{key}')
            if var:
                var.set('')
        self._set_status('Formulario limpiado', C['text2'])

    def _highlight_json(self, widget):
        widget.configure(state='normal')
        widget.tag_configure('jk',  foreground='#9CDCFE')   # key  azul claro
        widget.tag_configure('jv',  foreground='#CE9178')   # string value naranja
        widget.tag_configure('jn',  foreground=C['number']) # número
        widget.tag_configure('jb',  foreground='#569CD6')   # bool/null
        count = tk.IntVar()

        # Keys "..." :
        start = '1.0'
        while True:
            idx = widget.search(r'"[^"]+"\s*:', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            # Solo colorear la key (sin los dos puntos)
            key_end = widget.search(':', idx, stopindex='end')
            if key_end:
                widget.tag_add('jk', idx, key_end)
            start = f'{idx}+{count.get()}c'

        # String values
        start = '1.0'
        while True:
            idx = widget.search(r':\s*"[^"]*"', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            # Buscar la apertura de la string después del :
            q_start = widget.search('"', idx, stopindex='end')
            q_end   = widget.search('"', f'{q_start}+1c', stopindex='end')
            if q_start and q_end:
                widget.tag_add('jv', q_start, f'{q_end}+1c')
            start = f'{idx}+{count.get()}c'

        # Números
        start = '1.0'
        while True:
            idx = widget.search(r':\s*-?\d+(\.\d+)?', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            n_start = widget.search(r'\d', idx, stopindex='end', regexp=True)
            if n_start:
                widget.tag_add('jn', n_start, f'{idx}+{count.get()}c')
            start = f'{idx}+{count.get()}c'

        # Booleans / null
        for kw in ('true', 'false', 'null'):
            start = '1.0'
            while True:
                idx = widget.search(r'\b' + kw + r'\b', start,
                                    stopindex='end', regexp=True, count=count)
                if not idx or count.get() == 0:
                    break
                widget.tag_add('jb', idx, f'{idx}+{count.get()}c')
                start = f'{idx}+{count.get()}c'

        widget.configure(state='disabled')

    def _highlight_sql(self, widget):
        widget.configure(state='normal')

        widget.tag_configure('kw',    foreground=C['kw'])
        widget.tag_configure('param', foreground=C['param'])
        widget.tag_configure('cmt',   foreground=C['cmt'])
        widget.tag_configure('str_c', foreground=C['str_color'])
        widget.tag_configure('num',   foreground=C['number'])

        count = tk.IntVar()

        # Keywords
        for kw in SQL_KEYWORDS:
            start = '1.0'
            while True:
                idx = widget.search(r'\b' + kw + r'\b', start,
                                    stopindex='end', regexp=True,
                                    nocase=True, count=count)
                if not idx or count.get() == 0:
                    break
                end = f'{idx}+{count.get()}c'
                widget.tag_add('kw', idx, end)
                start = end

        # @params
        start = '1.0'
        while True:
            idx = widget.search(r'@\w+', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('param', idx, end)
            start = end

        # Comentarios --
        start = '1.0'
        while True:
            idx = widget.search(r'--[^\n]*', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('cmt', idx, end)
            start = end

        widget.configure(state='disabled')

    def _highlight_cs(self, widget):
        widget.configure(state='normal')

        widget.tag_configure('cs_kw',    foreground='#569CD6')   # azul VS
        widget.tag_configure('cs_type',  foreground='#4EC9B0')   # teal
        widget.tag_configure('cs_str',   foreground='#CE9178')   # naranja
        widget.tag_configure('cs_cmt',   foreground=C['cmt'])
        widget.tag_configure('cs_num',   foreground=C['number'])
        widget.tag_configure('cs_param', foreground=C['param'])

        count = tk.IntVar()

        kw_primary = [
            'public', 'static', 'return', 'new', 'using', 'try',
            'catch', 'throw', 'class', 'while', 'if', 'else',
            'namespace', 'var', 'null', 'true', 'false', 'void',
        ]
        kw_types = [
            'int', 'string', 'bool', 'decimal', 'double', 'float',
            'long', 'byte', 'char', 'List', 'DateTime', 'Guid',
            'SqlConnection', 'SqlCommand', 'SqlDataReader',
            'CommandType', 'Convert', 'Exception', 'DBNull',
        ]

        def tag_all(patterns, tag):
            for kw in patterns:
                start = '1.0'
                while True:
                    idx = widget.search(r'\b' + kw + r'\b', start,
                                        stopindex='end', regexp=True,
                                        nocase=False, count=count)
                    if not idx or count.get() == 0:
                        break
                    end = f'{idx}+{count.get()}c'
                    widget.tag_add(tag, idx, end)
                    start = end

        tag_all(kw_primary, 'cs_kw')
        tag_all(kw_types,   'cs_type')

        # Strings "..."
        start = '1.0'
        while True:
            idx = widget.search(r'"[^"]*"', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('cs_str', idx, end)
            start = end

        # Comentarios //
        start = '1.0'
        while True:
            idx = widget.search(r'//[^\n]*', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('cs_cmt', idx, end)
            start = end

        widget.configure(state='disabled')

    def _highlight_js(self, widget):
        widget.configure(state='normal')

        widget.tag_configure('js_kw',    foreground='#C586C0')   # morado VS Code
        widget.tag_configure('js_api',   foreground='#DCDCAA')   # amarillo func
        widget.tag_configure('js_str',   foreground='#CE9178')   # naranja string
        widget.tag_configure('js_tpl',   foreground='#CE9178')   # template literal
        widget.tag_configure('js_cmt',   foreground=C['cmt'])
        widget.tag_configure('js_num',   foreground=C['number'])
        widget.tag_configure('js_type',  foreground='#4EC9B0')   # teal (sql.*)

        count = tk.IntVar()

        def tag_kw(words, tag, nocase=False):
            for kw in words:
                start = '1.0'
                while True:
                    idx = widget.search(r'\b' + kw + r'\b', start,
                                        stopindex='end', regexp=True,
                                        nocase=nocase, count=count)
                    if not idx or count.get() == 0:
                        break
                    end = f'{idx}+{count.get()}c'
                    widget.tag_add(tag, idx, end)
                    start = end

        tag_kw(JS_KEYWORDS_PRIMARY, 'js_kw')
        tag_kw(JS_KEYWORDS_API,     'js_api')

        # sql.* types → teal
        start = '1.0'
        while True:
            idx = widget.search(r'sql\.\w+', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('js_type', idx, end)
            start = end

        # Strings '...' y "..."
        for pattern in [r"'[^']*'", r'"[^"]*"']:
            start = '1.0'
            while True:
                idx = widget.search(pattern, start, stopindex='end',
                                    regexp=True, count=count)
                if not idx or count.get() == 0:
                    break
                end = f'{idx}+{count.get()}c'
                widget.tag_add('js_str', idx, end)
                start = end

        # Template literals `...`
        start = '1.0'
        while True:
            idx = widget.search(r'`[^`]*`', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('js_tpl', idx, end)
            start = end

        # Comentarios //
        start = '1.0'
        while True:
            idx = widget.search(r'//[^\n]*', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('js_cmt', idx, end)
            start = end

        widget.configure(state='disabled')

    def _highlight_py(self, widget):
        widget.configure(state='normal')

        widget.tag_configure('py_kw',   foreground='#CC99CD')   # morado pastel
        widget.tag_configure('py_dec',  foreground='#DCDCAA')   # amarillo decorador
        widget.tag_configure('py_type', foreground='#4EC9B0')   # teal (tipos)
        widget.tag_configure('py_str',  foreground='#CE9178')   # naranja string
        widget.tag_configure('py_cmt',  foreground=C['cmt'])
        widget.tag_configure('py_self', foreground=C['param'])  # self / cls

        count = tk.IntVar()

        def tag_kw(words, tag):
            for kw in words:
                start = '1.0'
                while True:
                    idx = widget.search(r'\b' + kw + r'\b', start,
                                        stopindex='end', regexp=True,
                                        nocase=False, count=count)
                    if not idx or count.get() == 0:
                        break
                    end = f'{idx}+{count.get()}c'
                    widget.tag_add(tag, idx, end)
                    start = end

        tag_kw(PY_KEYWORDS,   'py_kw')
        tag_kw(PY_BUILTINS,   'py_type')

        # Decoradores @...
        start = '1.0'
        while True:
            idx = widget.search(r'@\w+', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('py_dec', idx, end)
            start = end

        # Strings triple y simple
        for pattern in [r'"""[\s\S]*?"""', r"'''[\s\S]*?'''",
                        r'"[^"\n]*"', r"'[^'\n]*'"]:
            start = '1.0'
            while True:
                idx = widget.search(pattern, start, stopindex='end',
                                    regexp=True, count=count)
                if not idx or count.get() == 0:
                    break
                end = f'{idx}+{count.get()}c'
                widget.tag_add('py_str', idx, end)
                start = end

        # Comentarios #
        start = '1.0'
        while True:
            idx = widget.search(r'#[^\n]*', start, stopindex='end',
                                regexp=True, count=count)
            if not idx or count.get() == 0:
                break
            end = f'{idx}+{count.get()}c'
            widget.tag_add('py_cmt', idx, end)
            start = end

        widget.configure(state='disabled')

    def _save_files(self):
        cfg   = self._get_config()
        table = cfg['table']

        has_content = any(
            self._out[k].get('1.0', 'end').strip() for k in self._out)
        if not has_content:
            messagebox.showwarning('Sin contenido',
                                   'Primero genere el código con ⚡ GENERAR CÓDIGO.')
            return

        folder = filedialog.askdirectory(title='Seleccionar carpeta de destino')
        if not folder:
            return

        self._set_status('Guardando archivos...', C['warning'])
        saved = []

        map_keys = [
            ('sql',  self.lang_sql,  f'{table}_StoredProcedures.sql'),
            ('cs',   self.lang_cs,   f'{table}_Repository.cs'),
            ('py',   self.lang_py,   f'{table}_repository.py'),
            ('js',   self.lang_js,   f'{table}_repository.mjs'),
            ('json', self.json_var,  f'{table}_schema.json'),
        ]

        for key, var, filename in map_keys:
            if var.get():
                content = self._out[key].get('1.0', 'end').strip()
                if content:
                    path = os.path.join(folder, filename)
                    with open(path, 'w', encoding='utf-8') as fh:
                        fh.write(content)
                    saved.append(f'  ✓  {filename}')

        if saved:
            self._set_status(f'Guardado en {folder}', C['success'])
            messagebox.showinfo('💾 Guardado',
                                'Archivos generados:\n\n' + '\n'.join(saved)
                                + f'\n\nCarpeta:\n{folder}')
        else:
            self._set_status('Nada guardado — activa al menos un lenguaje', C['warning'])
            messagebox.showwarning('Nada guardado',
                                   'No había lenguajes activos con contenido.')


# ══════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════
if __name__ == '__main__':
    CodeGeneratorApp()
