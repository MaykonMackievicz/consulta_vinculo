from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload

from database import get_db
from models import Trabalhador, Vinculo


app = FastAPI(
    title="API de Consulta CLT",
    description="Simulador de consulta trabalhista com dados ficticios",
    version="1.0.0"
)


@app.get("/")
def inicio():
    return {
        "status": "online",
        "servico": "API de Consulta CLT",
        "versao": "1.0.0",
        "ambiente": "SIMULACAO"
    }


@app.get("/consulta/{cpf}")
def consultar_cpf(
    cpf: str,
    db: Session = Depends(get_db)
):
    cpf = cpf.replace(".", "").replace("-", "").strip()

    if len(cpf) != 11 or not cpf.isascii() or not cpf.isdigit():
        raise HTTPException(
            status_code=400,
            detail="CPF deve conter 11 digitos"
        )

    trabalhador = (
        db.query(Trabalhador)
        .options(
            selectinload(Trabalhador.vinculos)
            .joinedload(Vinculo.empresa)
        )
        .filter(Trabalhador.cpf == cpf)
        .first()
    )

    if trabalhador is None:
        raise HTTPException(
            status_code=404,
            detail="Trabalhador nao encontrado"
        )

    vinculos = []

    for vinculo in trabalhador.vinculos:
        empresa = vinculo.empresa

        vinculos.append({
            "matricula": vinculo.matricula,
            "numeroInscricaoEmpregador": empresa.cnpj,
            "nomeEmpregador": empresa.razao_social,
            "nomeFantasia": empresa.nome_fantasia,
            "situacaoEmpregador": empresa.situacao_cadastral,
            "cnae": empresa.cnae,
            "uf": empresa.uf,
            "municipio": empresa.municipio,
            "dataAdmissao": vinculo.data_admissao,
            "dataDemissao": vinculo.data_demissao,
            "categoriaTrabalhador": vinculo.categoria_trabalhador,
            "vinculoAtivo": vinculo.ativo,
            "remuneracao": vinculo.remuneracao,
            "elegivel": vinculo.elegivel,
            "margemTotal": vinculo.margem_total,
            "margemDisponivel": vinculo.margem_disponivel,
            "margemUtilizada": vinculo.margem_utilizada,
            "motivoInelegibilidade": vinculo.motivo_inelegibilidade,
            "quantidadeEmprestimos": vinculo.quantidade_emprestimos,
            "saldoFgts": vinculo.saldo_fgts,
            "dataReferencia": vinculo.data_referencia
        })

    return {
        "cpf": trabalhador.cpf,
        "nome": trabalhador.nome,
        "dataNascimento": trabalhador.data_nascimento,
        "elegivel": any(
            v.elegivel is True for v in trabalhador.vinculos
        ),
        "quantidadeVinculos": len(vinculos),
        "vinculos": vinculos,
        "ambiente": "SIMULACAO"
    }