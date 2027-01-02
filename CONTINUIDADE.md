# Estúdio Nico • Continuidade do desenvolvimento

Leia AGENTS.md, este arquivo e o histórico da main antes de continuar. Nunca grave aqui perguntas privadas, dados de conta ou chaves. Atualize o registro a cada bloco e faça commits pequenos em português. A produção de um episódio não envia nada ao GitHub.

## 1. Proteção de cota e simulação

Concluído. O CLI oficial Linux 0.170.0 funciona em `~/.local/bin/codex` com login ChatGPT. O protocolo de conta respondeu sem iniciar geração. Os cinco testes iniciais de `verificar_automatico.py` passaram com rede bloqueada. Exigir Plus, saldo adicional zero e duas janelas conhecidas. Iniciar geração com pelo menos 20% da semana, parar abaixo de 15% e avisar quando retomar. Consultar a cota também durante o desenvolvimento.

## 2A. Execução local

Oito testes automáticos e sete testes oficiais passaram sem rede. O comando agora protege a edição por hashes do motor, materiais e sete arquivos de entrega, mede o tempo por fase, registra eventos privados, bloqueia concorrência e aceita notas. Uma aprovação explícita permite guardar peças. A conferência agrupa falhas e ocorre antes de abrir o codificador.

## 2B. Fontes e cliente

Onze testes passaram com rede bloqueada. O cliente usa diretório descartável, sem shell, com busca apenas na pesquisa. O verificador abre páginas HTTPS públicas e confere trechos literais normalizados em pelo menos dois domínios. Não houve geração real.

## 2C. Roteiro e acervo

Quatorze testes passaram sem rede. A leitura é calculada pelo v2 antes da arte, com vínculos por cartão, avisos, filtros infantis e comparação com edições anteriores. O catálogo inicial importa sete peças e referencia os movimentos originais. A presença do trecho não comprova sozinha a interpretação.

## 2D. Direção e desenhos

Dezesseis testes passaram sem rede. A direção declarativa produz SVG e plano v2 com movimentos, expressões, capa e créditos. Os testes mediram 22 cartões sintéticos em 66 segundos de vídeo e conferiram a criação de miniaturas de revisão. Ainda não foi feita a exportação integral simulada.

## 2E. Comando completo

21 testes rápidos e 1 teste integral passaram sem rede, com entrada fechada, em cópia temporária. A simulação provocou erros no roteiro e na arte, revisou 22 cartões e a capa, exportou 1.980 quadros, verificou os sete arquivos, reaproveitou a edição e registrou aprovação. Montagem e conferências em 18,0 s, exportação e pacote em 112,3 s, reaproveitamento em 0,1 s. Não são tempos de IA real. O saldo foi simulado nos testes.

## 3. Máquina a vapor

A versão de 88,9 s passou em 26 s na conferência local de 2.667 quadros. São 16 cenas, 37 cartões medidos, 167 palavras, fonte mínima de 57 px e pico de 10 caracteres/s. A versão anterior de 101,1 s continua em amostras, fora do Git. Veja o antes e depois em [Vapor_alteracoes.md](Vapor_alteracoes.md). O material entra como exemplo do motor, sem vídeos.

## 4. Compatibilidade do áudio

Reprodução confirmada no FFmpeg 6.1.1-3ubuntu5 extraído dos pacotes assinados do Ubuntu 24.04. A codificação AAC padrão a 128 kb/s alterou o pulo inicial seguido de silêncio. O erro relativo no sinal foi de 21,323% contra o máximo permitido de 15%. Com o quantizador fast ficou em 0,214%, também no 4.2.7. Os oito testes oficiais passaram nas duas versões, inclusive a recusa de uma trilha com efeito divergente. O sistema permaneceu no FFmpeg original.

## 5A. Revisão seletiva

Os 23 testes do modo automático passaram. Há cobertura para uma reprovação visual persistente sem gerar vídeo e para preservar os demais cartões ao corrigir problemas identificados no texto. A publicação inclui as três redes.

## 5B. Uso e documentação

README, guia rápido e AGENTS.md agora distinguem produção automática, produção por etapas e desenvolvimento. Links locais validados e guia com menos de 300 palavras. A criação não depende do editor. A versão consultada foi o Codex CLI oficial 0.170.0 com login ChatGPT.

## 6. Execução autorizada e recuperação da pesquisa

