# PharmaStock — Gestão de Estoque Farmacêutico e Inteligência de Dados

Aplicação web desenvolvida com **Python e Django** para apoiar rotinas de gestão de estoque farmacêutico, acompanhamento de validade, controle de produtos e análise gerencial.

O projeto parte de uma aplicação pública de gestão de estoque e foi ampliado com funcionalidades de análise de dados para demonstrar indicadores, classificação ABC e evolução mensal de vendas. **Os dados históricos adicionados para demonstração são sintéticos e não representam operações reais de uma farmácia.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Development-003B57?logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data_Analysis-150458?logo=pandas&logoColor=white)
![Tests](https://img.shields.io/badge/Automated_Tests-7_passed-success)

---

## Índice

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Módulo de inteligência de dados](#módulo-de-inteligência-de-dados)
- [Dados de demonstração](#dados-de-demonstração)
- [Tecnologias](#tecnologias)
- [Instalação e execução](#instalação-e-execução)
- [Testes automatizados](#testes-automatizados)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Limitações e próximos passos](#limitações-e-próximos-passos)
- [Créditos e licença](#créditos-e-licença)

---

## Visão geral

O **PharmaStock** é uma aplicação web para organização de operações comuns de uma farmácia. O sistema reúne cadastro de produtos e fornecedores, acompanhamento de quantidade em estoque, monitoramento de validade e fluxos básicos de compra e devolução.

A evolução apresentada neste repositório acrescenta um módulo de inteligência de dados para transformar registros de estoque e vendas de demonstração em indicadores que podem apoiar a análise gerencial.

## Funcionalidades

### Gestão de estoque

- Cadastro, consulta, edição e exclusão de produtos.
- Registro de categoria, preço, quantidade, fornecedor e data de validade.
- Identificação de produtos com estoque abaixo do limite configurado.
- Identificação de produtos vencidos e próximos do vencimento.
- Sugestões de reposição calculadas a partir do estoque mínimo cadastrado.

### Produtos, fornecedores e operações

- Cadastro e gerenciamento de fornecedores.
- Catálogo de produtos para consulta.
- Fluxo de compra e checkout.
- Solicitação e gerenciamento de devoluções.
- Geração de código de barras EAN-13 para produtos.

### Relatórios e análise

- Relatório de receitas com base nos registros de compras.
- Estimativa simples de vendas com média móvel de sete dias, implementada sobre os registros de compras existentes.
- Dashboard de inteligência de estoque.
- Classificação ABC baseada no faturamento do histórico sintético.
- Evolução mensal do faturamento, quantidade de unidades e número de vendas.

---

## Módulo de inteligência de dados

O dashboard administrativo (`/intelligence/`) reúne indicadores e análises em uma única página.

### Indicadores de estoque

O painel apresenta:

- Quantidade de produtos cadastrados.
- Unidades disponíveis em estoque.
- Valor estimado do estoque, calculado a partir de preço × quantidade.
- Produtos com estoque baixo.
- Produtos vencidos.
- Produtos com vencimento nos próximos sete dias.

### Sugestões de reposição

A regra demonstrativa calcula uma meta de estoque equivalente ao dobro do limite mínimo cadastrado para cada produto com estoque baixo:

`quantidade sugerida = (estoque mínimo × 2) − estoque atual`

O resultado é limitado a zero ou valores positivos. Trata-se de uma regra de reposição baseada em limite cadastrado, não de uma previsão estatística de demanda.

### Classificação ABC

Os produtos são ordenados pelo faturamento acumulado das vendas sintéticas:

- **Classe A:** produtos que compõem aproximadamente os primeiros 80% do faturamento acumulado.
- **Classe B:** faixa seguinte, até aproximadamente 95%.
- **Classe C:** parcela restante.

A classificação é recalculada a partir dos registros de `SyntheticSale`. Os resultados dependem dos dados sintéticos e dos preços usados na demonstração.

### Evolução mensal

O dashboard apresenta um gráfico e uma tabela com:

- Faturamento mensal.
- Unidades vendidas.
- Número de vendas registradas.

A agregação é feita por mês a partir de `SyntheticSale`. O histórico gerado cobre 365 dias e pode atravessar 13 meses de calendário, dependendo das datas inicial e final.

---

## Dados de demonstração

Para permitir a experimentação das análises sem apresentar dados comerciais como se fossem reais, o projeto possui modelos separados para dados sintéticos:

- `SyntheticSale`: vendas simuladas por produto, quantidade, preço e data.
- `SyntheticStockMovement`: movimentações simuladas de estoque.

O comando de geração cria um histórico sintético de aproximadamente 365 dias. Os dados são destinados a demonstração e validação técnica; **não devem ser interpretados como demanda real, comportamento de clientes ou referência de compra de uma farmácia**.

As vendas sintéticas são armazenadas separadamente do modelo `Purchase`. A geração de dados não deve ser interpretada como reconciliação automática do saldo físico de estoque.

Para gerar os dados em uma base local vazia de dados sintéticos:

```powershell
python manage.py generate_synthetic_data
```

O comando não gera novos registros quando já encontra vendas ou movimentações sintéticas existentes. Faça um backup do banco antes de qualquer operação manual de limpeza ou regeneração.

---

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Linguagem | Python |
| Framework web | Django |
| Banco de dados de desenvolvimento | SQLite |
| Interface | HTML, CSS, JavaScript e Bootstrap |
| Análise e manipulação de dados | Pandas |
| Gráficos do dashboard | Chart.js |
| Agregações e consultas | Django ORM |
| Código de barras | python-barcode |
| Processamento de imagens | Pillow |
| Testes | Django TestCase |

---

## Instalação e execução

### Pré-requisitos

- Python instalado.
- Git instalado.
- Acesso ao terminal.
- Dependências listadas em `requirements.txt`.

### 1. Clonar o repositório

```powershell
git clone https://github.com/TheUnshackled1/PharmaStock-Local-Pharmacy-Inventory.git
cd PharmaStock-Local-Pharmacy-Inventory
```

### 2. Criar e ativar o ambiente virtual

```powershell
python -m venv venv_novo
.\venv_novo\Scripts\Activate.ps1
```

No PowerShell, se a política de execução impedir a ativação, configure a permissão apropriada para o seu usuário ou ative o ambiente pelo terminal integrado do VS Code.

### 3. Instalar as dependências

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Aplicar as migrações

```powershell
python manage.py migrate
```

### 5. Criar um usuário administrador

```powershell
python manage.py createsuperuser
```

Siga as instruções do terminal para definir usuário e senha. Não reutilize credenciais de demonstração em ambientes compartilhados.

### 6. (Opcional) Gerar dados sintéticos

```powershell
python manage.py generate_synthetic_data
```

Essa etapa é necessária para visualizar a classificação ABC e a evolução mensal com dados de demonstração. O comando não duplica o conjunto caso já existam registros sintéticos.

### 7. Iniciar o servidor

```powershell
python manage.py runserver
```

A aplicação ficará disponível localmente:

- Página inicial: http://127.0.0.1:8000/
- Dashboard de inteligência: http://127.0.0.1:8000/intelligence/
- Administração Django: http://127.0.0.1:8000/admin/

O dashboard de inteligência exige autenticação de um usuário com permissão de equipe (`is_staff`) ou superusuário.

---

## Testes automatizados

O projeto possui testes automatizados para regras de estoque e validade, proteção de acesso e indicadores do dashboard.

Execute todos os testes com:

```powershell
python manage.py test
```

Para executar apenas os testes do aplicativo:

```powershell
python manage.py test inventory
```

Na validação realizada durante o desenvolvimento, **7 testes foram executados e aprovados**. Os testes usam um banco temporário criado pelo Django, separado do banco de desenvolvimento.

---

## Estrutura do projeto

```text
PharmaStock-Local-Pharmacy-Inventory/
├── inventory/
│   ├── management/
│   │   └── commands/
│   │       └── generate_synthetic_data.py
│   ├── migrations/
│   ├── templates/
│   │   └── inventory/
│   │       └── intelligence_dashboard.html
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── stocktime/
│   ├── settings.py
│   └── urls.py
├── static/
├── media/
├── manage.py
├── requirements.txt
├── README.md
└── LICENSE
```

---

## Limitações e próximos passos

Este projeto é um ambiente de demonstração e portfólio. Antes de qualquer uso operacional ou implantação em produção, considere:

- Substituir os dados sintéticos por dados reais devidamente autorizados e tratados.
- Validar regras de negócio, saldos físicos e movimentações de entrada e saída.
- Aprimorar a previsão de demanda com avaliação estatística e comparação de modelos.
- Adicionar testes para os demais fluxos de cadastro, compra, fornecedor e devolução.
- Configurar variáveis de ambiente para `SECRET_KEY` e demais credenciais.
- Definir `DEBUG=False`, configurar `ALLOWED_HOSTS` e revisar permissões antes de publicar.
- Avaliar PostgreSQL e armazenamento apropriado para arquivos em ambientes de produção.
- Revisar políticas de privacidade e segurança antes de usar dados de clientes ou produtos de uma operação real.

O histórico sintético não substitui dados reais e a regra de reposição atual não considera, por si só, prazo de entrega, sazonalidade, rupturas, lote, validade ou estoque de segurança.

---

## Créditos e licença

Este trabalho parte do projeto público **PharmaStock — Local Pharmacy Inventory**, publicado originalmente por [TheUnshackled1](https://github.com/TheUnshackled1/PharmaStock-Local-Pharmacy-Inventory).

As funcionalidades adicionais de análise de dados, geração de dados sintéticos, dashboard, classificação ABC, evolução mensal e testes foram integradas durante a evolução desta versão.

Os créditos e os termos de uso do projeto de origem devem ser preservados. Este repositório inclui um arquivo `LICENSE`; consulte-o para os termos aplicáveis e mantenha o aviso de licença e copyright ao redistribuir o código.

---

*Projeto de estudo e portfólio. Os dados sintéticos são exclusivamente demonstrativos.*
