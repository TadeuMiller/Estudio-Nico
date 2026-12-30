# Plano de cena do Estúdio Nico · versão 1

Um pacote é uma pasta com um `plano.json` e o SVG indicado em `arte`. O nome da pasta é livre. O leitor não consulta a internet, não procura imagens por palavra e não importa módulos do pacote. O autor entrega a arte já separada em peças e escolhe as relações e os tempos. A leitura e a renderização usam a mesma linha do tempo do primeiro ao último quadro.

## Como usar no Ubuntu deste computador

Na pasta do modelo independente, use o Python com Skia e NumPy já instalado. A renderização também depende das bibliotecas Cairo e librsvg do sistema, das fontes do modelo, do FFmpeg e do FFprobe. O comando antigo continua separado.

```bash
cd "$(dirname "$(readlink -f ~/nico)")"
PY="$HOME/EstudioNico/.venv/bin/python"
"$PY" -I -B ler.py exemplos/vapor/plano.json
"$PY" -I -B ler.py exemplos/vapor/plano.json --imagem quadro.png --quadro 330
"$PY" -I -B ler.py exemplos/vapor/plano.json --saida Minha_previa.mp4
```

Sem opção de saída, o leitor percorre o plano e confere o estado, as camadas e as regras de todos os quadros. A opção de imagem rasteriza um quadro específico. O MP4 tem 1080 × 1920, H.264, 30 quadros por segundo e nenhuma faixa de áudio. Escolha arquivos de saída novos. O exportador confere o formato, a duração, as margens do Nico e a região das legendas em todos os quadros decodificados.

## Campos do plano

| Campo | Conteúdo |
|---|---|
| `versao`, `titulo`, `familia`, `arte` | Versão 1, nome, cenário do modelo e nome de um SVG na mesma pasta. Famílias disponíveis incluem `maquinas` e `cotidiano`. |
| `nota` | Campo opcional para identificar a origem ou simplificação do exemplo. |
| `cenas` | Lista em ordem de apresentação. Cada cena tem `id`, `objetivo`, `texto` e `cartoes`. Os objetos continuam nas trocas de cena. |
| `alvos` | Pares de coordenadas da prancheta 1080 × 1460 para orientar o Nico. Os gestos `aceno`, `olhar` e `publico` já existem. |
| `trilhas` | Canais numéricos que mudam durante o trecho. |
| `relacoes` | Lista ordenada de posições e ângulos derivados. Cada nome é definido uma única vez. |
| `grupos` | Lista de composições nomeadas, desenhadas em camadas de trás para a frente. |
| `vista` | Identificador do grupo principal. |
| `janela` | Detalhe opcional com duas vistas do mesmo estado. |
| `conferencias` | Condições que precisam ser verdadeiras antes de exportar. Pode ser uma lista vazia. |

### Texto e tempo

Cada cartão contém `texto`, `quadros` inteiros, `destaque` com as palavras destacadas, `rosto` de [expressoes.json](modelo/expressoes.json) e `alvo`. A soma dos quadros determina a duração. O primeiro quadro tem índice zero. A concatenação dos cartões deve reproduzir o texto da cena exatamente, tratando a barra vertical como espaço. A barra sugere uma quebra de linha. O modelo pode ajustar a quebra para caber na caixa.

O ritmo normal é de até 9 caracteres por segundo, no mínimo 60 quadros por cartão e até 10 palavras. O único outro ritmo aceito, `referencia`, admite até 10 caracteres por segundo para reproduzir material com tempo já fixado. Foi indicado explicitamente no trecho de 20 segundos.

O Nico articula o texto sem gerar áudio. O modelo comum estima sílabas, tonicidade e pausas pela grafia em português. A barra vertical equivale a um espaço. Cada cartão tem um movimento próprio que termina em sorriso fechado por pelo menos 18 quadros, com a legenda visível até a troca. Os planos existentes herdam a regra sem campos adicionais. Números são interpretados algarismo por algarismo para estimar as poses. Siglas, nomes próprios e palavras estrangeiras podem ter pronúncia diferente da estimada.

