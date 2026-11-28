# ZAP --- Auditoria técnica e plano de correções

> Documento de acompanhamento da auditoria estática ao repositório
> `Bkner3/zap`.
>
> **Âmbito:** revisão do código e dos ficheiros do repositório. Não
> foram executados o programa, os testes nem uma instalação real. Os
> pontos abaixo devem ser confirmados com testes antes de serem
> considerados corrigidos.

## 1. Estratégia de branches

A proposta é trabalhar numa branch dedicada a correções, integrar
primeiro em `dev` e só depois promover uma versão estável para `main`.

### Fluxo recomendado

``` text
main
  ↑  (PR de release, depois de validar)
dev
  ↑  (PR de bugfix)
bugfix/*
```

1.  Criar a branch a partir de `dev`.
2.  Corrigir um conjunto pequeno e relacionado de bugs.
3.  Adicionar testes que reproduzam os bugs.
4.  Executar testes e verificações localmente.
5.  Abrir Pull Request de `bugfix/...` para `dev`.
6.  Depois do merge, testar a integração em `dev`.
7.  Quando `dev` estiver estável, abrir um Pull Request de `dev` para
    `main`.
8.  Só fazer merge em `main` quando estiver pronto para uma release.

**Importante:** não desenvolver diretamente em `main`. Evitar também
juntar dezenas de correções não relacionadas numa única PR. Para bugs
independentes, usar branches separadas.

### Criar a primeira branch de correções

``` bash
git switch dev
git pull origin dev
git switch -c bugfix/core-bugs
```

Depois das alterações:

``` bash
git status
git add .
git commit -m "fix: correct core package management bugs"
git push -u origin bugfix/core-bugs
```

No GitHub, abrir um Pull Request com:

-   **base:** `dev`
-   **compare:** `bugfix/core-bugs`

Depois do merge e dos testes em `dev`, promover para `main` através de
outro Pull Request:

-   **base:** `main`
-   **compare:** `dev`

### Convenção de nomes

-   `bugfix/info-command`
-   `bugfix/search-database`
-   `bugfix/windows-launchers`
-   `bugfix/zip-validation`
-   `feature/dependency-resolver`
-   `perf/lazy-imports`
-   `release/0.x`

## 2. Prioridades

-   **P0 --- Correções funcionais:** erros que podem impedir comandos ou
    instalações.
-   **P1 --- Segurança e integridade:** impedir caminhos maliciosos,
    instalações incompletas e atualizações não autenticadas.
-   **P2 --- Performance e robustez:** melhorar arranque, downloads e
    acesso à base de dados.
-   **P3 --- Arquitetura e funcionalidades futuras:** resolver
    dependências de forma mais completa e organizar ferramentas de
    repositório.

------------------------------------------------------------------------

## 3. Lista de bugs e melhorias

### P0 --- Corrigir primeiro

-   [x] **`src/commands/info.py`:** verificar o retorno de
    `get_package()`. Ao pedir uma versão específica, o retorno parece
    ser uma tupla, mas o código usa `result[0]` como se fosse uma
    coleção de resultados. Reproduzir com `zap info pacote@versao` e
    corrigir a forma de desempacotar.
-   [x] **`src/core/search.py`:** no caminho `search_on_db=True`,
    `base_url` parece ser usado sem ter sido inicializado. Reproduzir a
    pesquisa local e garantir que todas as ramificações inicializam as
    variáveis necessárias.
-   [ ] **`src/utils/launcher.py` e `src/core/remove.py`:** no Windows,
    remover uma versão específica parece apagar o launcher global mesmo
    que existam outras versões instaladas. Ao remover uma versão,
    preservar ou atualizar o launcher para uma versão ainda instalada.
-   [ ] **`src/core/install.py`:** o downloader pode guardar um ficheiro
    com uma extensão diferente de `.zip`, mas a instalação parece
    assumir sempre `.zip`. Fazer o instalador usar o caminho real
    devolvido pelo downloader e validar o formato.
-   [x] **`setup/install.sh`:** na branch `dev`, o script parece referir
    `assets/zap_icon.png`, enquanto o repositório contém
    `assets/zap_icon.ico`. Confirmar e corrigir o caminho usado no
    build.
