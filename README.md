# Rota Segura | Global Solution CitizenTech

Entregaveis principais do projeto Rota Segura, desenvolvido para a Global Solution CitizenTech da FIAP.

O projeto aborda a mobilidade acessivel. O simulador Python compara alternativas de trajeto considerando eventos urbanos, barreiras fisicas e tempo de deslocamento.

## Organizacao

| Pasta | Conteudo |
| --- | --- |
| [python](python/) | Codigo-fonte do simulador e instrucoes de execucao. |
| [documentacao](documentacao/) | Documentacao tecnica do Rota Segura, versao 2.1. |
| [apresentacao](apresentacao/) | Slides de apresentacao do projeto em PDF. |
| [matematica](matematica/) | Relatorio de modelagem matematica, versao 1.3. |

## Documentos

- [Documentacao tecnica](documentacao/Rota_Segura_Documentacao_Tecnica_v2_1.pdf)
- [Apresentacao](apresentacao/Rota_Segura_Slides.pdf)
- [Relatorio de modelagem matematica](matematica/Rota_Segura_Relatorio_Modelagem_Matematica_v1_3.pdf)

## Executar o simulador

Requisitos: Python 3.10 ou superior e acesso a internet para consultar ViaCEP, Nominatim e OSRM. O codigo utiliza apenas a biblioteca padrao do Python.

```bash
git clone https://github.com/juansilvarb16/RotaSeguraGS.git
cd RotaSeguraGS/python
python main.py
```

No menu, escolha a opcao 1 para definir um destino por CEP da cidade de Sao Paulo. A origem fixa e a FIAP Paulista. Consulte o [README do simulador](python/README.md) para mais detalhes.

O programa inicia sem um cenario salvo. Os arquivos de cenario, cache e exportacao de SOS/localizacao sao gerados durante o uso e nao fazem parte do versionamento.

## Escopo desta selecao

Este repositorio reune os arquivos principais encontrados na pasta de entregaveis `GLOBALSOLUTION`, organizados por area. Diagramas avulsos, arquivos do Astah, a imagem de apoio do GeoGebra e arquivos gerados pelo simulador ficaram fora desta selecao. Os PDFs existentes foram preservados integralmente.

O enunciado do desafio e as demais pastas de trabalho nao foram incluidos. Esta organizacao nao representa uma verificacao de cumprimento de todos os requisitos de entrega das disciplinas.
