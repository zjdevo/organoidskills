# OrganoidSkills

Uma coleção de habilidades que permite à IA interpretar e analisar imagens e dados de imagem de organoides para a pesquisa científica.

[Acessar o site](https://zjdevo.github.io/organoidskills/)

[简体中文](README.md) | [English](README_EN.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Deutsch](README_DE.md) | **Português (Brasil)** | [日本語](README_JA.md) | [한국어](README_KO.md)

OrganoidSkills reúne habilidades do Codex para pesquisa de organoides com base em evidências e ferramentas locais de análise de imagens. O projeto mede estruturas candidatas em imagens de microscopia e ajuda a avaliar identidade tecidual, maturidade e função usando a origem das amostras, marcações, expressão gênica, atlas de referência e ensaios funcionais.

## Habilidades do Codex

Abra o projeto no Codex e acione `$organoid-analysis` quando a origem tecidual for desconhecida ou quando a análise envolver vários tecidos. Há também seis habilidades especializadas.

| Habilidade | Foco da análise |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | Região intestinal, estrutura epitelial e linhagens celulares |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | Modelos semelhantes a hepatócitos, a colangiócitos e modelos mistos |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | Prosencéfalo dorsal e córtex, progenitores, estresse e comparação com atlas |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | Segmentos do néfron, sistema coletor e populações celulares fora do alvo |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | Linhagens das vias aéreas e dos alvéolos e evidências funcionais |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | Evidências de linhagens ductais, acinares e endócrinas e de origem tumoral |

As habilidades usam imagens, máscaras, metadados e resultados de marcação, qPCR, mapeamento de células individuais ou ensaios funcionais. As conclusões registram as evidências por amostra e os controles que faltam. As instruções das habilidades, as matrizes de evidências e o índice bibliográfico estão em chinês. [Critérios de evidência](.agents/skills/organoid-analysis/static/core/evidence.md) · [Índice bibliográfico](.agents/skills/organoid-analysis/references/literature-index.md) · [Modelo de relatório](.agents/skills/organoid-analysis/references/report-template.md)

## Instalação e análise de imagens

Execute os comandos no PowerShell a partir da raiz do projeto. Eles usam Python 3.12 e as versões de dependências fixadas em `uv.lock`. O download do modelo 2D tem cerca de 2 MB e é verificado pelo hash SHA-256. O modelo é necessário para a segmentação automática em 2D.

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- **Campo claro em 2D.** Aceita PNG, JPEG e TIFF ou OME-TIFF de plano único. Forneça a calibração com `--spacing-um X,Y`. O modelo OrganoID usa por padrão um limiar de 0,5 para o primeiro plano. `--min-size` é expresso em pixels da imagem original. `--min-focus` recebe um limiar de foco definido para as condições de aquisição. [Estudo do OrganoID](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- **Fluorescência em 3D.** Aceita pilhas TIFF ou OME-TIFF de microscopia confocal ou de folha de luz. O canal selecionado precisa mostrar toda a estrutura e os eixos X, Y e Z precisam estar calibrados. Os índices de série, canal e tempo começam em zero. Use `--axes ZYX` quando os eixos do TIFF forem ambíguos e `--spacing-um X,Y,Z` para informar uma calibração ausente.
- O processamento 3D aplica suavização em escala física, limiarização por Otsu e rotulagem de componentes conexos. Use `--threshold`, `--min-size` e, opcionalmente, `--seed-prominence-um` para ajustar a segmentação. O volume da máscara é o número de voxels rotulados multiplicado pelo volume de um voxel. Confira contatos, objetos separados pelo algoritmo e cavidades nas sobreposições. [Estudo do 3DCellScope](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- Máscaras importadas precisam estar alinhadas pixel a pixel com o plano ou volume selecionado. Inteiros positivos identificam as instâncias e zero representa o fundo. Use `--mask-kind binary` para rotular os componentes conexos de uma máscara binária.

## Processamento em lote

Informe um diretório em `--input`. Com `--samples samples.csv`, o programa seleciona as imagens listadas no arquivo e associa seus metadados. Os caminhos das imagens são relativos ao diretório de entrada ou à pasta da imagem quando há um único arquivo. Os caminhos das máscaras são relativos ao CSV. Seletores e espaçamentos preenchidos por linha têm prioridade sobre as opções globais e precisam ser compatíveis com os metadados da imagem. `--mask-dir` associa máscaras TIFF ou PNG pelo nome do arquivo sem a extensão.

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

## Resultados e revisão

Cada execução precisa de um diretório de saída novo ou vazio. Se houver falha em um campo de visão, o programa registra o erro, processa os demais campos e retorna um código diferente de zero.

| Saída | Conteúdo |
|---|---|
| `fields.csv` | Contagens, calibração, avisos e erros por campo |
| `objects.csv` | Identificadores, coordenadas, medidas 2D ou volumes das máscaras 3D |
| `field-*/labels.ome.tif` | Rótulos inteiros de instâncias na grade original |
| `field-*/overlay*.png` | Contornos 2D ou cortes YX, ZX e ZY em escala física |
| `run.json` | Hashes das entradas, eixos, calibração, parâmetros, software e caminhos de saída |

Os avisos incluem contato com a borda, objetos que podem estar encostados, baixo contraste, campos vazios e foco insuficiente quando há um limiar definido. Revise as sobreposições e compare com anotações de imagens adquiridas em condições equivalentes.

## Validação

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

O CSV de avaliação usa as colunas `prediction,reference,domain`. As duas primeiras contêm caminhos relativos ao CSV e a terceira identifica o domínio. Informe `reference_kind=binary` para uma referência binária. A correspondência usa IoU ≥ 0,5 por padrão e gera F1 por objeto, IoU dos pares, erro de contagem, Dice e erro relativo de tamanho por domínio.

Com os parâmetros padrão, o modelo 2D obteve F1 por objeto de 0,574 em 12 campos anotados de organoides intestinais humanos. Em dois grupos de quatro campos de organoides cerebrais, obteve 0,087 e 0,000. Para essas condições, use máscaras revisadas manualmente ou validadas com dados locais. O fluxo 3D foi testado em exemplos públicos de cólon e pâncreas. Ainda são necessárias anotações 3D independentes de organoides inteiros para avaliar a precisão do volume. [Dados, parâmetros e etapas de reprodução em chinês](validation/README.md)
