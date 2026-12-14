# Diagramas Mermaid

Os arquivos Markdown desta pasta contêm blocos Mermaid, renderizados diretamente pelo GitHub, e são gerados por `scripts/gerar_diagramas.py`:

- [Diagrama de classes](diagrama-classes.md): campos, enums e associações declaradas nas entidades JPA em `backendJava/src/main/java/.../model/`.
- [Modelo de dados PostgreSQL](modelo-dados.md): tabelas, colunas e chaves descritas em `script_tabelas_recodedb_postgresql.sql`.

O diagrama de banco representa o script PostgreSQL versionado, não uma inspeção do banco remoto. Como `spring.jpa.hibernate.ddl-auto=none`, alterações no banco e no JPA precisam ser revisadas e alinhadas manualmente.

Gere os arquivos localmente após alterar as fontes:

```powershell
python scripts\gerar_diagramas.py
```

O workflow de atualização publica automaticamente mudanças nos diagramas após alterações nas entidades ou no script PostgreSQL na branch `main`. O CI testa o gerador e verifica, em pull requests, se os arquivos gerados estão atualizados.
