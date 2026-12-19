# Configuração

Todas as configurações são variáveis de ambiente, normalmente em `.env` (veja `.env.example`). Reinicie o contêiner depois de alterá-las.

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `SITE_URL` | sim | – | URL pública, incluindo `https://`. Ativa cookies seguros e HSTS, e é usada nos links das notificações. |
| `SECRET_KEY` | sim | – | ≥ 32 caracteres aleatórios (`openssl rand -hex 32`). Assina os cookies de sessão. Alterá-la desconecta todo mundo. O app não inicia sem ela. |
| `SETUP_TOKEN` | primeira vez | – | Token de uso único para `/setup`. Remova depois que o primeiro administrador existir. |
| `SITE_NAME` | | `Story Shelf` | Nome mostrado em todo lugar e no app instalado. |
| `SITE_TAGLINE` | | – | Linha abaixo do nome na página de login. |
| `DEFAULT_UI_LANG` | | `en` | Idioma da interface para visitantes que ainda não escolheram um e cujo navegador não pede nenhum dos idiomas disponíveis (`en`, ou qualquer idioma em `app/locales`, veja [traduzir](translating.md)). |
| `DEFAULT_LANGUAGE` | | `en` | Idioma do livro quando uma publicação não informa. Novos membros também começam com este idioma e o inglês como idiomas de livros preferidos. |
| `TG_API_ID` / `TG_API_HASH` | para o Telegram | – | Do my.telegram.org. |
| `TG_BOT_TOKEN` | para o Telegram | – | Do @BotFather. |
| `TG_CHANNEL` | para o Telegram | – | Id `-100…` (privado) ou `@name` (público). Vários canais: separe-os com vírgulas; o primeiro é o principal ([detalhes](telegram.md#more-than-one-channel)). |
| `TG_SOURCE_CHANNEL` | | – | Canal(is) somente leitura cujos livros são copiados para o primeiro `TG_CHANNEL` ([detalhes](telegram.md#copy-books-from-a-read-only-channel)). O bot nunca publica lá. |
| `TG_CHANNEL_INVITE` | | – | Link de convite mostrado nas páginas dos livros e em Configurações. Com vários canais: um por canal, separados por vírgulas, na mesma ordem de `TG_CHANNEL`. |
| `TG_ADMIN_CHAT` | | – | Seu id de usuário do Telegram para notificações. |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | O programa audiobook-dl para *Import from a link* (instalado na imagem Docker). Vazio: o recurso fica desligado. |
| `IMPORT_TIMEOUT_MIN` | | `180` | O download de uma importação é interrompido depois de tantos minutos. |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | spotDL, para links do Spotify em *Import from a link* (instalado na imagem Docker). Cada membro importa com as chaves do próprio app do Spotify (salvas em *Logins*); administradores podem usar `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` no lugar. |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | Arquivo opcional de cookies do YouTube (formato Netscape) para músicas que o YouTube só entrega a visitantes logados. Usado quando o arquivo existe, só para administradores (outros membros podem salvar os seus em *Logins*). |
| `SPOTDL_TIMEOUT_MIN` | | `10` | O download de uma música é interrompido depois de tantos minutos (e tentado mais uma vez). |
| `MAX_FILE_MB` | | `2000` | Arquivos maiores não são baixados (marcados como falha). |
| `MAX_EXTRACT_MB` | | `6000` | Arquivos compactados que descompactariam para mais que isso são recusados (proteção contra zip bomb). |
| `MAX_EXTRACT_FILES` | | `3000` | Arquivos compactados com mais entradas são recusados. |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | Onde os detalhes dos livros são buscados, em ordem de preferência. Deixe vazio para desligar as buscas online. Administradores também podem ligar e desligar fontes e mudar a ordem em *Administração → Metadata sources*; essa escolha então prevalece sobre esta configuração até que *Use the server setting* seja pressionado. Veja abaixo. |
| `METADATA_COUNTRY` | | `us` | Código de país de duas letras cujas lojas são consultadas (Storytel, Spotify, Apple). |
| `BOOKBEAT_MARKET` | | – | O nome que a BookBeat dá ao mercado do seu país, como `germany` ou `sweden`. Sem ele, a BookBeat é ignorada. |
| `PREVIEW_SECONDS` | | `30` | Duração da prévia. |
| `YOTO_ZIPS` | | `1` | `0` impede o bot de publicar [ZIPs do Yoto](telegram.md#yoto-zips). |
| `YOTO_MAX_ZIP_MB` | | `1900` | Maior ZIP do Yoto; livros maiores são divididos em partes. Bots do Telegram podem enviar no máximo 2000 MB. |
| `YOTO_CLIENT_ID` | | – | Client ID do seu app em [dashboard.yoto.dev](https://dashboard.yoto.dev). Ativa **Colocar no meu Yoto**; veja [abaixo](#put-on-my-yoto). |
| `YOTO_CLIENT_SECRET` | | – | Só se o seu app do Yoto tiver um secret. Apps que usam PKCE (o tipo comum) não têm. |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | Um app de [developer.spotify.com](https://developer.spotify.com/dashboard) (qualquer nome, sem URL de redirecionamento) para usar o Spotify como [fonte de metadados](#metadata-sources). Só o app faz login; nenhuma conta do Spotify é vinculada. |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | Id de app que os navegadores dos membros usam para entrar no Telegram com a própria conta para *Colocar no meu Yoto*. Você pode criar um app separado para isso em [my.telegram.org](https://my.telegram.org). |
| `YOTO_UPLOAD_ORIGIN` | | o host de upload do Yoto | Para onde os navegadores enviam as faixas; só mude se o Yoto o mudar de lugar (veja [abaixo](#put-on-my-yoto)). |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | Endereços de proxy cujo `X-Forwarded-For` é confiável (para limitar requisições por IP). Defina o endereço/sub-rede do seu proxy, nunca `*` se a porta do app estiver acessível. |
| `DATA_DIR` | | `/data` | Onde ficam o banco de dados e as mídias (dentro do contêiner). |
| `DEV_MODE` | | – | `1` permite rodar sem `SECRET_KEY`. **Só para desenvolvimento.** |

## Fontes de metadados

| Fonte | Boa para | Observações |
|---|---|---|
| `storytel` | Audiolivros em muitos idiomas: narrador, série e volume, descrição, editora, ISBN, capa de 640 px | Endpoint público de busca, não é uma API oficial |
| `bookbeat` | O mesmo tipo de dados; uma segunda opinião | Endpoint público de busca, máx. 10 buscas por minuto (o app espera) |
| `spotify` | Música infantil e radionovelas como álbuns (número de músicas, ano, capa de 640 px) e audiolivros (autor, narrador, descrição) | Web API oficial; precisa de `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` (ignorada sem elas) |
| `apple` | Álbuns de música infantil (músicas, com número de músicas, gênero e capa de 1000 px) e audiolivros da loja da Apple em `METADATA_COUNTRY` | iTunes Search API pública e oficial, sem chave; cerca de 20 buscas por minuto (o app espera) |
| `librivox` | Gravações gratuitas de domínio público | API oficial |
| `openlibrary` | Livros em geral, principalmente em inglês | API oficial |

Os endpoints da Storytel e da BookBeat são os que os próprios sites deles usam. Podem mudar sem aviso. Quando uma fonte falha, as outras continuam funcionando e as importações nunca param. Na importação é feita uma busca por livro, mais o que um administrador buscar à mão.

Toda fonte, inclusive as acima, é um arquivo JSON que descreve onde buscar e onde ficam os detalhes na resposta. Os arquivos do próprio app ficam em [`app/metadata_sources/`](../app/metadata_sources).

### Muziekweb

A Muziekweb, a biblioteca musical dos Países Baixos, tem CDs de músicas infantis, histórias e radionovelas com suas listas de faixas. Os álbuns são encontrados pelos dados abertos dela (data.muziekweb.nl, licença ODC-By: os dados vêm da Muziekweb); a lista de faixas é lida da página do álbum. Ela aparece em *Buscar detalhes* (capa, ano, duração) e em *Get track titles*, mas nunca preenche sozinha os detalhes de um livro: um CD com o mesmo título muitas vezes é outra gravação. Listas de faixas que só repetem o título do álbum são ignoradas.

### Consertar uma fonte que mudou

Quando um site muda as respostas e uma fonte para de encontrar coisas, você não precisa de uma nova versão do app: copie o arquivo da fonte de `app/metadata_sources/` para `DATA_DIR/sources/` (mesmo nome de arquivo), conserte lá e reinicie. Um arquivo em `DATA_DIR/sources/` sempre prevalece sobre o arquivo do app com o mesmo nome; se tiver um erro, o arquivo do próprio app é usado e o erro é registrado. Um pull request com a correção é bem-vindo, para que todo mundo receba.

### Adicionar suas próprias fontes

Um catálogo de biblioteca ou uma loja que só existe no seu país pode ser adicionado do mesmo jeito: descreva-o num arquivo JSON `DATA_DIR/sources/<name>.json` e adicione `<name>` a `METADATA_SOURCES` (ou ligue-o em *Administração → Metadata sources*). Os arquivos são lidos na inicialização; um arquivo com erro é ignorado e registrado. Exemplo (um catálogo inventado):

```json
{
 "name": "Example Library",
 "interval": 2,
 "language": "en",
 "gives_ages": true,
 "hosts": {"site": ["catalogue.example.org"], "covers": ["img.example.org"]},
 "search": {
  "url": "https://catalogue.example.org/search",
  "params": {"q": "{title} {author}"},
  "retry_params": {"q": "{title}"},
  "type": "html",
  "items": "<li class=\"hit\">(.*?)</li>",
  "limit": 10,
  "fields": {
   "url": "href=\"(/title/[^\"]+)\"",
   "title": "<span class=\"title\">(.*?)</span>",
   "author": "<span class=\"creator\">(.*?)</span>",
   "description": "<p class=\"summary\">(.*?)</p>"
  }
 },
 "details": {
  "max": 3,
  "type": "html",
  "labels": ["Age", "Subjects", "Publisher", "Published", "ISBN"],
  "fields": {
   "age_groups": {"after_label": "Age"},
   "subjects": {"after_label": "Subjects"},
   "publisher": {"after_label": "Publisher", "before": ","},
   "isbn": {"after_label": "ISBN", "pattern": "97[89]\\d{10}"},
   "year": {"after_label": "Published", "pattern": "\\d{4}"},
   "cover_url": "<img src=\"(https://img\\.example\\.org/[^\"]+)\" class=\"main\""
  }
 }
}
```

- **`name`** aparece em *Buscar detalhes*; **`interval`** é o número mínimo de segundos entre duas requisições; **`language`** é o idioma dos livros quando um resultado não informa; **`gives_ages`** torna-a uma das fontes a que *Complete missing details* pede idades; **`themes_from_text`** também tira temas de palavras do título e da descrição (senão eles vêm dos assuntos e tags da fonte); **`requires`** lista configurações (como `BOOKBEAT_MARKET`) sem as quais a fonte é ignorada.
- **`hosts`**: os únicos hosts que a fonte pode contatar: `site` (buscas, e os links mostrados aos membros), `api` (só buscas) e `covers` (imagens). Tudo passa por https.
- **`search`**: uma requisição, ou uma lista de requisições cujos resultados são reunidos.
  - `url` e `params`. Os parâmetros podem usar `{title}`, `{author}`, `{simple_title}` (o título sem palavras de enchimento), `{norm_title}` (minúsculas, sem pontuação), `{author_slug}` (o primeiro autor como os sites escrevem nomes em endereços: `annie-m-g-schmidt`), `{country}` / `{COUNTRY}` (`METADATA_COUNTRY`) e `{setting:NAME}` (uma configuração do `.env`; segredos são recusados). Um parâmetro que fica vazio é omitido. O caminho de `url` pode usar os mesmos valores, exceto configurações, para sites que listam livros por autor (`https://shop.example.org/author/{author_slug}`); a requisição é ignorada quando algum deles está vazio. Valores nunca vão no nome do host nem na query de `url`: coloque valores de query em `params`.
  - `retry_params` são tentados quando nada é encontrado; requisições com `"fallback": true` só depois disso; `"if": "author"` pula uma requisição quando não há autor.
  - `type` é `html` ou `json`. `items` divide a resposta em resultados: uma expressão regular (o primeiro grupo é um resultado) para HTML, um caminho como `results` para JSON; `limit` é quantos resultados são usados. Com vários tipos de resultado numa resposta, informe `results`: uma lista de `{"items": …, "fields": …}`.
- **`fields`** (no topo do arquivo): campos que todas as requisições da fonte compartilham.
- **`details`** (opcional): para os `max` melhores resultados, a página na `url` do resultado é lida para obter mais campos. Com `"lazy": true`, ela só é lida para uma correspondência prestes a ser usada (as tags da Storytel funcionam assim).
- **`tracks`** (opcional): como listar as faixas (episódios, capítulos, músicas) de um item ao qual um livro foi associado, para *Get track titles* na administração. Uma lista de entradas; é usada a primeira cujo padrão `link` corresponde ao link do livro e que retorna faixas. Cada entrada tem `link` (uma expressão regular com um grupo chamado `id`), `url` e `params` (JSON; podem usar `{id}`, `{country}` e `{COUNTRY}`), `items` (o caminho até a lista), `fields` (`title`, e opcionalmente `duration` em segundos, `date` e `number`), opcionalmente `next` (o caminho até o endereço da próxima página, nos próprios hosts da fonte) e `sort` (`date` ou `number`). Os títulos são associados às faixas do livro por título e duração, nunca por ordem:

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **Campos**: `id`, `title`, `author`, `narrator`, `description`, `series`, `series_part`, `publisher`, `isbn`, `language` (um código, um nome de idioma ou um código MARC), `year`, `cover_url`, `url`, `category`, `tracks`, `duration` (segundos), além de `age_groups` e `subjects` (listas: idades como `2-4`, e assuntos ou tags que viram temas, uma categoria e uma idade). Um campo é
  - uma expressão regular (HTML; o primeiro grupo, ou a correspondência inteira),
  - um caminho (JSON): `name`, `authors[].name`, `people[role=author].name` (só itens da lista cujo `role` é, ou contém, `author`),
  - `{"after_label": "Age"}` (HTML): as linhas de texto depois desse rótulo na página, até o próximo dos `labels`; uma lista de rótulos lê todos,
  - ou uma lista destes: o primeiro que encontra algo é usado.

  Um campo escrito como objeto também pode ter: `pattern` (manter só o que corresponde; o primeiro grupo, se houver), `before` (cortar num caractere), `replace` (uma lista de `[pattern, replacement]`), `format` (`"https://example.org{}"`, ou `"{first_name} {last_name}"` para um objeto), `join` (`true` para `", "`, ou um separador), `limit` (os primeiros valores), `single` (só quando há exatamente um valor), `largest` + `take` (o objeto com o maior valor de uma chave, depois uma das chaves dele: a maior imagem), `divide` (milissegundos para segundos) e `json` (o texto é uma lista JSON).
- **`auth`** (opcional) para APIs que precisam de chave: `{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}`; a chave e o secret são lidos dessas configurações, nunca do arquivo.

Os arquivos em [`app/metadata_sources/`](../app/metadata_sources) mostram todas as opções em uso, e arquivos prontos para alguns países estão em [`examples/sources/`](../examples/sources). Idades, temas e categoria são derivados do mesmo jeito para todas as fontes. Leia os termos de um site antes de adicioná-lo, e mantenha um `interval` gentil.

## Pacote de ícones do Yoto

Os ícones de faixa dos ZIPs do Yoto vêm da biblioteca pública de ícones do Yoto (cerca de 500 ícones em pixel de animais, veículos, a lua…). O servidor não precisa de conta do Yoto: você baixa o pacote uma vez em qualquer computador e copia para o diretório de dados.

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

Sem o pacote, cada faixa recebe um número em pixels. Os ícones são do Yoto; são usados só dentro dos ZIPs para os seus próprios cartões Yoto.

## Colocar no meu Yoto

Com `YOTO_CLIENT_ID` definido, os membros podem conectar a **própria** conta do Yoto (Configurações → Yoto, ou o botão na página de um livro) e colocar um livro nela com um toque, sem extensão de navegador. **O servidor nunca baixa nem manipula o áudio**, nem temporariamente:

- Na primeira vez, o membro entra no Telegram **no próprio navegador, com a própria conta** (número de telefone, código e a senha de verificação em duas etapas, se tiver). O navegador fala direto com o Telegram; a sessão fica só nesse navegador (IndexedDB) e nunca chega ao servidor. *Sign out of Telegram on this device* a encerra.
- Em **Colocar no meu Yoto**, o navegador lê em partes o ZIP do Yoto do livro a partir do canal (ou a própria publicação, quando é um ZIP ou um único arquivo de áudio) e envia cada faixa direto para o Yoto. O membro precisa estar no canal; se não estiver, a página avisa. Publicações RAR e 7z sem ZIP do Yoto não podem ser lidas no navegador.
- Os membros também podem escolher, no lugar disso, um ZIP do Yoto ou arquivos de áudio salvos no próprio dispositivo.

O cliente do navegador é o [mtcute](https://github.com/mtcute/mtcute) (MIT), empacotado em `app/static/vendor/` por `tools/tg-client/build.sh`; ele só carrega quando alguém toca no botão. Ele só pede ao Yoto os endereços de upload de uso único, depois envia a capa e um ícone por faixa e cria o cartão *Make Your Own*. Livros com mais de 100 faixas viram vários cartões. O membro vincula o cartão a um cartão Yoto em branco no app do Yoto. O progresso aparece na página do livro e o membro recebe uma notificação quando termina.

A Content-Security-Policy da página então permite que o navegador se conecte ao endereço de upload do Yoto (`YOTO_UPLOAD_ORIGIN`, padrão `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`) e aos servidores web do Telegram (`wss://*.web.telegram.org`), além de WebAssembly (`'wasm-unsafe-eval'`, para a criptografia do Telegram), e nada mais. Se o Yoto algum dia mudá-lo, os uploads falham com "Yoto gave an unexpected upload address" no log; defina então `YOTO_UPLOAD_ORIGIN` com o novo endereço.

1. Entre em [dashboard.yoto.dev](https://dashboard.yoto.dev) e crie um app (ou use o que você já tem).
2. Adicione `https://<your SITE_URL>/yoto/callback` como **Allowed Callback URL**.
3. Coloque o client ID dele no `.env` como `YOTO_CLIENT_ID` e reinicie.

Os membros entram no próprio Yoto (OAuth com PKCE); a biblioteca nunca vê a senha do Yoto deles. Ela só pede `user:content:manage offline_access`, guarda os tokens criptografados com uma chave derivada de `SECRET_KEY` (mudar `SECRET_KEY` obriga todos a conectar de novo) e só os usa para os cartões daquele membro; eles nunca chegam ao navegador. *Disconnect Yoto* os apaga. Cada membro pode ter três livros a caminho ao mesmo tempo; um upload que o navegador não termina é abandonado depois de 6 horas.

Ícones de faixa: o ícone que um editor ou administrador escolheu para aquela faixa (toque num ícone na lista de faixas de um livro; um colaborador pode fazer isso nos livros que adicionou: um ícone da biblioteca do Yoto, ou uma imagem própria); senão, um ícone correspondente da biblioteca pública do Yoto, quando o pacote de ícones está instalado (sem precisar de upload); senão, o ícone que o site mostra para aquela faixa; senão, um número em pixels. Cada ícone personalizado é enviado uma vez por membro.

**Um cartão com vários livros (My cards).** Os membros podem colocar vários livros num cartão: uma série inteira (*Make one Yoto card of this series* na página de uma série), ou algumas histórias curtas (*Add to a card with more books* na página de um livro). Cada livro vira um capítulo com as suas faixas, então o botão de pular do tocador vai para o próximo livro. Um membro também pode escolher algumas faixas de um livro (*Or choose tracks*), por exemplo algumas músicas de um álbum: cada faixa escolhida vira um capítulo próprio, e só as faixas escolhidas vão para o Yoto do membro. A descrição do cartão lista os livros e as faixas escolhidas. Nada é enviado duas vezes (a página do cartão pergunta ao servidor, logo antes do upload, o que ainda falta, faixa por faixa). O Yoto não diz por quanto tempo guarda uploads que não estão em nenhum cartão, então, antes de um cartão ir para o Yoto, o servidor pergunta ao Yoto, no máximo uma vez por dia por faixa, se as faixas usadas ainda estão lá; as que sumiram são enviadas de novo antes: o cartão reaproveita as faixas que *Colocar no meu Yoto* deixou na conta do membro. Um livro que ainda não está no Yoto do membro é colocado lá primeiro quando ele coloca o cartão no Yoto, pelo próprio navegador com a própria conta do Telegram (sem um cartão do livro em si); sem Telegram no navegador, ele primeiro coloca o livro no Yoto pela página do livro. O Yoto permite 100 faixas por cartão. Alterar o cartão (ordem, livros, capa) e tocar em *Atualizar o cartão no meu Yoto* altera o mesmo cartão. Ao apagar um cartão, pergunta-se se ele também deve ser apagado da conta do Yoto do membro (marcado por padrão); as faixas enviadas continuam na conta, para que um novo cartão possa usá-las de novo.

Quando alguém muda um ícone de faixa, os cartões que os membros criaram com *Colocar no meu Yoto* são enviados de novo ao Yoto com os novos ícones, um minuto depois da última alteração. Só os ícones mudam; o áudio fica no Yoto. Isso também sobrescreve alterações que um membro fez nesse cartão no app do Yoto (título, ordem). Cartões feitos com o ZIP do Yoto e a extensão MYO Magic não podem ser alcançados: esses membros importam o ZIP de novo (um administrador pode refazê-lo com *Refazer ZIP do Yoto*).

## Diretório de dados

```
data/
├── library.db            SQLite database (members, books, reviews, …)
├── library.db-wal/-shm   SQLite write-ahead log
├── telegram.session      Bot login session for Telegram
├── media/covers/         Re-encoded cover images
├── media/previews/       30 s MP3 previews
├── yoto-icons/           Optional icon pack for Yoto ZIPs
├── yoto-local/           Yoto ZIPs of local test imports (not in the channel)
└── tmp/                  Working folder while processing (emptied automatically)
```

Pertence ao uid/gid `10001`, modo `700`.
