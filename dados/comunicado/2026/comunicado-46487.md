---
id: "bcb:comunicado:46487"
fonte: "bcb"
categoria: "norma"
tipo: "Comunicado"
numero: "46487"
titulo: "Comunicado N° 46.487"
data: "2026-12-15"
orgao: "Banco Central do Brasil"
resumo: "Comunica a criação de novo campo no leiaute do arquivo ACCS001 do Cadastro de Clientes do Sistema Financeiro Nacional (CCS), para identificação da entidade tomadora de serviços de Banking as a Service (BaaS)."
situacao: "vigente"
url: "https://www.bcb.gov.br/estabilidadefinanceira/exibeoutrasnormas?tipo=Comunicado&numero=46487"
fonte_nome: "Banco Central do Brasil - Busca de Normas"
data_publicacao: "2026-12-15"
ementa: "Comunica a criação de novo campo no leiaute do arquivo ACCS001 do Cadastro de Clientes do Sistema Financeiro Nacional (CCS), para identificação da entidade tomadora de serviços de Banking as a Service (BaaS)."
revogada: false
cancelada: false
---
# Comunicado N° 46.487

> **Ementa:** Comunica a criação de novo campo no leiaute do arquivo ACCS001 do Cadastro de Clientes do Sistema Financeiro Nacional (CCS), para identificação da entidade tomadora de serviços de Banking as a Service (BaaS).

1. Considerando os arts. 4º, § 2º, 9 º e 10 da Resolução Conjunta nº 16, de 28 de novembro de 2025, e os arts. 2º, 3º, 4º, 5º e 6º, inciso I da Resolução BCB nº 179, de 19 de janeiro de 2022, o Departamento de Atendimento Institucional e o Departamento de Tecnologia da Informação comunicam a criação de novo campo no leiaute do arquivo ACCS001 - Atualização Diária de Relacionamentos, para identificação da entidade tomadora de serviços de Banking as a Service (BaaS) no Cadastro de Clientes do Sistema Financeiro Nacional (CCS).

2. O novo campo tem como objetivo identificar, se existente, a entidade tomadora de serviços de BaaS em cada relacionamento informado ao CCS pela instituição prestadora de serviços de BaaS e participante do CCS, conforme previsto na Resolução BCB nº 179, de 2022.

3. A partir da entrada em produção do novo campo, conforme previsto no art. 11 deste Comunicado, a instituição prestadora de serviços de BaaS deverá atualizar os registros de relacionamentos já existentes no CCS, para inclusão do CNPJ da entidade tomadora de serviços de BaaS, bem como fornecer tal informação em novos relacionamentos.

4. Para essa finalidade, o leiaute do arquivo ACCS001 passará a admitir a tag CNPJTomadorServico no grupo Grupo_ACCS001_Pessoa, após a tag DtFim, quando a tag DtFim estiver presente, sendo que o novo campo deverá ser tratado como texto, terá oito caracteres quando preenchido e admitirá CNPJ numérico ou alfanumérico, conforme as regras de validação vigentes.

5. O processamento da nova tag observará as seguintes regras:

I - quando a tag estiver presente e preenchida, o CNPJ da entidade tomadora de serviços de BaaS será considerado para inclusão ou atualização, após validado e submetido à verificação do seu vínculo cadastral com a instituição prestadora de serviços de BaaS no Sistema de Informações sobre Entidades de Interesse do Banco Central (Unicad), nos termos do art. 10-G da Instrução Normativa BCB n° 330, de 24 de novembro de 2022, com redação dada pela Instrução Normativa BCB nº 754, de 1º de julho de 2026;

II - quando a tag estiver presente e vazia, a informação da entidade tomadora de serviços de Baas será removida do relacionamento; e

III - quando a tag não for informada, a informação atual não será alterada, isto é, permanecerá vazia ou manterá o CNPJ da entidade tomadora de serviços de BaaS já registrado.

6. A nova tag serve para complementar os dados atualmente reportados ao CCS, não substituindo o CNPJ ou o CPF da pessoa relacionada, nem a identificação da instituição prestadora de serviços de BaaS participante do CCS.

7. Os testes em ambiente de homologação observarão o seguinte cronograma:

I - dezembro de 2026: validação do novo leiaute XML e do XSD do ACCS001, recepção e processamento da tag CNPJTomadorServico e testes das situações de tag ausente, preenchida e vazia, ainda sem a consulta de vínculos no Unicad;

II - janeiro de 2027: testes funcionais das operações de inclusão, alteração e exclusão de relacionamentos, com ativação da consulta ao Unicad e do tratamento da rejeição aplicável quando o vínculo da entidade tomadora de serviços de BaaS com a instituição prestadora de serviços de BaaS não estiver registrado no Unicad; e

III - fevereiro de 2027: testes integrados de ponta a ponta, incluindo o processamento de arquivos com vários relacionamentos e entidades tomadoras de serviços de BaaS, geração dos arquivos de retorno, testes de regressão, volume e tratamento de indisponibilidade dos serviços de consulta.

8. As instituições participantes nos testes deverão utilizar CNPJs previamente cadastrados para homologação e massas de dados compatíveis com os cenários previstos.

9. O leiaute atualizado, o arquivo XSD, os exemplos de preenchimento, e as orientações para acesso serão disponibilizados no endereço https://www.bcb.gov.br/estabilidadefinanceira/comunicacaodados e https://www.bcb.gov.br/meubc/cadastroclientes, até 15 de dezembro de 2026.

10. Dúvidas e ocorrências relacionadas aos testes deverão ser encaminhadas por meio do canal ccs@bcb.gov.br, com a identificação da instituição participante, do arquivo remetido, da data e da hora do processamento e do cenário executado.

11. A alteração de leiaute de que trata esse Comunicado entrará em produção em 1º de abril de 2027.

12. Permanecerão inalterados os leiautes dos arquivos ACCS002, ACCS003 e ACCS009.

Brasília, 15 de dezembro de 2026.

Departamento de Atendimento Institucional

Glauce Maia Nonato Pires

Chefe de Unidade substituta

Departamento de Tecnologia da Informação

Caio Moreira Fernandes

Chefe de Unidade