-   [x] **`setup/install.sh`:** confirmar se o instalador destinado à
    branch `dev` descarrega realmente `dev`; a URL observada parece
    apontar para `main`.

### P1 --- Segurança e integridade

-   [ ] **`src/utils/zip_utils.py`:** validar os caminhos de todos os
    membros do ZIP antes de extrair. Impedir que um arquivo escreva fora
    da pasta de destino (path traversal).
-   [ ] **`src/utils/zip_utils.py`:** definir limites para número de
    ficheiros e tamanho total extraído; tratar entradas duplicadas e
    links simbólicos de forma segura.
-   [ ] **`src/core/install.py`:** validar nomes de pacotes, versões e
    `exec_file` antes de os usar em caminhos do sistema.
-   [ ] **`src/core/install.py`:** tornar a instalação transacional:
    extrair para uma pasta temporária, validar, e só depois mover para o
    destino final. Se algo falhar, limpar a pasta temporária sem deixar
    uma instalação parcial.
-   [ ] **`src/core/update.py`:** verificar a autenticidade do próprio
    executável do ZAP antes de o substituir. Um hash fornecido pelo
    mesmo canal não autenticado não é suficiente; considerar releases
    assinadas e uma chave pública confiável.
-   [ ] **`src/utils/launcher.py`:** validar e escapar nomes e caminhos
    inseridos nos scripts de launcher, para evitar scripts inválidos ou
    interpretações inesperadas.
-   [ ] **`src/core/verify_int.py`:** rever a deteção de ciclos. A
    marcação atual pode considerar um pacote validado antes de terminar
    a validação recursiva. Usar estados distintos para não visitado, em
    processamento e validado.

### P2 --- Robustez e performance

-   [ ] **`src/core/downloader.py`:** definir timeouts HTTP explícitos.
-   [ ] **`src/core/downloader.py`:** verificar códigos HTTP com
    `raise_for_status()` ou tratamento equivalente.
-   [ ] **`src/core/downloader.py`:** adicionar retries limitados com
    backoff para falhas temporárias.
-   [ ] **`src/core/downloader.py`:** substituir uma thread por pacote
    por um `ThreadPoolExecutor` com limite de concorrência.
-   [ ] **`src/core/downloader.py`:** recolher e comunicar corretamente
    exceções que acontecem nas threads.
-   [ ] **`src/core/downloader.py`:** tratar `expected_hash` ausente
    antes de chamar métodos como `.upper()`.
-   [ ] **`src/core/search.py`:** rever a seleção de versões. A ordem
    dos repositórios pode influenciar o resultado, em vez de selecionar
    a melhor versão compatível.
-   [ ] **`src/core/search.py`:** avaliar indexação em memória para
    evitar percorrer repetidamente os mesmos dados.
-   [ ] **`src/utils/versions_utils.py`:** definir formalmente o formato
    de versões. A implementação atual parece aceitar apenas componentes
    numéricos separados por pontos e não cobre `alpha`, `beta`, `rc` ou
    metadados de build.
-   [ ] **`src/db/database.py`:** rever a gestão do ciclo de vida das
    ligações SQLite e garantir que são fechadas de forma previsível.
-   [ ] **`src/db/database.py`:** evitar inicializar a base de dados
    repetidamente em operações que não precisam disso.
-   [ ] **`src/utils/json_utils.py`:** não transformar silenciosamente
    JSON inválido em `{}`. Distinguir ficheiro inexistente de ficheiro
    corrompido e considerar escrita atómica.
-   [ ] **`src/utils/write_logs.py`:** considerar o módulo `logging` da
    biblioteca padrão, com configuração centralizada e proteção adequada
    para escrita concorrente.
-   [ ] **`zap.py`:** rever a limpeza da pasta temporária em cada
    arranque, porque pode interferir com duas instâncias em simultâneo
    ou com a recuperação de uma operação.
-   [ ] **`src/utils/sys_utils.py`:** usar `Path.home()` e diretórios
    adequados por sistema operativo, em vez de assumir `/home/{user}`.
-   [ ] **`src/utils/launcher.py`:** testar a resolução de dependências
    transitivas no `PATH` e a seleção da versão mais recente.
