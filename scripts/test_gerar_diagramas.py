import unittest
from pathlib import Path

from gerar_diagramas import (
    DATABASE_SCRIPT,
    MODEL_DIRECTORY,
    load_entities,
    render_class_diagram,
    render_database_diagram,
    render_markdown_diagram,
)


class GerarDiagramasTests(unittest.TestCase):
    def test_diagrama_de_classes_reflete_entidades_e_relacionamentos_jpa(self):
        entities = load_entities(MODEL_DIRECTORY)
        diagram = render_class_diagram(entities)

        self.assertIn("class Escola {", diagram)
        self.assertIn("+String tipo", diagram)
        self.assertIn("+String icone", diagram)
        self.assertIn('Curso "0..*" --> "1" Escola : escola', diagram)
        self.assertIn("<<enumeration>>", diagram)
        self.assertNotIn("senhaHash", diagram)
        self.assertNotIn(" senha", diagram)

    def test_diagrama_de_banco_reflete_tabelas_e_constraints_do_script(self):
        sql = DATABASE_SCRIPT.read_text(encoding="utf-8")
        diagram = render_database_diagram(sql)

        self.assertIn("erDiagram", diagram)
        self.assertIn("  escolas {", diagram)
        self.assertIn("BIGINT id PK", diagram)
        self.assertIn("NUMERIC_10_2 preco", diagram)
        self.assertIn("  escolas ||--o{ cursos : escolaid", diagram)
        self.assertIn("  escolas o|--o{ professores : escolaid", diagram)
        self.assertIn("  escolas ||--o| enderecosescolas : escolaid", diagram)

    def test_diagramas_sao_deterministicos(self):
        entities = load_entities(MODEL_DIRECTORY)
        sql = DATABASE_SCRIPT.read_text(encoding="utf-8")

        self.assertEqual(render_class_diagram(entities), render_class_diagram(entities))
        self.assertEqual(render_database_diagram(sql), render_database_diagram(sql))

    def test_diagrama_markdown_expoe_mermaid_renderizavel_no_github(self):
        markdown = render_markdown_diagram("Diagrama", "classDiagram\n")

        self.assertIn("```mermaid\nclassDiagram\n```", markdown)


if __name__ == "__main__":
    unittest.main()