### Movimento

Uma propriedade numérica pode ser um número, o nome de um canal ou uma lista de três valores. Assim, `["posicao",2,-10]` dobra o valor de `posicao` e subtrai 10. O canal `tempo` mede segundos. A origem fica no alto à esquerda, y cresce para baixo e o giro positivo é horário.

Cada trilha fornece `chaves` em ordem estritamente crescente, a partir de zero. Os pares representam segundo e valor. A curva `suave` desacelera nas extremidades. A curva `linear` mantém a velocidade entre as chaves. A curva `degrau` muda no exato instante da próxima chave. A curva `tangentes` usa trios com uma velocidade adicional em unidades por segundo para interpolação cúbica. O último valor permanece até o fim.

| Relação | Dados e resultado |
|---|---|
| `orbita` | `id`, `centro` em x e y, `raio`, `angulo`. Produz `id.x` e `id.y`. |
| `guia` | `id`, nome de um `ponto` calculado, altura `y`, `distancia` fixa e `lado` igual a −1 ou 1. Produz `id.x`, `id.y` e `id.angulo` na direção do ponto. Se a distância não alcançar a guia horizontal, o leitor interrompe a produção. |

### Desenhos, destaques e câmera

O SVG é uma biblioteca estática com uma raiz `svg` no espaço de nomes SVG e um único `defs`. Cada filho direto tem um identificador. Peças são grupos `g` com o pivô na origem local. Gradientes lineares e máscaras `clipPath` podem ser compartilhados. O [leitor de peças](modelo/pecas.py) lista os elementos e atributos permitidos. Use cores hexadecimais com seis algarismos. Imagens externas, código e eventos não são aceitos.

Cada grupo no JSON contém `id` e `camadas`. Uma camada mostra uma `arte`, um `grupo` declarado anteriormente ou um `rotulo`. As propriedades opcionais são `x`, `y`, `giro`, `escala`, `alfa` de zero a um e `recorte` definido no espaço do grupo pai. Os rótulos aceitam `cor`, `tamanho` e `ligacao` com pontos locais, começando pelo alvo.

Uma arte admite `percurso` para repetir um símbolo. Em `pontos`, o primeiro par define o início. Cada segmento contém duas coordenadas para uma reta, quatro para uma curva quadrática ou seis para uma cúbica. `fase` mede a distância percorrida e `passo` é o espaçamento. `tamanho` altera o símbolo sem deslocar a trajetória. `orientar` acompanha a tangente por padrão. `crescer` acrescenta escala proporcional ao avanço.

A janela recebe os grupos `a` e `b`, o canal `mistura` de zero a um e uma `escala` opcional. A transição do modelo comum conserva as duas vistas inteiras. A escala e o deslocamento de cada aproximação ficam nas camadas. Uma única geometria pode ser usada várias vezes, inclusive na vista principal.

### Conferências e limites

Cada regra tem um `nome`, uma `soma` de valores e dois `limites` inclusivos. O intervalo opcional `quadros` inclui o início e exclui o fim. Para exigir igualdade, use dois limites iguais. O leitor também rejeita referências ausentes, grupos fora de ordem, chaves JSON repetidas e falas divergentes.

Execute `"$PY" -I -B verificar_leitor.py` e `"$PY" -I -B verificar.py` para os testes de entrada, movimento e regressão. Os exemplos são descobertos no disco. O primeiro conjunto também rasteriza o início de cada cartão.

Esta versão cobre os movimentos e vistas exigidos pelo trecho. A verificação matemática só alcança as condições declaradas. A clareza, o sentido das setas, o desenho, o enquadramento e o conteúdo ainda precisam de revisão visual e editorial. O leitor não escreve roteiros, não cria desenhos automaticamente e não converte os arquivos de temas antigos.
