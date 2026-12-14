from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Boolean,
    Numeric,
    ForeignKey,
    func
)

from sqlalchemy.orm import relationship
from database import Base, engine


class Trabalhador(Base):
    __tablename__ = "trabalhadores"

    id = Column(Integer, primary_key=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    nome = Column(String(255))
    data_nascimento = Column(Date)

    criado_em = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    vinculos = relationship(
        "Vinculo",
        back_populates="trabalhador",
        order_by="(Vinculo.data_admissao, Vinculo.id)"
    )


class Empresa(Base):
    __tablename__ = "empresas"

    id = Column(Integer, primary_key=True)
    cnpj = Column(String(14), unique=True, nullable=False, index=True)
    razao_social = Column(String(255))
    nome_fantasia = Column(String(255))
    cnae = Column(String(7))
    situacao_cadastral = Column(String(30))
    data_abertura = Column(Date)
    uf = Column(String(2))
    municipio = Column(String(150))

    criado_em = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    vinculos = relationship(
        "Vinculo",
        back_populates="empresa"
    )


class Vinculo(Base):
    __tablename__ = "vinculos"

    id = Column(Integer, primary_key=True)

    trabalhador_id = Column(
        Integer,
        ForeignKey("trabalhadores.id"),
        nullable=False,
        index=True
    )

    empresa_id = Column(
        Integer,
        ForeignKey("empresas.id"),
        nullable=False,
        index=True
    )

    matricula = Column(String(50))
    data_admissao = Column(Date)
    data_demissao = Column(Date)
    remuneracao = Column(Numeric(12, 2))
    ativo = Column(Boolean)

    elegivel = Column(Boolean)
    margem_total = Column(Numeric(12, 2))
    margem_disponivel = Column(Numeric(12, 2))
    margem_utilizada = Column(Numeric(12, 2))

    motivo_inelegibilidade = Column(String(255))
    quantidade_emprestimos = Column(Integer)
    saldo_fgts = Column(Numeric(12, 2))
    categoria_trabalhador = Column(Integer)

    origem_dados = Column(String(100), nullable=False)
    data_referencia = Column(Date)

    criado_em = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    trabalhador = relationship(
        "Trabalhador",
        back_populates="vinculos"
    )

    empresa = relationship(
        "Empresa",
        back_populates="vinculos"
    )


def criar_tabelas():
    Base.metadata.create_all(bind=engine)

    print("Tabelas verificadas com sucesso!")
    print(" - trabalhadores")
    print(" - empresas")
    print(" - vinculos")


if __name__ == "__main__":
    criar_tabelas()