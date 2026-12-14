# Diagrama de classes

```mermaid
classDiagram
  class Aluno {
    +Long id
    +AreaResidencial area
    +BigDecimal distanciaEscola
    +TipoTransporte tipoTransporte
    +Integer tempoDeslocamentoMinutos
  }
  class AvaliacaoCurso {
    +Long id
    +Double nota
    +String observacao
    +LocalDate dataAvaliacao
  }
  class AvaliacaoQualidade {
    +Long id
    +Integer nota
    +String comentario
    +LocalDate dataAvaliacao
  }
  class Curso {
    +Long id
    +String nome
    +String descricao
    +Integer cargaHoraria
  }
  class EnderecoEscola {
    +Long id
    +String logradouro
    +String numero
    +String bairro
    +String cidade
    +String estado
    +String cep
    +TipoLocalizacao tipoLocalizacao
    +BigDecimal latitude
    +BigDecimal longitude
    +String formattedAddress
  }
  class Escola {
    +Long id
    +String nome
    +String tipo
    +String telefone
    +String email
  }
  class Matricula {
    +Long id
    +LocalDateTime dataMatricula
    +BigDecimal valorPago
    +StatusPagamento statusPagamento
  }
  class Pedido {
    +Long id
    +Integer quantidade
    +BigDecimal valorUnitario
    +LocalDateTime dataPedido
    +StatusPedido statusPedido
  }
  class Produto {
    +Long id
    +String nome
    +String descricao
    +BigDecimal preco
    +Integer quantidade
    +String icone
  }
  class Professor {
    +Long id
    +String nome
    +String email
    +String telefone
    +String especialidade
    +String biografia
  }
  class ProgressoAluno {
    +Long id
    +Integer percentualConclusao
    +LocalDateTime dataAtualizacao
  }
  class AreaResidencial {
    <<enumeration>>
    urbana
    rural
  }
  class StatusPagamento {
    <<enumeration>>
    pago
    pendente
    cancelado
  }
  class StatusPedido {
    <<enumeration>>
    processando
    enviado
    entregue
    cancelado
  }
  class TipoLocalizacao {
    <<enumeration>>
    urbana
    rural
  }
  class TipoTransporte {
    <<enumeration>>
    a_pe
    transporte_escolar
    transporte_publico
    proprio
  }
  Aluno "0..*" --> "0..1" Curso : curso
  Aluno "0..*" --> "0..1" Escola : escola
  AvaliacaoCurso "0..*" --> "1" Curso : curso
  AvaliacaoQualidade "0..*" --> "1" Escola : escola
  Curso "0..*" --> "1" Escola : escola
  EnderecoEscola "0..1" --> "1" Escola : escola
  Matricula "0..*" --> "1" Aluno : aluno
  Matricula "0..*" --> "1" Curso : curso
  Pedido "0..*" --> "1" Escola : escola
  Pedido "0..*" --> "1" Produto : produto
  Pedido "0..*" --> "1" Professor : professor
  Professor "0..*" --> "0..1" Escola : escola
  ProgressoAluno "0..*" --> "1" Aluno : aluno
  ProgressoAluno "0..*" --> "1" Curso : curso
```