A única execução criativa real parou na pesquisa em 15,1 s. O cliente informou que a busca web estava indisponível. Houve uma chamada ao Codex, nenhuma fonte validada e nenhuma exportação. O registro local do cliente mostrou 30% da semana e 25% das cinco horas antes e depois, sem variação mensurável na precisão exibida. Isso não indica consumo zero. A pergunta e o material privado ficam fora do repositório.

Após o diagnóstico, a pesquisa ganhou uma alternativa. O modelo pode indicar páginas públicas para o programa abrir diretamente e depois selecionar evidências numeradas. A ausência de busca deixou de ficar presa na retomada. A abertura local de três páginas públicas foi verificada. A recuperação completa foi validada apenas no simulador. Não repetir a geração real sem autorização.

A suíte agora soma 73 testes distintos aprovados, sem falhas ou pulos. São 21 do modelo, 18 do leitor, 8 oficiais, 25 automáticos e 1 exportação simulada. As duas últimas suítes foram repetidas após o ajuste. A última exportação de 66 s levou 146,15 s no teste integral.

## 7. Candidato congelado para aceitação • v2.1.0-rc.1

Os comandos oficiais de vapor e chuva foram executados com a entrada fechada e rede bloqueada. Cada pacote verificado tem dois vídeos, capa, legendas, publicação, fontes e ZIP. As edições anteriores permanecem no computador.

| Episódio | Vídeo | Conferência | Renderização e pacote | Reuso |
|---|---:|---:|---:|---:|
| Máquina a vapor | 88,9 s | 26,1 s | 977,5 s | 1,6 s |
| Chuva | 89 s | 30,7 s | 333,0 s | 1,2 s |

A faixa H.264 da chuva coincide por SHA-256 com a da edição anterior. Capa, SRT e MP4 sem som são idênticos byte a byte. O teste técnico não substitui a revisão de uma pessoa no celular. Não foram validadas com o Codex real a pesquisa alternativa nem a criação e revisão visual completas de um assunto inédito.

## 8. Revisão após v2.1.0-rc.1 • item 1 de 8

A etiqueta original permanece intacta. Na main, o novo teste Fluxo.test_correcao_de_texto_invalida_preserva_progresso falhou nos cinco casos antes da correção (24,474 s). Foram simulados objeto vazio, lista vazia, cartões nulos, cartão sem fonte e resposta nula. Agora criar() valida a resposta antes de substituir os cartões e o roteiro. A interrupção indica os cartões afetados e a pasta do progresso. O teste verifica a preservação de pesquisa, roteiro, arte, parecer e contagem das chamadas, sem exportar.

Após a correção, os 26 testes de verificar_automatico.py passaram em 24,604 s em cópia temporária, sem rede, com HOME temporário e entrada fechada. Sem geração real ou otimização. Pausa solicitada entre itens por cota curta. As demais suítes não foram repetidas neste bloco.

## Revisão 2 de 8 • Distingue perguntas educativas sobre bombas e tomadas de pedidos perigosos

Antes da correção, seis perguntas educativas foram recusadas. Depois, os quatro testes selecionados passaram em 1,702 s. O fluxo simulado permitiu as seis perguntas e bloqueou oito pedidos de risco antes de consultar o provedor. O filtro é heurístico. Não houve geração real.

## Revisão 3 de 8 • Registra os eventos do Codex sem salvar buscas ou mensagens privadas

O processo simulado emitia dois fluxos e deixava zero registros. Agora fases.jsonl guarda contagens de tipos, erro por categoria fixa, retorno, busca habilitada e evento de busca observado. Ausência de evento não prova ausência de busca. Quatro testes passaram em 0,198 s, incluindo HTTP 503 e verificação de que dados privados não vazaram.

## Revisão 4 de 8 • Confere a pertinência e a instituição de cada fonte após redirecionamentos

Os dois testes novos falharam antes da correção. Oito testes passaram em 1,284 s. O programa confere até cinco saltos HTTPS com DNS e endereço validados a cada salto. Usa libpsl já presente no Ubuntu e agrupa domínio final e nomes institucionais. Termos em comum são uma triagem, sem prova de independência ou de sentido. Sinônimos e traduções podem ficar de fora.

## Revisão 5 de 8 • Separa as tentativas de correção por fase e mantém o teto de dez chamadas

