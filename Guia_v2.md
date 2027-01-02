# Nico v2.1 • Guia rápido

**Instalação única.** No computador de origem o atalho `~/nico` e o CLI já estão disponíveis no Ubuntu. Em outra máquina, siga a [instalação](README.md#instalação). Para temas novos, use o Codex oficial com login do ChatGPT Plus, recarga desligada e saldo de créditos adicionais zerado. Os exemplos locais dispensam login.

**Busca na web.** Para perguntas novas, o Nico exige `codex-code-mode-host` executável ao lado do `codex`. Se faltar, ele para antes da consulta. Extraia o auxiliar oficial da mesma versão e arquitetura e use o comando de instalação indicado no erro. Para o atalho padrão, na pasta extraída, rode `install -m 0755 -T ./codex-code-mode-host "$HOME/.local/bin/codex-code-mode-host"`. Veja a [conferência do auxiliar](README.md#auxiliar-da-busca).

**Automático.** No Ubuntu, em qualquer pasta, informe a pergunta entre aspas simples. Use uma pergunta por vez.

```bash
~/nico 'Como funciona um moinho de vento?'
```

O Codex pesquisa, escreve, desenha e revisa os cartões. O leitor verifica, anima e empacota. O programa não pergunta nada. A pasta indicada ao fim contém MP4 com efeitos, MP4 sem faixa de áudio, capa, SRT, publicação, fontes e ZIP. Veja o vídeo no celular e confira os fatos antes de publicar. O Nico não publica.

**Reprovação.** Se os reparos se esgotarem após uma revisão com problemas, procure `saidas/rascunhos/`. O MP4 tem “EM REVISÃO” em todos os quadros. Leia `Problemas.txt`. O rascunho não é uma edição aprovada, não tem ZIP e não pode ser catalogado. Sem montagem tecnicamente válida ou se a cota parar, o Nico preserva o progresso e informa o motivo.

**Aprovar depois de assistir.** Veja o MP4 e leia as pendências. Confira também as fontes e a segurança para crianças. A pergunta final deve fazer sentido por inteiro, mesmo em vários cartões. A ilustração fica parada, sem mostrar a resposta. Nico e balão continuam animados. Se aceitar esta versão, use a pergunta original e substitua `NOME_DA_PASTA` pelo nome exato da pasta dentro de `saidas/rascunhos/`, sem caminho nem nome do vídeo.

```bash
~/nico 'Sua pergunta?' --aprovar-rascunho NOME_DA_PASTA
```

Se usou `--saida`, informe o mesmo destino. A aprovação é sua e dispensa nova consulta. O Nico compara o vídeo, a lista de problemas, os materiais privados e a versão do motor. Se algo mudou ou se a prévia antiga não tem cópia verificável, a aprovação é bloqueada. Ele repete as conferências locais de leitura, cena, segurança e duração. Só então renderiza os dois MP4 sem a marca de revisão e monta o pacote local. Nada é publicado.

A prévia marcada continua intacta. O arquivo `historico.json` em `~/.local/state/estudio-nico/<id>/rascunhos-locais/<nome>/` registra a origem, as correções manuais declaradas e a aprovação humana com data e pacote. O parecer anterior é preservado. Repetir o comando reaproveita o pacote íntegro. A inclusão das peças na biblioteca continua separada, com `--nota` e `--aprovar`.

**Retomar.** Repita o mesmo comando. Uma edição íntegra é reaproveitada. O Nico salva a pesquisa validada, o roteiro e as tentativas em `~/.local/state/estudio-nico/`. Se a cota parar, aguarde a data indicada. Com a reserva insuficiente, o Nico não inicia novas consultas. Após três correções por fase ou 14 chamadas (a última fica reservada à revisão), leia o diagnóstico antes de mudar algo. `--refazer` reexporta o material e não zera os limites.

**Por etapas.** Só se quiser aprovar antes. Confira os arquivos que o terminal indicar antes de avançar.

```bash
~/nico 'Sua pergunta?' --por-etapas
~/nico 'Sua pergunta?' --aprovar-roteiro
~/nico 'Sua pergunta?' --aprovar-quadros
```

**Dar nota.** Use a mesma pergunta e uma nota de 1 a 10. Acrescente `--aprovar` só para incluir os desenhos e movimentos na biblioteca local.

```bash
~/nico 'Sua pergunta?' --nota 9 --comentario 'Gostei do ritmo' --aprovar
```

**Testar sem IA.** Use `~/nico chuva` ou `~/nico vapor`. Com `--conferir`, o Nico só verifica os materiais. Com `--refazer`, produz outra edição sem apagar a anterior.
