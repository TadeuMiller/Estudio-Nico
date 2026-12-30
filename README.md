# Estúdio Nico • Motor oficial v2

[Guia rápido](Guia_v2.md) · [Episódio da chuva](exemplos/chuva_completa) · [Composição e margens](Redes_v2.md) · [Regras visuais](Regras_visuais.md)

Para produzir a chuva no Ubuntu deste computador, execute

```bash
~/nico chuva
```

O comando produz dois vídeos, capa, textos, legendas e ZIP a partir do plano e da arte aprovados. A preparação de um tema novo começa com a pergunta no chat. O programa executa o plano localmente.

## Rodar a partir de uma cópia do GitHub

Na raiz do projeto, use Ubuntu ou WSL com Python 3.11 e suporte a ambientes virtuais. Instale os pacotes do sistema `ffmpeg` (inclui o FFprobe), `libcairo2`, `librsvg2-2` e `fonts-dejavu-core`. O repositório inclui a Montserrat Bold e a [licença da fonte](modelo/OFL-Montserrat.txt).

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./nico chuva --conferir
./nico chuva
```

As versões em [requirements.txt](requirements.txt) correspondem ao ambiente usado para produzir a chuva. O comando `./nico` funciona a partir desta pasta sem o atalho `~/nico`. A produção grava em `saidas/`. Para começar outro episódio, consulte o [fluxo de criação e aprovação](AGENTS.md).

## Arquivo da versão 1

[Leitor de planos v1](Plano_de_cena.md) · [Guia anterior](Tema_novo.md) · [Cenários](Cenarios.png)

O modelo independente aplica o mesmo padrão à prévia em PNG e à geração de quadros de vídeo. O projeto original em `~/EstudioNico` e o comando antigo `./nico` permanecem inalterados. As bibliotecas instaladas no ambiente Python do computador foram reutilizadas.

## Pranchas para aprovação

| Tema | Família | Material reaproveitado |
|---|---|---|
| [Eclipse solar](Eclipse_solar_modelo_global.png) | Espaço | Desenho programado da totalidade, fala 12 |
| [Máquina a vapor](Maquina_a_vapor_modelo_global.png) | Máquinas | Vetores da caldeira e da gotinha no instante de 22,1 s do protótipo, fala 4 |

A imagem mostra a segunda tela da fala 12 do roteiro de eclipse solar. O ponto amarelo representa o observador no lado da Terra voltado para o Sol. A vista de cima mostra o céu durante a totalidade. Na ilustração, larguras, distâncias, geografia e paisagem são esquemáticas. A sombra central foi destacada. A penumbra e a vista parcial ficaram para outras cenas. A paisagem é ilustrativa e não corresponde a uma observação geográfica calculada.

O módulo calcula as tangentes comuns externas aos discos do Sol e da Lua. Verifica se a região escura alcança a superfície e se a Lua tem tamanho aparente suficiente para cobrir o Sol no ponto escolhido. A descrição da [geometria do eclipse pela NASA](https://science.nasa.gov/eclipses/geometry/) orientou a divisão das duas vistas. Para a fala sobre proteção, consulte as [orientações de observação segura da NASA](https://science.nasa.gov/eclipses/safety/).

A máquina usa o arquivo de desenho `temas/vapor/caldeira.svg`. Na extração foram conferidos o comprimento da biela e a distância entre a haste e o pistão. O arquivo contém os vetores de uma única posição. A verificação local do arquivo usa sua soma SHA-256. Não há cópia do apresentador, do cenário da oficina ou do motor anterior no SVG.

## Como funciona a versão 1

`modelo/layout.py` é a fonte das dimensões. A prancheta lógica da cena continua com 1080 × 1460 unidades. A transformação comum reduz a cena para 81% e a centraliza sobre a área do apresentador. A altura do Nico passa de escala 0,57 para 1,105. A caixa de legenda mede 624 × 386 px. A largura da fonte pode ser ajustada em até 9% para manter pelo menos 65 px de altura nominal. O texto e os tempos aprovados são preservados.

- `modelo/cenarios.py` desenha céu, planos intermediários e primeiro plano uma camada por vez. O campo `familia` do JSON escolhe `espaco`, `natureza`, `maquinas`, `corpo_humano` ou `cotidiano`. A ausência desse campo seleciona cotidiano para compatibilidade. Um nome desconhecido gera um erro. A escolha editorial da família é feita durante a criação.
- `modelo/palco.py` e `modelo/tempo.py` fornecem prancheta, câmera, molduras, transições, rótulos e curvas de movimento.
- `modelo/leitura.py`, `fala_visual.py`, `gestos.py`, `desenho.py` e `rosto.py` concentram o encaixe da legenda, os nove rostos e a articulação pelo texto. O Nico fala visualmente e depois mantém um sorriso fechado por pelo menos 0,60 s. O vídeo continua sem áudio.
- `modelo/producao.py` e `conferencia.py` compõem desenho, Nico e texto pelo mesmo caminho e verificam o material.
- `temas/` contém apenas os elementos e as regras específicos dos episódios. As marcações da máquina permanecem em `testes/vapor.json`, sua localização de referência original.

## Reproduzir as prévias no Ubuntu

A execução foi verificada usando o Python já instalado no ambiente virtual do Estúdio Nico, com skia-python 144.1, NumPy 2.4.6 e as bibliotecas locais Cairo, librsvg e GObject. FFmpeg e FFprobe são necessários para a etapa de vídeo. Montserrat Bold acompanha o modelo.

```bash
cd "$(dirname "$(readlink -f ~/nico)")"
PY_NICO="$HOME/EstudioNico/.venv/bin/python"
"$PY_NICO" -I -B previa.py
"$PY_NICO" -I -B mostruario.py
"$PY_NICO" -I -B verificar.py
```

Os comandos atualizam os dois PNGs com o sufixo `_modelo_global`, o mostruário e os testes. O arquivo `Eclipse_solar_aprovacao.png` preserva a versão anterior para comparação.

## Validação e escopo

Na validação original das pranchas, os 15 testes passaram. As cinco famílias foram rasterizadas e comparadas. A troca em memória para natureza, nos dois temas, preservou as áreas amostradas do Nico e do texto. As 72 telas foram conferidas quanto a legibilidade e correspondência com o roteiro. Foram avaliadas as poses planejadas em 8.076 instantes. Os limites medidos, em pixels, foram x = 23–419 e y = 1226–1842 na máquina, e x = 23–411 e y = 1232–1842 no eclipse.

O diagnóstico cobre duas cenas ilustradas e seus planos de leitura. Os vídeos completos não foram renderizados com este layout. A conferência de MP4 só poderá ser confirmada de ponta a ponta nesta versão quando houver um episódio integral.

## Caminho anterior para pranchas em Python

Para um pacote de dados com arte em SVG, siga o [formato do plano de cena](Plano_de_cena.md) e execute `ler.py`. As instruções abaixo servem apenas para os exemplos anteriores de `previa.py`.

No JSON, cada grupo representa uma linha do roteiro aprovado. Cada tela traz o texto com `|` para sugerir quebras de linha, duração em segundos, palavras em destaque, expressão e alvo. Declare alvos como coordenadas da prancheta em `alvos`, ou use `aceno`, `olhar` e `publico`. Informe a família uma vez por plano.

A classe do tema fornece `cenas`, `conferir(inst)` e `desenhar(inst)`. O instante traz número do quadro, segundos, cena a partir de 1, cartão a partir de 0 e os progressos da cena e do cartão. Registre a amostra em `EXEMPLOS` de `previa.py`. O fluxo comum inclui o fundo, o apresentador e as legendas. A exportação com `exportar(plano, tema, caminho)` exige cobertura de todas as cenas. Os exemplos atuais não atendem a essa exigência.