Antes, três falhas na pesquisa impediam corrigir o roteiro. Agora cada fase preserva seu próprio contador. Quatro testes passaram em 1,637 s. O simulador recuperou três falhas de pesquisa e três de roteiro, permitiu a décima chamada e bloqueou a décima primeira. A documentação acompanha os limites.

## Revisão 6 de 8 • Destaca as palavras importantes durante a pausa de leitura

Antes, o teste encontrava uma lista vazia em vez da palavra sugerida. Seis testes passaram em 17,823 s, incluindo a comparação de pixels. Nos planos novos, o destaque usa palavras existentes no texto e ganha cor na pausa. O campo realce_pausa é opcional e desligado por padrão nos planos antigos.

## Revisão 7 de 8 • Liga peças e anima percursos e transições a partir dos dados do cartão

As duas primeiras provas falharam com camadas nomeadas e a troca indevida de uma peça compartilhada. Depois, cinco testes passaram em 0,902 s. O compilador aceita tempos relativos, mudanças de opacidade, percursos, órbitas, guias e transição entre cartões. Os exemplos em testes/direcao_simulada.json comprovam a união de duas esferas por volume e o contato entre pistão, barra e pino nos 90 quadros de uma volta. As pranchas locais mostram quatro instantes de cada exemplo. Dados de teste fornecidos ao simulador, sem criação por IA real.

## Revisão 8 de 8 • Reúne início, meio e fim de cada cartão em uma única imagem para revisão

O teste inicial encontrou só o instante central. Depois, comparou os seis painéis de dois cartões com quadros gerados separadamente e comprovou uma única chamada de revisão com duas pranchas e a capa. Cada prancha mede 1.231 × 720. O primeiro quadro de uma dissolução ainda contém o desenho anterior. Uma imagem maior pode custar mais cota mesmo sem aumentar o número de chamadas.

Regressão em cópia temporária, entrada fechada e rede bloqueada. 84 testes passaram, sem falhas ou pulos. 36 automáticos em 29,296 s, 21 do modelo em 31,531 s, 18 do leitor em 102,004 s, 8 oficiais em 16,082 s e 1 pacote simulado em 168,478 s. No pacote de 66 s, conferência de roteiro em 0,1 s, montagem e conferências em 28,6 s, renderização e pacote em 139,0 s, reuso em 0,1 s. Sem otimização ou geração criativa real. A versão original permanece na etiqueta v2.1.0-rc.1 e as oito revisões estão na main.

## Pesquisa 1 de 3 • Conserva as fontes úteis e pede novas instituições quando faltam evidências

Cinco casos simulados falharam no início da revisão. O primeiro bloco reúne trechos diretos e páginas candidatas entre rodadas da mesma execução, evita reabrir endereços indisponíveis e filtra pertinência antes da seleção. O log guarda contagens sem consultas ou URLs. Nove testes passaram em 0,793 s, com rede bloqueada.

## Pesquisa 2 de 3 • Evita selecionar novamente as mesmas evidências recusadas

Seleção vazia agora tem diagnóstico próprio, com as lacunas para a próxima pesquisa. A assinatura dos trechos independe de URL e ordem. Se a evidência já recusada se repetir sem novidade, o processo termina antes de outra seleção. A retomada de uma correção reabre as pistas úteis. Episódios antigos com 3/3 sem correção pendente param sem outra consulta. Dez testes simulados passaram em 1,030 s.

## Pesquisa 3 de 3 • Confere as traduções na seleção e preserva os trechos originais

A seleção não vê as equivalências propostas. Quando a página declara traduções, as duas etapas precisam concordar sobre os termos da pergunta presentes no trecho. Um teste mostrou que um radical comum nos dois idiomas permitia passar sem confirmação. Corrigido no filtro geral. A revisão preserva o texto original e o mínimo de duas instituições distintas. Não há lista de temas. Se o modelo errar duas vezes ou faltar uma tradução, o filtro ainda pode errar.

Em cópia temporária, sem rede, chaves ou geração criativa real, passaram 48 testes automáticos em 30,808 s, incluindo 12 de pesquisa simulada, e o pacote de 66 s em 160,771 s. Total de 49, sem falhas ou pulos. As duas versões do vídeo e o ZIP foram verificados. O histórico real continua intacto.

## Identifica o assunto da pergunta e confere as frases vizinhas na página

