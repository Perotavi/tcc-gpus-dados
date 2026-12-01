# Base de dados de desempenho, eficiência energética e reconstrução de imagem em GPUs GeForce (2014–2026)

Material suplementar do Trabalho de Conclusão de Curso **Determinismo tecnológico e eficiência industrial: uma análise crítica sobre a obsolescência da otimização técnica**, Curso de Sistemas de Informação, Centro Universitário de Itajubá (FEPI).

**Autor:** Pedro Otávio Silva de Oliveira  
**Versão de referência:** 0.6  
**Data de corte da coleta:** 1º de dezembro de 2026  
**Situação:** base consolidada de dados secundários, parcialmente validada; resultados exploratórios. Não se trata de uma coleta experimental própria nem de um levantamento exaustivo da indústria.

## Objetivo

Investigar a evolução do desempenho, da eficiência energética e do custo-benefício das GPUs GeForce desktop de Maxwell a Blackwell, usando Maxwell–Pascal como marco referencial. O conjunto também permite estudar a reconstrução de imagem (SR), geração de quadros (FG/MFG), latência, comunicação comercial e requisitos oficiais de jogos. As observações foram compiladas de fontes públicas independentes e documentos oficiais, indicados nas tabelas e nos catálogos de fontes. AMD e Intel aparecem como controles auxiliares de tecnologias de renderização, não como parte da série histórica de hardware GeForce.

## Estrutura do repositório

```text
README.md
CITATION.cff
requirements.txt
.gitignore
SHA256SUMS.txt
gpus_v0_1/             entrada histórica recuperada da v0.2
gpus_v0_2/             conteúdo do ZIP original v0.2
gpus_v0_3/             expansão dos benchmarks e energia
gpus_v0_4/             SR, FG, latência e análise documental
gpus_v0_5/             expansão, preços e CPI-U validado
gpus_v0_6/             dados cumulativos de referência
resultados/            13 figuras, script e índices por bloco
versoes_anteriores/    ZIPs originais v0.2, v0.3, v0.4, v0.5 e v0.6
```

As pastas antigas são preservadas para rastreabilidade, não devem ser concatenadas à v0.6. A v0.1 foi recuperada do diretório `entrada_v0_1` dentro da v0.2; não foi encontrado um ZIP independente da v0.1. A v0.6 já contém as observações herdadas. A revisão dos gráficos não altera a versão dos dados.

## Evolução da coleta

| Versão | Registros históricos | Comparações históricas | Registros SR/FG/MFG |
|---|---:|---:|---:|
| 0.1 | 154 | 73 | — |
| 0.2 | 217 | 118 | — |
| 0.3 | 415 | 234 | — |
| 0.4 | 415 | 234 | 48 |
| 0.5 | 463 | 254 | 168 |
| 0.6 | 483 | 262 | 304 |

Contagens da documentação histórica; não representam experimentos independentes. Na versão 0.6 há ainda 35 comparações de energia, 32 registros de preços, 15 documentos NVIDIA e 43 perfis oficiais de requisitos de 16 jogos. Ver [manifesto](gpus_v0_6/manifesto_v06.json) e [controle metodológico](gpus_v0_6/controle_metodologia_v06.csv).

## Arquivos principais

| Arquivo em `gpus_v0_6/` | Conteúdo |
|---|---|
| `benchmarks_historicos_v06.csv` | Medições de desempenho, origem, GPU e condições publicadas. |
| `comparacoes_historicas_v06.csv` | Pares de GPUs e ganhos relativos; variantes e equivalência econômica. |
| `indices_x60_frametime_v06.csv` | Agregados da série x60, com e sem casos de VRAM/texturas sinalizados. |
| `sr_fg_mfg_raw_v06.csv` | FPS, percentis, latência e escala interna nominal quando identificada. |
| `dicionario_escalas_sr_v06.csv` | Escalas por versão e família de SR e referências das especificações. |
| `comparacoes_sr_escala_v06.csv` | Comparações intrabloco; distingue nativo vs. SR e escalas nominais iguais. |
| `comparacoes_sr_geracionais_v06.csv` | Comparações entre gerações sob SR, separadas do índice nativo. |
| `comparacoes_fg_mfg_novas_v06.csv` | Comparações de geração de quadros e latência. |
| `energia_pareada_registros_v06.csv` | Novos registros de FPS, potência e eficiência pareados. |
| `energia_pares_cumulativos_v06.csv` | 35 comparações de eficiência, com identificação das fontes. |
| `gpus_precos_v06.csv` | MSRP, correção monetária e variantes. CPI-U em `gpus_v0_5/cpi_u_validado_v05.csv`. |
| `corpus_nvidia_v06.csv` | Corpus documental; `corpus_nvidia_x60_v06.csv` destaca a classe x60. |
| `requisitos_aaa_piloto_v06.csv` | Piloto documental de requisitos; não corresponde ao sorteio previsto. |
| `auditoria_externa_x60_v06.csv` | Conferência da bateria retrospectiva x60. |
| `auditoria_aritmetica_historica_v06.csv` | Conferência aritmética de ganhos. |
| `dicionario_campos_v06.csv` | Definições de campos novos; demais campos são descritos nos README históricos e cabeçalhos. |
| `LEIA_ME_v06.txt` | Documentação detalhada de escopo e limitações. |

Os catálogos `gpus_v0_3/fontes.csv`, `gpus_v0_5/` e `gpus_v0_6/fontes_sr_novas_v06.csv`, além dos URLs nas tabelas, permitem localizar as publicações originais. Consulte cada fonte para verificar versão, preset, resolução, driver e método de medição. Os estudos de requisitos adicionais discutidos no capítulo 5 do TCC são documentados por suas próprias referências bibliográficas e não foram somados ao piloto de 16 títulos.

