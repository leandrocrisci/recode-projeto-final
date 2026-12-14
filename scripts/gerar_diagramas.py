from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODEL_DIRECTORY = ROOT / "backendJava" / "src" / "main" / "java" / "recode" / "leandrocrisci" / "projetofinal" / "model"
DATABASE_SCRIPT = ROOT / "script_tabelas_recodedb_postgresql.sql"
DIAGRAM_DIRECTORY = ROOT / "documentacao" / "diagramas"
SENSITIVE_FIELD_PARTS = ("senha", "password", "token", "secret", "hash")
FIELD_PATTERN = re.compile(
    r"^\s*private\s+([\w<>?, .]+?)\s+(\w+)\s*(?:=[^;]*)?;\s*(?://.*)?$"
)
RELATION_PATTERN = re.compile(r"@(ManyToOne|OneToOne|OneToMany|ManyToMany)\b")
ENTITY_PATTERN = re.compile(r"@Entity\b")
CLASS_PATTERN = re.compile(r"\bclass\s+(\w+)")
TABLE_PATTERN = re.compile(r'@Table\s*\(\s*name\s*=\s*"([^"]+)"')
ENUM_PATTERN = re.compile(r"\bpublic\s+enum\s+(\w+)\s*\{([^}]*)\}", re.DOTALL)
CREATE_TABLE_PATTERN = re.compile(r"\bCREATE\s+TABLE\s+(\w+)\s*\(", re.IGNORECASE)
COLUMN_TYPE_PATTERN = re.compile(
    r"^([A-Za-z]+(?:\s+PRECISION)?(?:\s*\([^)]*\))?)",
    re.IGNORECASE,
)
FOREIGN_KEY_PATTERN = re.compile(
    r"\bREFERENCES\s+(\w+)\s*\(\s*(\w+)\s*\)", re.IGNORECASE
)


def is_sensitive(field_name: str) -> bool:
    lowered = field_name.lower()
    return any(part in lowered for part in SENSITIVE_FIELD_PARTS)


def read_entity(path: Path) -> dict | None:
    source = path.read_text(encoding="utf-8")
    if not ENTITY_PATTERN.search(source):
        return None

    class_match = CLASS_PATTERN.search(source)
    if class_match is None:
        return None

    table_match = TABLE_PATTERN.search(source)
    entity = {
        "name": class_match.group(1),
        "table": table_match.group(1) if table_match else None,
        "fields": [],
        "relations": [],
        "enums": [],
    }

    annotations: list[str] = []
    for line in source.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("//") or stripped.startswith("*"):
            continue
        if stripped.startswith("@"):
            annotations.append(stripped)
            continue

        field_match = FIELD_PATTERN.match(line)
        if field_match:
            field_type, field_name = field_match.groups()
            if not is_sensitive(field_name):
                relation_match = RELATION_PATTERN.search(" ".join(annotations))
                if relation_match:
                    join_column = " ".join(annotations)
                    nullable = not re.search(r"\bnullable\s*=\s*false\b", join_column)
                    target = field_type.strip()
                    collection_match = re.fullmatch(
                        r"(?:List|Set|Collection)<(\w+)>",
                        target,
                    )
                    if collection_match:
                        target = collection_match.group(1)
                    entity["relations"].append(
                        {
                            "type": relation_match.group(1),
                            "field": field_name,
                            "target": target,
                            "nullable": nullable,
                        }
                    )
                else:
                    entity["fields"].append((field_type.strip(), field_name))
            annotations.clear()
            continue

        annotations.clear()

    for enum_match in ENUM_PATTERN.finditer(source):
        values = [
            value.strip()
            for value in enum_match.group(2).split(",")
            if value.strip() and not value.strip().startswith("//")
        ]
        if values:
            entity["enums"].append((enum_match.group(1), values))

    return entity


def load_entities(model_directory: Path = MODEL_DIRECTORY) -> list[dict]:
    entities = [
        entity
        for path in sorted(model_directory.glob("*.java"))
        if (entity := read_entity(path)) is not None
    ]
    return sorted(entities, key=lambda entity: entity["name"])


def render_class_diagram(entities: list[dict]) -> str:
    lines = ["classDiagram"]
    entity_names = {entity["name"] for entity in entities}
    for entity in entities:
        for relation in entity["relations"]:
            if relation["target"] not in entity_names:
                raise ValueError(
                    f"Entidade JPA relacionada não encontrada: {relation['target']}"
                )

    enum_names = {
        enum_name
        for entity in entities
        for enum_name, _ in entity["enums"]
    }

    for entity in entities:
        lines.extend((f"  class {entity['name']} {{",))
        lines.extend(
            f"    +{field_type} {field_name}"
            for field_type, field_name in entity["fields"]
        )
        lines.append("  }")

    for enum_name in sorted(enum_names):
        lines.extend((f"  class {enum_name} {{", "    <<enumeration>>"))
        enum_values = next(
            values
            for entity in entities
            for name, values in entity["enums"]
            if name == enum_name
        )
        lines.extend(f"    {value}" for value in enum_values)
        lines.append("  }")

    for entity in entities:
        for relation in entity["relations"]:
            relation_type = relation["type"]
            if relation_type == "ManyToOne":
                source_cardinality = "0..*"
                target_cardinality = "0..1" if relation["nullable"] else "1"
            elif relation_type == "OneToOne":
                source_cardinality = "0..1"
                target_cardinality = "0..1" if relation["nullable"] else "1"
            elif relation_type == "OneToMany":
                source_cardinality = "1"
                target_cardinality = "0..*"
            else:
                source_cardinality = "0..*"
                target_cardinality = "0..*"
            lines.append(
                f"  {entity['name']} \"{source_cardinality}\" --> "
                f"\"{target_cardinality}\" {relation['target']} : {relation['field']}"
            )

    return "\n".join(lines) + "\n"