Reprodução com páginas locais antes da correção. O filtro confundia verbos de abertura com o assunto. A nova conferência distingue essas formas, considera a vizinhança imediata ligada ao assunto e exige o texto original, admitindo apenas variações de espaço. Os 20 testes direcionados passaram. O teste de seleção com 14 frases de catálogo também reproduziu a perda da explicação e será incluído no bloco seguinte.

## Prioriza blocos que explicam a causa e o resultado

A seleção local agrupa até três frases vizinhas ligadas ao assunto. Pistas de vocabulário só desempataram após os sinais de causa e a extensão do contexto. As amostras continuam com até 12 blocos de 400 caracteres por página. Os 26 testes direcionados passaram em 1,148 s. Incluem o caso de 14 frases de catálogo, uma cadeia com o assunto no final, páginas com títulos enganosos, citações alteradas e verificação de instituições.

## Confere o auxiliar da busca antes de abrir o Codex

O CLI real exige o arquivo codex-code-mode-host executável ao seu lado antes de consultar a cota. O README e o guia orientam a instalação. O simulador e as referências locais seguem independentes do CLI. Sete testes passaram, incluindo bloqueio antes de iniciar qualquer processo em três instalações inválidas. Nenhum binário foi instalado ou trocado.

## Guarda os trechos de cada seleção vazia na pasta privada do trabalho

Cada seleção vazia grava os números das páginas e os trechos na ordem enviada, com permissão 0600, antes da nova leitura de cota. Esses arquivos ficam fora dos eventos e do pacote. A simulação com nove páginas fictícias descartou uma indisponível e seis irrelevantes. Os dois blocos restantes sustentaram a seleção simulada. Não houve consulta criativa real nem teste com páginas externas.

Regressão em cópia isolada, sem rede ou credenciais e com HOME temporário. Passaram os 109 testes, sem falhas ou pulos. Foram 61 automáticos em 34,285 s, 21 do modelo em 38,507 s, 18 do leitor em 125,532 s, 8 oficiais em 20,170 s e 1 de pacote simulado em 162,935 s. A conferência adicional da chuva validou 32 cartões e 89 segundos. O estado esgotado autorizado foi arquivado fora do caminho ativo, com integridade conferida. Permanecem três correções por fase e dez chamadas por episódio.

## Reserva a última das 14 chamadas para a revisão

O limite é cumulativo. Antes de contar a correção ou chamar o provedor, o motor exige espaço para a fase e o caminho mínimo até o parecer. A arte precisa de duas chamadas livres e o texto de três. Quatro testes simulados passaram, inclusive nos limites exatos.

## Retoma a revisão da arte salva sem reescrever os materiais

A conferência compara os materiais em disco com a composição esperada e vincula o parecer à versão da montagem. Três testes passaram, incluindo retomada no limite antigo em duas famílias. Em cópia isolada, um estado real com 10 chamadas chegou diretamente à revisão simulada com 25 anexos e encerrou em 11, sem alterar os materiais.

## Separa o vídeo em revisão do pacote de publicação

O motor guarda a última montagem recusada e tecnicamente válida. Se os reparos não couberem, exporta apenas o MP4 marcado em todos os quadros e uma lista de problemas. Não registra edição nem permite aprovar o rascunho. Quatro testes direcionados passaram, inclusive a conferência da marca nos quadros inicial e final. O teste longo do MP4 sintético entra na regressão final.

## Dá espaço para concluir uma frase em dois cartões

O roteiro e o revisor devem ler cartões em sequência. Uma correção no encerramento pode redistribuir o texto entre os dois cartões finais. A verificação local barra falta de pontuação e sinais comuns de truncamento. O sentido da frase ainda depende da revisão. Seis testes passaram, com exemplos de respiração e mecânica.

## Enquadra o movimento inteiro antes de recortar o palco

O leitor mede o desenho vetorial sem a borda de corte, reúne as posições de todos os quadros e aplica uma escala uniforme por cartão, com margem de nove pixels. A medida mínima existente continua obrigatória. Nove testes direcionados passaram. A retomada em cópia privada também chegou à revisão com 25 anexos. Planos manuais antigos mantêm a câmera original.

## Calcula o feixe e a sombra a partir da fonte e do objeto