## Reproduzir os resultados

Requer Python 3.11 ou superior (dependências das figuras listadas em `requirements.txt`). Na raiz do repositório:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell (alternativa ao comando anterior):
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python resultados/gerar_comparativos.py
```

O script usa o diretório `gpus_v0_6/` relativo à sua localização e grava as 13 figuras e `indices_por_bloco.csv` em `resultados/`. Pode-se também passar o caminho de outra cópia da v0.6 como argumento. Não há coleta automática pela internet. A reprodução é dos cálculos e gráficos a partir dos dados reunidos, e não dos benchmarks físicos.

Para reconstruir os CSVs da v0.6 a partir da v0.5 e das transcrições incorporadas ao script, execute em uma **cópia de trabalho** (o comando sobrescreve saídas):

```bash
python gpus_v0_6/montar_v06.py
python resultados/gerar_comparativos.py
```

Não rode `sortear_aaa_validado.py` com a lista piloto ou o modelo de candidatos. O universo elegível deve ser enumerado, triado e auditado antes de qualquer sorteio; o script exige uma confirmação explícita. A semente proposta é 20261201. A amostragem não foi concluída.

## Como interpretar os dados

- CSVs da base em UTF-8 (em geral com BOM), delimitador vírgula e ponto decimal. Campo ausente não é zero. O CSV de resultados é UTF-8.
- Compare GPUs dentro do mesmo bloco, jogo, resolução, preset e condição de renderização. Não misture médias absolutas entre jogos ou fontes. Use razões e médias geométricas por grupo comparável. O índice por bloco separa fonte, par, segmento, VRAM, resolução e preset; `n` conta observações.
- O FPS médio não mede sozinho a consistência. `1000/FPS` é intervalo equivalente; P99/P99,8 derivados só são interpretáveis com a definição correspondente do percentil publicado. Não confundir com média dos 1% de quadros mais lentos ou com traço de frametime.
- Escala linear nominal `s` é a proporção por dimensão; a fração nominal de pixels é `s²`. Presets com nomes iguais podem utilizar escalas diferentes. Dos 304 registros, 217 têm escala nominal/declarada (inclui nativo) e 87 permanecem sem confirmação. Escala nominal não é medida efetiva; resolução dinâmica e versões do algoritmo interferem.
- FG/MFG: separar FPS apresentado de FPS-base; não dividir pelo multiplicador para estimar FPS-base. Separar métodos de medição da latência, e registrar Reflex quando disponível.
- Eficiência `FPS/W`; energia por quadro `W/FPS` em joules. Telemetria não equivale a medição elétrica externa. Não usar TDP no lugar de potência medida. Eficiência por quadro não comprova redução de consumo agregado nem efeito rebote.
- Preços reais em dólares de janeiro de 2026: `MSRP × CPI-U(jan/2026) / CPI-U(mês de lançamento)`. Tolerância de equivalência de preço de 10%; não representa preço brasileiro ou custo total de propriedade.

## Limitações e transparência

A integridade estrutural e a aritmética não substituem a conferência da publicação original. Parte dos dados antigos, variantes, datas, escalas e configurações de teste permanece provisória. Apenas 52 valores da bateria x60 foram reconferidos na v0.6, com 52 percentis acrescentados; existem ressalvas de VRAM/texturas. A cobertura de transições é desigual. Não há série sistemática de CPU Busy/GPU Busy nem traços de frametime para todos os testes. A amostragem probabilística de 55 jogos não foi concluída. A análise documental piloto demonstra ocorrências, não prevalência. As hipóteses A e C não foram confirmadas em toda a extensão prevista; os comunicados oferecem apoio qualitativo à B, com contrapontos. Os dados não provam negligência de otimização, obsolescência planejada ou Paradoxo de Jevons.

A compilação, estruturação, scripts e redação analítica contaram com assistência de IA generativa. Os dados provêm das fontes indicadas, e não de medições executadas pela IA; recomenda-se a conferência humana das transcrições, metadados e interpretações antes do depósito definitivo. O responsável acadêmico deve confirmar as condições de uso de cada fonte e aprovar a versão publicada.

## Citação

OLIVEIRA, Pedro Otávio Silva de. **Base de dados de desempenho, eficiência energética e reconstrução de imagem em GPUs GeForce (2014–2026)**. Versão 0.6. Itajubá, 2026. Conjunto de dados e scripts de análise. Material suplementar do TCC.

Citação no texto: `(Oliveira, 2026)`.

Após publicação: acrescentar à referência o endereço real da release v0.6 ou do commit específico e a data de acesso. O arquivo `CITATION.cff` oferece metadados para o recurso “Cite this repository” do GitHub. Cite também os veículos originais, principalmente ao discutir medições específicas.

## Publicação e direitos

Antes de tornar o repositório público, revisar os direitos de redistribuição dos dados de terceiros e confirmar a licença aplicável aos próprios scripts e à documentação com o autor/orientador. Não foi atribuída licença por decisão automática. Não há PDFs de artigos, cópias integrais de páginas ou conversas privadas neste pacote. Os arquivos históricos são incluídos como registros da pesquisa. O depósito ainda não foi publicado e não possui DOI ou URL definitiva.

Sugestão: criar um repositório GitHub chamado `tcc-gpus-dados`, enviar o conteúdo desta pasta (incluindo arquivos ocultos, se aplicável), criar uma release com tag `v0.6`, preferencialmente imutável, e manter o endereço dessa versão na referência. Se fizer correções nos dados posteriormente, criar nova versão sem apagar a anterior. `SHA256SUMS.txt` permite verificar os arquivos distribuídos; se alterar um arquivo, atualize os hashes na nova versão.
