# Estúdio Nico • Instruções para novos episódios

Estas instruções valem para todo o repositório do motor oficial v2. Consulte o [guia de uso](Guia_v2.md) e as [regras de composição para redes](Redes_v2.md). Preserve o motor antigo em `~/EstudioNico` e os episódios aprovados.

## Atualização do GitHub

Sempre que concluir uma melhoria ou correção no motor, rode as conferências aplicáveis, revise as alterações e faça o commit. Envie a mudança para a branch `main` do [Estúdio Nico no GitHub](https://github.com/TadeuMiller/Estudio-Nico) com `git push origin main`, sem esperar outro pedido do usuário.

Escreva as mensagens dos commits em português brasileiro, de forma natural e direta. Diga o que mudou e, quando for útil, explique o motivo. Um exemplo é “Ajusta o gesto do Nico para a mão não cobrir o balão”.

Confirme que o commit chegou ao GitHub e entregue o link ao usuário. Se o envio falhar, preserve o commit local, informe o que ficou pendente e não force o envio.

## Referência de qualidade

Use [Como a chuva se forma?](exemplos/chuva_completa/) como referência. O episódio completo tem 89 segundos, 17 cenas e 32 cartões. Compare o [roteiro](exemplos/chuva_completa/roteiro.txt), o [plano](exemplos/chuva_completa/plano.json), os [desenhos](exemplos/chuva_completa/pecas.svg) e as [fontes](exemplos/chuva_completa/Fontes_e_licencas.txt).

A chuva começa com uma poça e volta a ela no final. Quando o Nico pergunta por que não chove logo, a lupa mostra as gotinhas, as setas mostram o ar subindo e duas gotas se juntam antes de a maior cair. A ampliação é indicada e o vapor invisível continua invisível. Em cada tema, escolha uma situação que permita à criança **ver a causa, acompanhar a mudança e prever o resultado**. Adapte os desenhos e o número de cenas à pergunta.

## Fluxo de um tema novo

1. **Receba a pergunta no chat.** Só a pergunta basta. A IA prepara a pesquisa, o roteiro, a arte e a direção. O comando local produz o episódio a partir desses materiais.
2. **Pesquise e escreva.** Consulte fontes públicas gratuitas, dando preferência a instituições especializadas e fontes primárias. Associe cada explicação à fonte que a sustenta. Registre título, instituição, link, trecho ou intervalo do vídeo, créditos e licenças. Se faltar evidência, explique a lacuna. Nunca invente fatos, referências ou permissões de uso.
3. **Peça aprovação do roteiro no chat.** Mostre falas, fontes, simplificações e duração estimada antes de desenhar. Preserve o texto aprovado. Se precisar cortar ou mudar o sentido, mostre o antes e o depois e aguarde aprovação.
4. **Prepare a arte e o plano.** Crie uma pasta própria em `exemplos/` com `roteiro.txt` (uma fala por linha), `pecas.svg`, `plano.json` v2, `edicao.json`, `Publicacao.txt` e `Fontes_e_licencas.txt`. Cadastre um nome curto em [catalogo.json](catalogo.json). Use os movimentos e o layout comuns. Se faltar um movimento, explique a limitação antes de mudar o leitor.
5. **Mostre a composição no chat.** Apresente um quadro de cada tipo de cena e a simulação da área segura. Demonstre uma ação difícil em movimento quando necessário. Aguarde a aprovação visual antes do vídeo completo, salvo orientação expressa do usuário. Respeite aprovações já dadas.
6. **Confira, produza e entregue.** Revise o episódio completo e entregue o pacote para aprovação final. Informe o que foi testado e o que ficou pendente. A publicação nas redes cabe ao usuário.

## Padrão aprovado para todos os temas

- **Público infantil.** Use português brasileiro simples, frases curtas e precisão científica. Explique termos necessários pelo que a criança vê. Responda à pergunta principal em uma sequência de causas e consequências. Termine com uma brincadeira ou previsão que dispense comentários.
- **Duração e leitura.** Produza de **65 a 90 segundos**, em 1080 × 1920 a 30 fps. Mostre a pergunta e uma ação curiosa nos primeiros 3 segundos. A cada poucos segundos, faça uma mudança útil à explicação. Reserve tempo para ler e observar, com pelo menos 0,60 s de pausa ao fim de cada cartão.
- **Desenho grande.** Reserve o palco superior de 768 × 864 px, cerca de 45% da altura do vídeo. A ilustração deve ocupar pelo menos 85% da largura segura. O leitor exige no mínimo 653 × 768 px nas amostras aprovadas. Mantenha o assunto visível mesmo sem cenário ou rótulos. Conserve as peças entre cenas e use zoom, destaques e relações de movimento para explicar o que acontece.
- **Nico visível.** Mantenha a escala comum de 0,85, já ampliada em 25%. Nico reage e aponta abaixo do desenho. A boca acompanha as palavras e fecha na pausa. O balão aponta para ele, com texto de pelo menos 57 px e destaque suave sem deslocar as outras palavras. Evite contato entre gestos e balão.
- **Área segura.** Proteja cabeça, rosto, boné, balão, rótulos e ação principal. Em [modelo/layout.py](modelo/layout.py), a região comum vai de y = 288 a 1248 e de x = 120 a 888, com limite direito em 780 abaixo de y = 840. Pernas, pés e cenário podem entrar na faixa inferior. Se Nico ou o balão cobrir a explicação, pare e avise. Nunca encolha o desenho para fazê-los caber. As margens simulam TikTok, Shorts e Kwai e precisam de conferência no celular.
- **Custo zero.** Use recursos locais e pesquisa pública gratuita. Não use APIs pagas, serviços de voz ou recursos que exijam cobrança. Gere efeitos discretos por código, sem narração, música, gravações externas ou marca d'água. Entregue também uma versão sem faixa de áudio.

## Conferência e entrega

No Ubuntu, substitua `chuva` pelo nome cadastrado para o novo tema. O primeiro comando confere o plano. O segundo produz uma edição nova em `saidas/`.

```bash
~/nico chuva --conferir
~/nico chuva
```

- Verifique a duração, a leitura, o encaixe e a correspondência entre cada cartão e o desenho em movimento. Confira se a resposta é compreensível sem som. Não enfraqueça as verificações para aprovar uma cena.
- Se mudar o motor comum, rode `verificar.py`, `verificar_leitor.py` e `verificar_oficial.py` conforme o [guia](Guia_v2.md). Confira novamente a chuva como referência de regressão.
- Entregue os dois MP4 com a mesma imagem, capa, legendas SRT, título, descrições e hashtags por rede, fontes e licenças, além do ZIP. Preserve as edições anteriores. Mantenha chaves, dados pessoais e arquivos de saída fora do Git.