-   [ ] **Arranque da CLI:** medir o tempo de `zap --help` e
    `zap --version`. Manter imports pesados fora do caminho de ajuda e
    versão.
-   [ ] **`src/cli/parser.py`:** confirmar se os lazy imports estão
    presentes na branch publicada. A versão analisada ainda parecia
    importar módulos de comandos antecipadamente; a otimização local
    pode ainda não ter sido enviada para o GitHub.
-   [ ] **`src/cli/parser.py`:** rever o handler de `version`, que
    parece imprimir uma string vazia em vez da versão real.

### P3 --- Arquitetura e melhorias futuras

-   [ ] **Resolução de dependências:** separar descoberta de pacotes,
    seleção de versões, validação de constraints e execução do plano de
    instalação.
-   [ ] **Conflitos:** implementar resolução global de constraints, em
    vez de depender apenas de uma sequência de pesquisas recursivas.
-   [ ] **Testes:** criar testes unitários para parser, versões,
    pesquisa, instalação, remoção, launchers e validação de ZIP.
-   [ ] **Integração contínua:** configurar GitHub Actions para executar
    testes em Linux e Windows e nas versões de Python oficialmente
    suportadas.
-   [ ] **Python 3.15:** confirmar compatibilidade real com testes e
    dependências; não declarar suporte apenas por ter atualizado o
    Python localmente.
-   [ ] **Empacotamento:** considerar `pyproject.toml` para metadados,
    dependências, ferramentas de qualidade e configuração do projeto.
-   [ ] **Qualidade:** adicionar Ruff (lint/format) e pytest.
-   [ ] **`repo-tools`:** decidir se as ferramentas de repositório serão
    integradas como subcomandos oficiais (`zap repo ...`) ou mantidas
    num projeto separado.
-   [ ] **`src/tui.py`:** evitar iniciar a TUI no momento do import;
    usar um ponto de entrada explícito.
-   [ ] **Documentação:** alinhar README, comandos implementados,
    plataformas suportadas e versão mínima/máxima de Python.

------------------------------------------------------------------------

## 4. Plano de execução sugerido

### Fase 1 --- Reproduzir e corrigir os bugs P0

1.  Criar testes que reproduzam `info`, pesquisa na DB, remoção de
    versões no Windows e instalação de arquivos com extensões
    diferentes.
2.  Corrigir cada bug numa branch pequena.
3.  Abrir PR para `dev`.
4.  Testar os fluxos completos depois do merge.

### Fase 2 --- Segurança

1.  Criar testes para ZIPs com caminhos inválidos e entradas
    inesperadas.
2.  Implementar validação antes da extração.
3.  Tornar a instalação transacional.
4.  Rever a validação de metadados e a atualização do próprio ZAP.

### Fase 3 --- Performance e compatibilidade

1.  Medir o arranque antes e depois dos lazy imports.
2.  Medir downloads com diferentes limites de concorrência.
3.  Testar as versões de Python que o projeto pretende suportar.
4.  Registar os resultados para evitar regressões.

### Fase 4 --- Release

1.  Confirmar que `dev` está verde nos testes.
2.  Atualizar versão e documentação.
3.  Abrir PR de `dev` para `main`.
4.  Criar uma tag de release depois do merge.

------------------------------------------------------------------------

## 5. Regras para considerar um bug corrigido

Uma tarefa só deve ser marcada como concluída quando:

-   [ ] Existe uma forma clara de reproduzir o problema.
-   [ ] Existe um teste que falhava antes da correção.
-   [ ] O teste passa depois da correção.
-   [ ] Os testes relacionados continuam a passar.
-   [ ] O comportamento foi verificado no sistema operativo relevante.
-   [ ] A documentação foi atualizada, se necessário.
-   [ ] A alteração foi integrada por Pull Request na branch correta.

## 6. Notas sobre a auditoria

-   Esta lista é um conjunto de suspeitas e recomendações resultantes de
    revisão estática.
-   Não significa que todos os pontos sejam bugs confirmados em
    execução.
-   Antes de alterar uma área, confirmar o estado atual da branch e
    verificar se o código já foi atualizado desde a auditoria.
-   Não incluir tokens, passwords, chaves privadas ou outros segredos em
    commits.
