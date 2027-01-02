# Estúdio Nico v2.1

[Guia de uma página](Guia_v2.md) · [Regras de produção](AGENTS.md) · [Composição e margens](Redes_v2.md) · [Chuva](exemplos/chuva_completa) · [Vapor](exemplos/vapor_completa) · [Continuidade](CONTINUIDADE.md)

No Ubuntu configurado, forneça uma pergunta curta entre aspas simples.

```bash
~/nico 'Como funciona um moinho de vento?'
```

No **modo automático**, o programa busca fontes, prepara um roteiro infantil, calcula a leitura, monta desenhos e movimentos, gera imagens para revisão independente e só exporta se as conferências passarem. Receba o pacote ou um diagnóstico de onde parou. A avaliação humana continua importante antes de publicar. A referência visual é a chuva. Um assunto novo pode exigir movimentos ou ilustrações que o leitor ainda não consegue representar.

No **modo por etapas**, acrescente `--por-etapas`. Acompanhe as instruções ao fim de cada parada. Para retomar, repita a pergunta com `--aprovar-roteiro` e depois `--aprovar-quadros`. A aprovação pessoal não desliga as verificações.

## Instalação

Use Linux ou WSL com Python 3.11 e suporte a ambientes virtuais, FFmpeg com FFprobe, librsvg, Cairo e fontes DejaVu. A Montserrat Bold e [sua licença](modelo/OFL-Montserrat.txt) estão incluídas. Na raiz do repositório, em um computador novo, execute uma vez

```bash
sudo apt install ffmpeg libcairo2 librsvg2-2 fonts-dejavu-core
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
ln -s "$PWD/nico" "$HOME/nico"
~/nico chuva --conferir
```

