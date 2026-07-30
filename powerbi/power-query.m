// Consulta principal. En Power BI, nombrar la consulta `Transferencias`.
// Descarga el XLSX oficial, preserva el raw y replica las reglas del pipeline Python.
let
    SourceUrl =
        "https://datosretc.mma.gob.cl/dataset/de6d490b-6543-4060-a2a8-04d92847e123/resource/e46088e6-eab2-4113-99a1-8c9895c15e56/download/gi-sinader-2024-ckan.xlsx",
    Workbook = Excel.Workbook(Web.Contents(SourceUrl), null, true),
    Datos = Workbook{[Item = "Datos", Kind = "Sheet"]}[Data],
    Headers = Table.PromoteHeaders(Datos, [PromoteAllScalars = true]),

    // Las 31 copias exactas adicionales se excluyen antes de seleccionar columnas.
    ExactDistinct = Table.Distinct(Headers),
    Selected = Table.SelectColumns(
        ExactDistinct,
        {
            "año",
            "mes",
            "id_vu",
            "rubro",
            "region",
            "cantidad_toneladas",
            "tratamiento_n1_name",
            "trazabilidad__region",
            "trazabilidad__pais"
        }
    ),
    Types = Table.TransformColumnTypes(
        Selected,
        {
            {"año", Int64.Type},
            {"mes", Int64.Type},
            {"id_vu", Int64.Type},
            {"rubro", type text},
            {"region", type text},
            {"cantidad_toneladas", type number},
            {"tratamiento_n1_name", type text},
            {"trazabilidad__region", type text},
            {"trazabilidad__pais", type text}
        }
    ),
    Renamed = Table.RenameColumns(
        Types,
        {
            {"año", "anio"},
            {"id_vu", "id_establecimiento"},
            {"region", "region_origen"},
            {"cantidad_toneladas", "toneladas"},
            {"tratamiento_n1_name", "tratamiento_n1"},
            {"trazabilidad__region", "region_destino"},
            {"trazabilidad__pais", "pais_destino"}
        }
    ),
    AddedDate = Table.AddColumn(
        Renamed,
        "fecha_mes",
        each #date([anio], [mes], 1),
        type date
    ),
    Final = Table.ReplaceValue(
        AddedDate,
        null,
        "Sin clasificación",
        Replacer.ReplaceValue,
        {"tratamiento_n1"}
    )
in
    Final
