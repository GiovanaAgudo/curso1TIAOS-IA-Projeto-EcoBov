EcoBov — Ração Sustentável para o Agronegócio

1. Contexto
    O agronegócio brasileiro é um dos principais motores da economia global, porém enfrenta crescentes pressões ambientais.
    Uma das maiores dores do setor de produção pecuária são as emissões entéricas de metano (CH₄) geradas por ruminantes (como bovinos).
    Esse gás de efeito estufa possui um potencial de aquecimento global até 28 vezes maior que o CO₂, tornando sua redução uma prioridade estratégica para o Brasil e para o mundo.

    Dor que a ser sanada:
    As emissões entéricas de metano (CH₄) de bovinos representam uma fatia significativa das emissões do setor agropecuário.
    Hoje, os produtores possuem altos gastos com rações tradicionais, mas sem ganhos em eficiência ambiental.
    Há falta de insumos acessíveis que entreguem não apenas nutrição, mas também impacto positivo no clima.

    Solução: EcoBov
    O EcoBov é um modelo de ração/aditivo com uma fórmula nutricional inovadora, que combina nutrição balanceada com propriedades capazes de reduzir em até 50%
    dos gases gerados (metanose) no estômago de animais ruminantes, como bois e vacas.

2. Como funciona?
    Fórmula baseada em médias de mercado:
    Calculamos automaticamente as médias nutricionais e econômicas das rações existentes para obter uma referência equilibrada.
    Sem deixar de fora nenhum componente essencial presente nas rações de mercado.

    Ingredientes exclusivos EcoBov:
    Incluímos componentes inovadores como:
        3-NOP — 80 mg/kg
        Alga vermelha — 5 g/kg
        Quebracho/Mimosa — 10 g/kg
        Amido — 300 g/kg

    Redução comprovada de CH₄:
    Cada animal alimentado com EcoBov emite 50% menos metano entérico ao ano.

3. O que o sistema entrega?
    O sistema desenvolvido simula, consulta e compara automaticamente os dados de produtores agropecuários com rações comuns vs. a ração EcoBov:
        - Consulta por produtor (ID ou nome fantasia)
        - Dados de emissão atual e custos de ração utilizados
        - Fórmula EcoBov calculada com médias oriundas de nosso banco de dados Oracle
        - Comparativos estatísticos:
            Gasto atual vs. Gasto com EcoBov
            Emissão CH₄ atual vs. Emissão com EcoBov
            Vantagens financeiras (quando houver)
            Vantagens ambientais (sempre presentes)

    Além disso, todo resultado é salvo em JSON e TXT, garantindo rastreabilidade.

4. Área do Agronegócio
    Este projeto se insere no setor de insumos do agronegócio, com foco em:
        - Desenvolvimento de rações inovadoras.
        - Fornecimento de aditivos que contribuem para a redução das emissões de metano.
        - Ferramentas de apoio ao produtor rural para tomada de decisão baseada em dados.


5. Estrutura do projeto
    EcoBov/
    │
    ├── config/                     # Configurações gerais do projeto
    ├── data/                       # Saída de dados em JSON e TXT (resultados dos menus)
    ├── src/    
    │   ├── db/                     # Acesso ao banco de dados Oracle
    │   │   ├── config_db.py        # Conexão com Oracle
    │   │   ├── queries.py          # Queries SQL organizadas
    │   │   
    │   ├── services/               # Lógica de negócio
    │   │   ├── shared.py           # Utilitários e helpers globais (formatação, tabelas, salvar arquivos)
    │   │   ├── produtores.py       # Consultas relacionadas a produtores
    │   │   ├── emissoes.py         # Cálculo de emissões CH₄
    │   │   ├── racao.py            # Fórmula EcoBov e exibição no terminal
    │   │   ├── comparativos.py     # Comparativos de Produtor vs EcoBov
    │   │   
    │   └── main.py                 # CLI principal (menu interativo)
    │   
    └── README.md                   # Documentação do projeto


6. Dependências
    - Python 3.13
    - Oracle Database (consultas SQL em tabelas de insumos e produtores)
    - Bibliotecas auxiliares:
        - crayon (cores e UX no terminal)
        - statistics (cálculo de médias)
        - json e pathlib (persistência de dados)


7. Impacto
    Ambiental: Redução média de 50% das emissões entéricas de metano, contribuindo para metas de descarbonização do agro brasileiro.
    Econômico: Permite ao produtor analisar o trade-off entre custo e sustentabilidade, valorizando a imagem de sua produção e garantindo maior competitividade em mercados exigentes.
    Social: Apoia a narrativa de um agronegócio sustentável, capaz de alimentar o mundo e cuidar do planeta.

8. Conclusão
    O EcoBov não é apenas uma ração: é uma ferramenta estratégica que mostra, com dados e comparativos, como o setor de insumos pode liderar a transição para um agronegócio mais sustentável e competitivo



Mais do que alimentar, é nutrir o futuro.
꧖EcoBov 𓄃