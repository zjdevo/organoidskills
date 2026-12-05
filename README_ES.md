# OrganoidSkills

Una colección de habilidades que permite a la IA interpretar y analizar imágenes y datos de imagen de organoides para la investigación científica.

[Visitar el sitio web](https://zjdevo.github.io/organoidskills/)

[简体中文](README.md) | [English](README_EN.md) | **Español** | [Français](README_FR.md) | [Deutsch](README_DE.md) | [Português (Brasil)](README_PT_BR.md) | [日本語](README_JA.md) | [한국어](README_KO.md)

OrganoidSkills reúne habilidades de Codex para la investigación de organoides basada en evidencia y herramientas de análisis local de imágenes. Mide estructuras candidatas en imágenes de microscopía y ayuda a evaluar su identidad tisular, madurez y función a partir del origen de las muestras, la tinción, la expresión génica, los atlas de referencia y los ensayos funcionales.

## Habilidades de Codex

Abre el proyecto en Codex e invoca `$organoid-analysis` si el origen tisular es desconocido o si trabajas con varios tejidos. También hay seis habilidades especializadas.

| Habilidad | Enfoque |
|---|---|
| [`organoid-intestine`](.agents/skills/organoid-intestine/SKILL.md) | Región intestinal, estructura epitelial y linajes celulares |
| [`organoid-liver`](.agents/skills/organoid-liver/SKILL.md) | Modelos de tipo hepatocito, de tipo colangiocito y mixtos |
| [`organoid-brain`](.agents/skills/organoid-brain/SKILL.md) | Prosencéfalo dorsal y corteza, progenitores, estrés y comparación con atlas |
| [`organoid-kidney`](.agents/skills/organoid-kidney/SKILL.md) | Segmentos de la nefrona, sistema colector y poblaciones celulares no previstas |
| [`organoid-lung`](.agents/skills/organoid-lung/SKILL.md) | Linajes de las vías respiratorias y alveolares, y evidencia funcional |
| [`organoid-pancreas`](.agents/skills/organoid-pancreas/SKILL.md) | Evidencia de linajes ductales, acinares y endocrinos y del origen tumoral |

Las habilidades admiten imágenes, máscaras, metadatos de las muestras y resultados de tinción, qPCR, análisis de célula única o ensayos funcionales. Las conclusiones indican la evidencia disponible por muestra y los controles que faltan. Las instrucciones de las habilidades, las matrices de evidencia y el índice bibliográfico están en chino. [Criterios de evidencia](.agents/skills/organoid-analysis/static/core/evidence.md) · [Índice bibliográfico](.agents/skills/organoid-analysis/references/literature-index.md) · [Plantilla de informe](.agents/skills/organoid-analysis/references/report-template.md)

## Instalación y análisis de imágenes

Ejecuta los comandos desde la raíz del proyecto en PowerShell. Se usa Python 3.12 con las versiones fijadas en `uv.lock`. El modelo 2D ocupa unos 2 MB y su descarga se verifica mediante SHA-256. Se necesita para la segmentación automática 2D.

```powershell
uv sync --locked --python 3.12
uv run --locked organoids setup-model
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --out .\runs\field01
uv run --locked organoids analyze --mode fluorescence-3d --input .\data\stack.ome.tif --channel 1 --out .\runs\stack
uv run --locked organoids analyze --mode brightfield-2d --input .\data\field01.tif --mask .\data\field01-labels.tif --out .\runs\measured
```

- **Campo claro 2D.** Admite PNG, JPEG y archivos TIFF u OME-TIFF de un solo plano. Indica la calibración con `--spacing-um X,Y`. El modelo usa un umbral de primer plano de 0,5 por defecto. `--min-size` se expresa en píxeles de la imagen original. `--min-focus` admite un umbral de enfoque elegido para las condiciones de adquisición. [Estudio de OrganoID](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645660/)
- **Fluorescencia 3D.** Admite pilas TIFF u OME-TIFF de microscopía confocal o de lámina de luz. El canal elegido debe mostrar la estructura completa y se requiere calibración en X, Y y Z. Los índices de serie, canal y tiempo empiezan en cero. Usa `--axes ZYX` si los ejes del TIFF son ambiguos y `--spacing-um X,Y,Z` para aportar la calibración que falte.
- En 3D se aplica suavizado a escala física, umbralización de Otsu y etiquetado de componentes conexos. `--threshold`, `--min-size` y la opción `--seed-prominence-um` ajustan la segmentación. El volumen se calcula multiplicando el número de vóxeles etiquetados por el volumen de un vóxel. Revisa contactos, objetos divididos y cavidades en las superposiciones. [Estudio de 3DCellScope](https://pmc.ncbi.nlm.nih.gov/articles/PMC12165853/)
- Las máscaras importadas deben coincidir píxel a píxel con el plano o volumen elegido. Los enteros positivos identifican instancias y el cero representa el fondo. Usa `--mask-kind binary` para etiquetar los componentes conexos de una máscara binaria.

## Procesamiento por lotes

Pasa un directorio a `--input`. Con `--samples samples.csv` se procesan las imágenes enumeradas en el CSV y se asocian sus metadatos. Las rutas de las imágenes son relativas al directorio de entrada o al directorio de la imagen si se procesa un solo archivo. Las rutas de las máscaras son relativas al CSV. Los selectores y el espaciado indicados en cada fila prevalecen sobre las opciones globales y deben ser compatibles con los metadatos de la imagen. `--mask-dir` permite asociar máscaras TIFF o PNG por nombre de archivo sin extensión.

```csv
image,sample_id,donor_id,line_id,batch_id,well_id,timepoint,species,source,organ_hint,axes,series,channel,time,spacing_um,mask,mask_kind
field01.tif,S01,D01,,B02,A01,day21,human,tissue,intestine,,,,,"0.65,0.65",masks/field01.tif,labels
```

## Resultados y revisión

Cada ejecución requiere un directorio de salida nuevo o vacío. Si falla un campo, se registra el error, se procesan los demás y el comando devuelve un estado distinto de cero.

| Archivo | Contenido |
|---|---|
| `fields.csv` | Recuentos, calibración, avisos de revisión y errores por campo |
| `objects.csv` | Identificadores, posiciones, mediciones 2D o volúmenes de máscaras 3D |
| `field-*/labels.ome.tif` | Etiquetas enteras de instancias en la rejilla original |
| `field-*/overlay*.png` | Contornos 2D o cortes YX, ZX y ZY a escala física |
| `run.json` | Hashes de entrada, ejes, calibración, parámetros, software y rutas de salida |

Los avisos señalan contactos con el borde, objetos que pueden tocarse, poco contraste, campos vacíos y desenfoque cuando se indica un umbral. Revisa las superposiciones y compáralas con anotaciones de imágenes tomadas en condiciones equivalentes.

## Validación

```powershell
uv run --locked pytest
uv run --locked organoids benchmark --pairs .\pairs.csv --out .\runs\benchmark.json
```

El CSV de evaluación usa las columnas `prediction,reference,domain`. Las dos primeras contienen rutas relativas al CSV y la tercera identifica el dominio. Indica `reference_kind=binary` para una referencia binaria. La coincidencia usa por defecto IoU ≥ 0,5 y genera F1 por objeto, IoU de las coincidencias, error de recuento, Dice y error relativo de tamaño por dominio.

Con los parámetros predeterminados, el F1 por objeto fue de 0,574 en 12 campos de organoides intestinales humanos anotados, y de 0,087 y 0,000 en dos grupos de cuatro campos de organoides cerebrales. Para estas condiciones, usa máscaras revisadas manualmente o validadas con datos locales. El flujo 3D se probó con ejemplos públicos de colon y páncreas. Todavía se necesitan anotaciones 3D independientes del organoide completo para evaluar la exactitud del volumen. [Datos, parámetros y pasos de reproducción en chino](validation/README.md)
