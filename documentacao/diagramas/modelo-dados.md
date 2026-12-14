# Modelo de dados PostgreSQL

```mermaid
erDiagram
  escolas {
    BIGINT id PK
    VARCHAR_255 nome
    VARCHAR_255 email
    VARCHAR_255 telefone
    VARCHAR_255 tipo
  }
  professores {
    BIGINT id PK
    VARCHAR_255 nome
    VARCHAR_255 email
    VARCHAR_255 telefone
    VARCHAR_255 especialidade
    VARCHAR_1000 biografia
    BIGINT escolaid FK
  }
  cursos {
    BIGINT id PK
    VARCHAR_255 nome
    VARCHAR_1000 descricao
    INTEGER carga_horaria
    BIGINT escolaid FK
    BIGINT professorid FK
    NUMERIC_10_2 preco
    VARCHAR_20 nivelensino
    BOOLEAN gratuito
  }
  alunos {
    BIGINT id PK
    VARCHAR_10 area
    NUMERIC_5_2 distancia_escola
    VARCHAR_30 tipo_transporte
    INTEGER tempo_deslocamento_minutos
    BIGINT cursoid FK
    BIGINT escolaid FK
  }
  avaliacoesalunos {
    BIGINT id PK
    DATE data_avaliacao
    DOUBLE_PRECISION nota
    VARCHAR_500 observacao
    BIGINT aluno_id FK
    BIGINT curso_id FK
  }
  avaliacoescursos {
    BIGINT id PK
    DOUBLE_PRECISION nota
    VARCHAR_500 observacao
    DATE data_avaliacao
    BIGINT curso_id FK
  }
  avaliacoesqualidade {
    BIGINT id PK
    VARCHAR_500 comentario
    DATE data_avaliacao
    INTEGER nota
    BIGINT escola_id FK
  }
  enderecosalunos {
    BIGINT id PK
    VARCHAR_9 cep
    VARCHAR_255 logradouro
    VARCHAR_255 numero
    VARCHAR_255 bairro
    VARCHAR_255 cidade
    VARCHAR_2 estado
    BIGINT aluno_id FK
  }
  enderecosescolas {
    BIGINT id PK
    VARCHAR_9 cep
    VARCHAR_255 logradouro
    VARCHAR_255 numero
    VARCHAR_255 bairro
    VARCHAR_255 cidade
    VARCHAR_2 estado
    VARCHAR_10 tipo_localizacao
    NUMERIC_10_8 latitude
    NUMERIC_11_8 longitude
    VARCHAR_500 formatted_address
    BIGINT escolaid FK, UK
  }
  matriculas {
    BIGINT id PK
    BIGINT alunoid FK
    BIGINT cursoid FK
    TIMESTAMP data_matricula
    NUMERIC_10_2 valor_pago
    VARCHAR_20 status_pagamento
  }
  produtos {
    BIGINT id PK
    VARCHAR_255 nome
    VARCHAR_500 descricao
    NUMERIC_38_2 preco
    INTEGER quantidade
    VARCHAR_100 icone
    VARCHAR_30 categoria
  }
  pedidos {
    BIGINT id PK
    BIGINT escolaid FK
    BIGINT produtoid FK
    INTEGER quantidade
    NUMERIC_10_2 valorunitario
    NUMERIC_10_2 valortotal
    TIMESTAMP datapedido
    VARCHAR_20 statuspedido
    BIGINT professorid FK
  }
  progressosalunos {
    BIGINT id PK
    BIGINT alunoid FK
    BIGINT cursoid FK
    INTEGER percentual_conclusao
    TIMESTAMP data_atualizacao
  }
  escolas o|--o{ professores : escolaid
  escolas ||--o{ cursos : escolaid
  professores o|--o{ cursos : professorid
  cursos o|--o{ alunos : cursoid
  escolas o|--o{ alunos : escolaid
  alunos ||--o{ avaliacoesalunos : aluno_id
  cursos ||--o{ avaliacoesalunos : curso_id
  cursos ||--o{ avaliacoescursos : curso_id
  escolas ||--o{ avaliacoesqualidade : escola_id
  alunos ||--o{ enderecosalunos : aluno_id
  escolas ||--o| enderecosescolas : escolaid
  alunos ||--o{ matriculas : alunoid
  cursos ||--o{ matriculas : cursoid
  escolas ||--o{ pedidos : escolaid
  produtos ||--o{ pedidos : produtoid
  professores ||--o{ pedidos : professorid
  alunos ||--o{ progressosalunos : alunoid
  cursos ||--o{ progressosalunos : cursoid
```