def split_sql_items(body: str) -> list[str]:
    items: list[str] = []
    start = 0
    depth = 0
    in_string = False
    index = 0
    while index < len(body):
        char = body[index]
        if char == "'" and (index + 1 >= len(body) or body[index + 1] != "'"):
            in_string = not in_string
        elif char == "'" and in_string and index + 1 < len(body) and body[index + 1] == "'":
            index += 1
        elif not in_string:
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            elif char == "," and depth == 0:
                items.append(body[start:index].strip())
                start = index + 1
        index += 1
    final_item = body[start:].strip()
    if final_item:
        items.append(final_item)
    return items


def parse_database_schema(sql: str) -> tuple[list[dict], list[dict]]:
    tables: list[dict] = []
    relations: list[dict] = []
    position = 0

    while match := CREATE_TABLE_PATTERN.search(sql, position):
        table_name = match.group(1)
        body_start = match.end()
        depth = 1
        index = body_start
        in_string = False
        while index < len(sql) and depth:
            char = sql[index]
            if char == "'" and (index + 1 >= len(sql) or sql[index + 1] != "'"):
                in_string = not in_string
            elif char == "'" and in_string and index + 1 < len(sql) and sql[index + 1] == "'":
                index += 1
            elif not in_string:
                if char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
            index += 1

        if depth:
            raise ValueError(f"CREATE TABLE sem fechamento: {table_name}")

        table = {"name": table_name, "columns": []}
        body = sql[body_start:index - 1]
        for item in split_sql_items(body):
            column_match = re.match(r"^\s*(\w+)\s+(.+)$", item, re.DOTALL)
            if column_match is None:
                continue
            column_name, definition = column_match.groups()
            type_match = COLUMN_TYPE_PATTERN.match(definition.strip())
            if type_match is None:
                raise ValueError(f"Tipo SQL não reconhecido: {table_name}.{column_name}")

            upper_definition = definition.upper()
            is_primary_key = "PRIMARY KEY" in upper_definition
            is_foreign_key = "REFERENCES" in upper_definition
            is_unique = "UNIQUE" in upper_definition
            column_type = re.sub(
                r"[^A-Za-z0-9_]",
                "_",
                type_match.group(1).upper(),
            )
            column_type = re.sub(r"_+", "_", column_type).strip("_")
            markers = []
            if is_primary_key:
                markers.append("PK")
            if is_foreign_key:
                markers.append("FK")
            if is_unique:
                markers.append("UK")
            table["columns"].append((column_type, column_name, markers))

            foreign_key_match = FOREIGN_KEY_PATTERN.search(definition)
            if foreign_key_match:
                referenced_table, referenced_column = foreign_key_match.groups()
                relations.append(
                    {
                        "source": table_name,
                        "column": column_name,
                        "target": referenced_table,
                        "target_column": referenced_column,
                        "nullable": "NOT NULL" not in upper_definition,
                        "unique": is_unique,
                    }
                )

        tables.append(table)
        position = index

    return tables, relations


def render_database_diagram(sql: str) -> str:
    tables, relations = parse_database_schema(sql)
    lines = ["erDiagram"]
    table_names = {table["name"] for table in tables}
    for relation in relations:
        if relation["target"] not in table_names:
            raise ValueError(
                f"Tabela referenciada não encontrada: {relation['target']}"
            )

    for table in tables:
        lines.append(f"  {table['name']} {{")
        lines.extend(
            f"    {column_type} {column_name}"
            + (f" {', '.join(markers)}" if markers else "")
            for column_type, column_name, markers in table["columns"]
        )
        lines.append("  }")

    for relation in relations:
        target_marker = "o|" if relation["nullable"] else "||"
        source_marker = "o|" if relation["unique"] else "o{"
        lines.append(
            f"  {relation['target']} {target_marker}--{source_marker} "
            f"{relation['source']} : {relation['column']}"
        )

    return "\n".join(lines) + "\n"


def render_markdown_diagram(title: str, diagram: str) -> str:
    return f"# {title}\n\n```mermaid\n{diagram}```\n"


def generate_diagrams() -> None:
    entities = load_entities()
    if not entities:
        raise ValueError(f"Nenhuma entidade JPA encontrada em {MODEL_DIRECTORY}")

    sql = DATABASE_SCRIPT.read_text(encoding="utf-8")
    DIAGRAM_DIRECTORY.mkdir(parents=True, exist_ok=True)
    (DIAGRAM_DIRECTORY / "diagrama-classes.md").write_text(
        render_markdown_diagram(
            "Diagrama de classes",
            render_class_diagram(entities),
        ),
        encoding="utf-8",
        newline="\n",
    )
    (DIAGRAM_DIRECTORY / "modelo-dados.md").write_text(
        render_markdown_diagram(
            "Modelo de dados PostgreSQL",
            render_database_diagram(sql),
        ),
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    generate_diagrams()