O leitor v2 aceita a camada projecao em corte lateral. O feixe termina na primeira interseção e a projeção respeita os limites da superfície. Há fonte pontual, fonte linear amostrada para penumbra, disco e perfil simples. Testes com relógio e posições variáveis verificam tangências, pontos de penumbra em um esquema de eclipse e pixels atrás de um perfil côncavo. É uma representação geométrica em 2D. Desenhos SVG antigos só usam a nova operação quando os dados a declaram.

Passaram os 122 testes, sem falhas ou pulos. Foram 73 do automático, 21 do modelo, 18 do leitor, 8 oficiais e 2 exportações sintéticas. A regressão conferiu ainda a chuva (89 s) e a máquina a vapor (88,9 s). A retomada foi exercitada com roda e coração, com correções simuladas de arte e texto e em cópia privada do estado real. Nesta última, apenas uma revisão simulada, com 25 anexos, sem reescrever materiais. Nenhuma chamada real. O último ajuste de precisão para polígonos foi conferido na suíte automática, única que usa a nova projeção.

## Impede que a transição antecipe o cartão anterior

Mantém opacidade zero até o início do cartão e confere os canais em todos os quadros da montagem. Passaram o teste de quatro cartões com transição apenas no último, o de transições consecutivas e a regressão dos movimentos.

## Sobrepõe a luz e a sombra sem substituir os desenhos

A projeção recorta a silhueta na largura e altura da superfície. As peças SVG usam os mesmos canais. Cinco testes de óptica passaram, inclusive eclipse. A remontagem privada recuperou as peças originais nos três cartões que só tinham efeito. Todos os 2160 quadros passaram na conferência de intervalos.

## Mantém os desenhos ligados à projeção ao corrigir a cena

A direção automática exige vínculos de fonte, objeto e tela e preserva as peças ao reparar somente a projeção. Os deslocamentos locais seguem o canal físico. O teste de eclipse e o de fonte pontual conferem os 180 quadros das duas sequências. A reconstrução local em cópia privada preservou a versão original e não iniciou consultas. A conferência de tempo comparou todas as opacidades antes e depois. Não houve revisão editorial por IA.

Regressão em cópia temporária sem rede. Passaram os 125 testes, sendo 76 do automático, 21 do modelo, 18 do leitor, 8 oficiais e 2 de exportação simulada. A conferência adicional da chuva validou 32 cartões e 89 segundos.

## Deixa a pergunta final completa e segura o desenho sem revelar a resposta

A direção mantém a pose inicial da pergunta por quantos cartões a frase ocupar. A conferência compara a câmera e o desenho em cada quadro. Os testes com máquinas e natureza recusaram frases truncadas e alterações de pose. Passaram 22 testes locais de roteiro, direção, projeção e movimentos, com o simulador sem rede.

## Permite aprovar o rascunho assistido e gerar o pacote sem nova consulta

Cada prévia preserva uma cópia privada dos materiais e um histórico de correções manuais. A opção `--aprovar-rascunho NOME_DA_PASTA` confere vídeo, pendências, materiais e motor antes de montar o pacote. A aprovação humana é explícita e não altera o parecer da IA. Reexportar a edição preserva a data original da aprovação.

Em cópias isoladas e sem rede, passaram 127 testes (78 automáticos, 21 do modelo, 18 do leitor, 8 oficiais e 2 de exportação simulada). A chuva passou com 32 cartões e 89 segundos. A montagem privada ficou em revisão, sem consultas novas, com o registro das correções manuais e o contador original intacto. Não há pacote real nem publicação.

## Ensaia os passos do Nico e prende os objetos às mãos

O módulo experimental combina os pivôs do Nico original com as expressões e a boca do v2. O ensaio manual exercitou a caminhada, a entrada pelos lados, a mudança de escala e dois objetos segurados pelo personagem. O comando oficial não importa o laboratório. O material da produção continua privado.

## Traz as legendas curtas, as placas e os raios para a prévia em tela cheia

O laboratório reutiliza a tipografia e o movimento da referência local com a fala visual do v2. O ensaio manual tem cinco planos de três segundos. As medidas do texto, já com transformações e contorno, ficaram na área segura nos 450 quadros. A exportação gerou H.264 a 30 fps e efeitos AAC de 15 segundos. Nenhuma consulta de geração. As regras automáticas e a suíte oficial permanecem como estavam.

A seguir, aguardar a aprovação do usuário antes de integrar a direção, as conferências e os testes ao comando oficial ou mudar o AGENTS.md. Medir as consultas nessa etapa.