O atalho não deve substituir outro arquivo. Pode usar `./nico` diretamente. Para criar temas novos use o [Codex CLI oficial](https://developers.openai.com/codex/cli/) no Ubuntu. A versão testada é a 0.170.0. Com npm disponível, uma opção de instalação local é

```bash
npm install --prefix "$HOME/.local" -g @openai/codex@0.170.0
"$HOME/.local/bin/codex" login
"$HOME/.local/bin/codex" login status
```

Escolha [entrar pelo ChatGPT](https://developers.openai.com/codex/auth/). O comando exige Plus com cota incluída, saldo adicional zero e leitura das janelas de 5 h e semanal. Desligue a recarga automática na conta. Essa preferência não é confirmada pelo motor. Nenhuma chave é necessária. O uso do Codex consome a franquia da assinatura. O Nico não compra créditos, não recorre a cobranças por API e bloqueia geração quando não consegue validar o plano. Início com pelo menos 20% da semana, parada abaixo de 15% entre consultas. O saldo é uma leitura pontual do serviço. Uma consulta já em curso pode ultrapassar a reserva.

### Auxiliar da busca

Para temas novos, o Nico verifica se `codex-code-mode-host` é um arquivo executável na mesma pasta do `codex` escolhido. Verifica antes de abrir o cliente de cota e de contar a chamada. Se faltar, a produção para. O teste local de presença não confirma a versão, a conexão ou o resultado da busca.

Se necessário, obtenha o auxiliar oficial para Linux da mesma versão e arquitetura do seu Codex nas [distribuições do projeto](https://github.com/openai/codex/releases). Depois de extrair o executável com o nome `codex-code-mode-host`, na pasta extraída, use os comandos abaixo para a instalação em `~/.local/bin`. Se o erro indicar outro diretório, use o caminho exibido pelo Nico.

```bash
install -m 0755 -T ./codex-code-mode-host "$HOME/.local/bin/codex-code-mode-host"
test -f "$HOME/.local/bin/codex-code-mode-host" && test -x "$HOME/.local/bin/codex-code-mode-host" && echo "Auxiliar executável"
```

Os exemplos locais e o simulador dispensam os dois executáveis.

## Privacidade, limites e retomada

- O [cliente](modelo/criador.py) usa [codex exec](https://developers.openai.com/codex/noninteractive/) sem aprovações interativas, sandbox somente leitura, pasta isolada, sem shell do modelo e sem herdar chaves. Apenas a pesquisa habilita busca web. O verificador local abre as páginas em HTTPS. Se a busca integrada não estiver disponível, o Codex pode sugerir endereços institucionais. O Nico tenta abri-los e só aceita a seleção por número dos trechos realmente recuperados. Uma URL sugerida por si só não é evidência. As demais solicitações ainda precisam de conexão ao ChatGPT. Pergunta, trechos, referências, estilo e imagens a revisar podem ir ao serviço.
- A IA entrega dados. Apenas o programa local grava o episódio. A pesquisa exige trechos literais encontrados nas páginas e relacionados à pergunta. O filtro distingue verbos de abertura do assunto e lê o contexto da página. Ordena até 12 blocos por página, com até três frases contíguas e 400 caracteres por bloco extraído. Dá prioridade a indícios de causa e consequência. Títulos e palavras sugeridos pela IA não comprovam pertinência. Citações diretas têm limite de 420 caracteres. Se a pesquisa indicar traduções, a seleção precisa confirmá-las sem ver os pares sugeridos. O filtro exige a tradução do primeiro termo relevante e, se houver mais termos, outra correspondência distinta na frase que identifica o assunto. A citação permanece no idioma original. Esse critério pode recusar fontes boas, por exemplo quando usam sinônimos. As duas etapas podem usar o mesmo modelo e errar juntas. O verificador segue até cinco redirecionamentos HTTPS, validando cada destino. Agrupa as fontes pelo domínio registrável final (libpsl do Ubuntu, pacote libpsl5 ou libpsl5t64), nome institucional informado e nome do site quando disponível. Exige pelo menos dois grupos. Marcas diferentes da mesma instituição podem passar despercebidas.
- Durante a pesquisa, o Nico preserva páginas úteis entre tentativas, evita reabrir links inacessíveis e pede fontes que preencham as lacunas. Se a seleção recusou todos os trechos e receberia apenas as mesmas evidências, a produção para antes de repetir a chamada. Os limites anteriores continuam valendo. Atualizar o programa não zera as três correções de um trabalho interrompido.
- Cada cartão tem referências numeradas. A revisão recebe uma prancha por cartão com o primeiro quadro, o meio e o último quadro, além da capa, da direção e das evidências. Presença de palavras na fonte e um parecer de IA não garantem exatidão nem equivalem a assistir a todos os quadros em movimento.
- Os trabalhos ficam em `~/.local/state/estudio-nico/<identificador>/`. Consulte `fases.jsonl`, `estado.json`, `pesquisa.json`, `roteiro.json`, `desenhos.json`, `quadros/` e `parecer.json`. O registro de eventos não grava o texto da pergunta. Os materiais privados não devem ser publicados no Git. A nota e o comentário são locais. A comparação de histórico usa até dez estilos recentes, nota e aspectos do comentário, sem enviar o comentário inteiro.
- Quando a seleção fica vazia, `selecao-vazia-NN.json` conserva a numeração de páginas e os trechos enviados, na ordem original. Cada arquivo fica na pasta privada da pergunta, com permissão de leitura e escrita apenas para o dono. Nenhum desses arquivos entra no ZIP, no Git ou no registro de eventos. O número identifica a chamada. Os trechos continuam sendo dados de páginas externas.
- Uma produção por vez. O limite cumulativo por pergunta é de 14 chamadas criativas (a última é reservada à revisão) e três rodadas de correção por fase. Consultas de conta são separadas. Tempos máximos de 420 s por geração, 480 s por fase de consulta, 170 s por conferência de pesquisa ou texto, 900 s por montagem e 3.600 s por renderização e pacote. Retomar preserva os limites. Se um teto persistente for atingido, examine o diagnóstico em desenvolvimento.
- A [biblioteca inicial](biblioteca/catalogo.json) referencia desenhos e movimentos dos exemplos. Só `--nota N --aprovar` arquiva uma edição nova e registra suas peças. A seleção de peças pode reaproveitar SVGs. A duração e os movimentos de novos cartões são compostos a partir das indicações de direção. O motor não treina o modelo nem se reprograma durante a produção.

## Retomada e revisão de um episódio automático

Repita a pergunta original. O Nico confere a integridade da pesquisa, do roteiro e das peças. Quando a montagem está pronta, refaz as medições e as pranchas locais e pede o parecer sobre a versão atual. Uma revisão favorável pode bastar. Corrigir a arte exige espaço para a alteração e outro parecer. Corrigir o roteiro exige espaço também para adaptar a arte. A contagem continua cumulativa e para em 14. A revisão humana ainda acontece antes de publicar.

Um parecer com problemas pode gerar apenas um rascunho, em `saidas/rascunhos/`. Ele traz a marca permanente “EM REVISÃO” no MP4 e `Problemas.txt`. Se um reparo criar arte inválida, o rascunho mostra a última montagem tecnicamente válida recusada. O rascunho fica separado da entrega. Depois de assistir, você pode aprovar essa versão com `~/nico 'Sua pergunta?' --aprovar-rascunho NOME_DA_PASTA`. A aprovação humana fica no histórico privado. O comando reconfere o material e exporta um pacote limpo sem consulta ou publicação. Consulte o [guia](Guia_v2.md) para os detalhes. Sem montagem válida, evidências, autorização de cota ou segurança, o Nico pode parar com um diagnóstico.

O roteiro pode continuar uma frase entre cartões consecutivos. O motor confere a pontuação e sinais comuns de frase incompleta no final. A revisão avalia o sentido. O enquadramento automático reúne os limites vetoriais de toda a trajetória, com escala proporcional e estável durante o cartão. O recorte externo do palco continua ativo. A arte pode ser recusada se, mesmo enquadrada, não ocupar a área mínima. Planos manuais v2 com um grupo simples por cartão podem optar pela mesma câmera com `"enquadrar": true`.

### Projeção de luz no leitor v2

A camada abaixo calcula apenas feixe e sombra. Mantenha na composição a tela desenhada antes dela, a fonte e o objeto depois, com os mesmos canais. `largura` define a largura útil da tela (32 por padrão). O exemplo usa a sintaxe de um cartão do diretor. No plano v2 direto, a trilha usa segundos.

```json
{
  "trilhas": {"altura": {"chaves": [[0, 275], [1, 430]]}},
  "camadas": [
    {"arte": "superficie", "ancora": "tela"},
    {"projecao": {
      "fonte": [80, 430], "objeto": [366, "altura"], "raio": 54,
      "tela": [694, 42, 822], "feixe": [-28, 28]
    }},
    {"arte": "emissor", "ancora": "fonte"},
    {"arte": "corpo", "ancora": "objeto"}
  ]
}
```

O exemplo pressupõe três peças SVG. A posição de cada peça vinculada em `ancora` acompanha o ponto de emissão, o centro do objeto ou o centro da superfície. Os campos `x` e `y` da peça permitem deslocamentos fixos em pixels. Por exemplo, se a boca de uma lanterna fica 72 px à direita da origem do desenho, use `"x": -72` na peça vinculada à fonte. Mova os canais na projeção. No fluxo automático, se faltarem vínculos, a montagem para com um diagnóstico. Um reparo que só atualiza o efeito conserva as peças já vinculadas.

A tela recebe x, topo e base. Os ângulos são em graus a partir da horizontal na direção da tela, com valores positivos para baixo. Se omitir `feixe`, os limites da tela definem a abertura. Mantenha o objeto inteiro entre a fonte e a tela no eixo x. Use `raio` para um disco ou `perfil` com 3 a 32 vértices locais de um polígono simples. Os demais valores aceitam canais. A fonte pontual usa tangentes ao disco ou interseções com as arestas. Um `emissor` positivo indica a meia altura da fonte linear. O esquema usa 17 pontos para aproximar a penumbra, o que permite ilustrar a geometria de um eclipse sem simular a superfície curva de um planeta, fotometria ou escala astronômica.

A projeção só atua quando está descrita nos dados. O leitor não deduz os papéis físicos nem as profundidades de desenhos SVG antigos. Na retomada, a primeira revisão vê a arte salva. Em cenas de óptica que exigirem reparo, o diretor recebe instruções para usar a projeção calculada.

## Saída e testes

Em `saidas/`, cada edição tem vídeo 1080 × 1920 com efeitos próprios, cópia sem faixa de áudio, PNG, textos de publicação e fontes, legendas SRT e o ZIP dos seis arquivos. Não há música, voz nem publicação automática. Use `--saida CAMINHO` para outro destino. Uma nova versão não sobrescreve as anteriores. Para produzir sem Codex use `~/nico chuva` ou `~/nico vapor`. Veja [os cortes do vapor](Vapor_alteracoes.md).

Para verificar o programa, na raiz do projeto com o ambiente ativo, rode

```bash
for teste in verificar.py verificar_leitor.py verificar_oficial.py verificar_automatico.py verificar_pacote_simulado.py; do
  python -I -B "$teste" </dev/null || break
done
```

Os testes não iniciam geração real. O último testa com materiais sintéticos de 66 segundos a entrega normal, o rascunho marcado e a exportação após uma aprovação humana simulada. A versão anterior segue preservada no [formato v1](Plano_de_cena.md) e o motor antigo em outro diretório não é alterado.
