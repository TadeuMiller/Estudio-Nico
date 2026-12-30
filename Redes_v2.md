# Estúdio Nico • Vídeos verticais, versão 2

O [episódio completo da chuva](exemplos/chuva_completa/plano.json) tem 89 segundos, 17 cenas e 32 cartões. O roteiro aprovado acompanha o projeto. A gota foi ampliada, o encolhimento da poça foi acelerado e os feixes dourados indicam luz. O vapor permanece invisível. A [abertura de estudo](exemplos/chuva_v2/plano.json) permanece separada.

## Reprodução local

Use `~/nico chuva` para produzir o pacote. Consulte o [guia de uso](Guia_v2.md) para conferir uma edição ou preparar outros episódios. Para inspecionar um quadro com a área segura, na raiz do projeto no Ubuntu, indique um nome de arquivo novo.

```bash
~/EstudioNico/.venv/bin/python -B ler.py exemplos/chuva_completa/plano.json --quadro 33 --simular Margens.png
```

## Como escolher a composição

- `versao: 1` conserva o leitor de 1080 × 1460, a janela de detalhe, a legenda fixa e a exportação sem áudio. A etiqueta de retorno é `antes-da-v2`.
- `versao: 2` usa o mesmo formato de cenas, trilhas e relações. A `vista` principal tem 768 × 864 px em (120, 60), sem redução. O leitor recorta na borda do palco. Apenas extensões decorativas, como o contorno da lupa, podem passar pela faixa da interface. Coloque a ação principal entre y = 288 e 923 e observe o recuo da direita a partir de y = 840. Use grupos e trilhas de posição, escala e opacidade para alternar vistas. A janela vertical é exclusiva da v1.
- Em cada cartão, o leitor mede a ilustração aos 25%, 50% e 75% do tempo. Exige sucesso no meio e em pelo menos mais uma amostra. Os papéis `assunto` e `instrumento` juntos precisam alcançar 653 × 768 px e ocupar pelo menos 9% do palco. O assunto sozinho precisa preencher pelo menos 2% da área do palco dentro da zona protegida. Cenário, rótulos, apresentador, balão e peças de apoio ficam fora dessa conta.
- A cabeça e o boné ficam dentro das margens na escala 0,85. A conferência de pixels percorre todos os quadros para impedir que o apresentador ou o balão cubram a ilustração, ou que o gesto toque o balão. Os pés podem ficar sob os controles.
- A camada opcional `paisagem` é um grupo de decoração em 1080 × 1920, atrás da vista. As áreas de interface podem cobrir essa camada. Mantenha informações, ações e rótulos importantes na vista.
- O balão entra com deslocamento vertical suave. A borda passa gradualmente entre dourado para pergunta, coral para exclamação e verde-água para explicação. Os intervalos de cada palavra vêm das sílabas usadas pela boca. Cada posição é reservada antes da animação. A palavra acesa cresce até 6% em torno do centro. A frase fica inteira durante a pausa, com pelo menos 0,60 s para observação. O tamanho nominal mínimo é de 57 px. Na chuva, o cartão mais rápido tem 10 caracteres por segundo.
- Os cartões recebem o pulo sonoro automaticamente. Para outros eventos, inclua no plano, por exemplo, `"sons": [{"quadro":23, "tipo":"gota", "ganho":0.225}]`. Tipos permitidos são `pulo`, `gota` e `apito`. O áudio é gerado localmente por osciladores, envelopes e ruído com semente fixa. O apito pontua o convite. Não há voz, faixas musicais ou amostras de terceiros. A versão silenciosa e a sonorizada compartilham a imagem codificada.
- Para o episódio completo, encerrar com uma pergunta ou brincadeira que dispense comentários. Toda redução de roteiro deve ser mostrada antes de ser usada.

## Como a área de interface foi estimada

O [TikTok](https://ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads?lang=en) e o [Google](https://support.google.com/google-ads/answer/13547298?hl=en-GB) publicam orientações para anúncios verticais. A tabela usa medições em pixels dos modelos descritas pelo [Shotstack](https://shotstack.io/learn/vertical-video-safe-zones/) e pelo [AutoGenShorts](https://www.autogenshorts.com/tools/tiktok-safe-zone-checker). Para o Kwai adotei a referência independente do [Solion](https://solion.app/ferramentas/kwai/verificador-safe-zone) de 9%, 22%, 4% e 14%, arredondando as reservas para cima.

| Margens em 1080 × 1920 | Topo | Base | Esquerda | Direita até y = 840 | Direita depois |
|---|---:|---:|---:|---:|---:|
| TikTok | 240 | 660 | 120 | 120 | 300 |
| Shorts | 288 | 672 | 48 | 192 | 192 |
| Kwai, estimativa | 173 | 423 | 44 | 152 | 152 |
| Reserva comum | 288 | 672 | 120 | 192 | 300 |

O quadro de conferência gerado com `--simular` sombreia tudo que fica fora da interseção. A linha clara protege o desenho principal, o texto e o rosto. Pernas, parte do corpo e cenário podem ficar sob a interface. O contorno, os ícones e as anotações só aparecem no PNG. Posições dos ícones são ilustrativas. A versão do aplicativo, o formato de tela, a descrição expandida, a ampliação do texto e outras sobreposições podem alterar as áreas num post real.

## Conferência

O leitor verifica o tempo de leitura, a fala reconstituída, o fechamento da boca, a posição da área útil, do balão e do rosto. Compara o interior do balão decodificado, quadro a quadro, com a animação prevista. Verifica também dimensões, duração, quantidade de quadros, faixas e a semelhança do áudio AAC decodificado com a síntese. A revisão humana verifica o desenho dentro da vista, o sentido do movimento e a leitura no celular. O teste local não inclui publicação nas três redes ou avaliação com crianças.
