# Configurar o Telegram

O Story Shelf lê um ou mais canais do Telegram por meio de um **bot**. O bot publica lá só um tipo de mensagem: um **ZIP do Yoto** para cada audiolivro, como resposta à publicação original (veja [ZIPs do Yoto](#yoto-zips)). Ele nunca edita nem apaga publicações de outras pessoas. São necessários quatro valores: `TG_API_ID`, `TG_API_HASH`, `TG_BOT_TOKEN` e `TG_CHANNEL`.

> Por que chaves de API *e* um bot? A Bot API comum não consegue baixar arquivos com mais de 20 MB. O Story Shelf usa o protocolo MTProto do Telegram (via Telethon) com login de bot, que lida com arquivos de até 2 GB. O MTProto precisa de um id/hash de app, mas quem faz login é o bot, não a sua conta pessoal.

## 1. Id e hash da API

1. Acesse <https://my.telegram.org> e entre com o seu número de telefone.
2. Abra **API development tools** e crie um app (qualquer nome, ex.: "Story Shelf"; plataforma "Other").
3. Copie **App api_id** → `TG_API_ID` e **App api_hash** → `TG_API_HASH`.

Trate o hash como uma senha. Ele está ligado à sua conta do Telegram.

## 2. Crie o bot

1. Abra o **@BotFather** no Telegram e envie `/newbot`.
2. Escolha um nome e um nome de usuário (precisa terminar em `bot`).
3. Copie o token → `TG_BOT_TOKEN`.
4. Reforço recomendado, também no @BotFather:
   - `/setjoingroups` → **Disable**, para que ninguém possa adicionar seu bot a outros grupos
   - `/setprivacy` → **Enable**

## 3. Crie o canal

1. Novo canal → escolha um nome → **Privado**.
2. Configurações do canal:
   - **Assinar mensagens: desligado.** Assim seu nome não aparece embaixo das publicações.
   - **Restringir salvamento de conteúdo: desligado.** Senão os membros não conseguem baixar.
   - Crie um **link de convite** (Links de convite → Criar). Você pode criar um que exija aprovação de um administrador ("Request admin approval") para ter mais controle. Coloque-o em `TG_CHANNEL_INVITE`.
3. **Adicione o bot como administrador**: Canal → Administradores → Adicionar administrador → procure o seu bot. Dê a ele só estas permissões e desligue todas as outras:
   - **Publicar mensagens**, para os ZIPs do Yoto. Sem ela tudo continua funcionando, mas nenhum ZIP do Yoto é criado (o livro mostra o erro em *Administração → Livros*).
   - **Convidar usuários via link**, para que os membros entrem sozinhos (veja *Membros e o canal* abaixo).
   - **Banir usuários**, para que alguém que você exclui ou bloqueia na biblioteca também saia do canal.

   Deixe *Editar mensagens de outros* e *Apagar mensagens de outros* **desligados**: o bot ainda consegue remover as próprias publicações, e nada mais. Um bot só recebe as publicações do canal se for administrador. *Administração → Canal* avisa quando falta alguma permissão.

### Membros e o canal

Um membro que conecta o Telegram (*Configurações → Notifications → Connect Telegram*, um toque num link que abre o bot) é conhecido pelo bot pela conta do Telegram. Ninguém precisa digitar um nome de usuário do Telegram.

- O bot envia então um **link de convite pessoal** para cada canal da biblioteca. O link pede para entrar, e o bot **deixa entrar na hora** porque conhece a conta. Um pedido de qualquer outra pessoa espera por você, como antes.
- Quando você **bloqueia**, **exclui** ou **recusa** alguém em *Administração → Membros*, ou a pessoa exclui a própria conta, o bot a remove de todos os canais da biblioteca e anula os links de convite pessoais dela. Ela continua banida lá, então um link antigo não a traz de volta; desbloquear ou aprovar de novo remove o banimento e envia um convite novo.
- Um membro que entra sem o bot (com o link geral `TG_CHANNEL_INVITE`) também está ok, mas a biblioteca não sabe qual conta do Telegram é dele: a página do membro avisa isso, e você mesmo o remove do canal. Peça a esses membros que conectem o Telegram em *Configurações*; quando todos tiverem feito isso, você pode revogar o link geral no Telegram.

## 4. Descubra o id do canal

O jeito mais fácil: encaminhe qualquer publicação do canal para o **@userinfobot** ou o **@RawDataBot**. Ele mostra um id como `-1001234567890`. Coloque-o em `TG_CHANNEL`.

Para um canal público, você pode usar `@channelname` no lugar.

### Mais de um canal

Liste vários canais separados por vírgulas. Informe os links de convite na mesma ordem (deixe um espaço vazio para um canal sem link):

```
TG_CHANNEL=-1001234567890,-1009876543210,@publicchannel
TG_CHANNEL_INVITE=https://t.me/+AbCd,,https://t.me/publicchannel
```

- Faça os passos 2–3 em **todos** os canais: o bot precisa ser administrador de cada um. Um canal que o bot não consegue abrir é ignorado e aparece em *Administração → Canal*; os outros continuam funcionando.
- Todos os canais alimentam uma única biblioteca. O mesmo arquivo publicado em dois canais é importado uma vez (a segunda publicação é um *duplicado ignorado*).
- O ZIP do Yoto é publicado no canal de onde o livro veio, e *Abrir no Telegram* leva para lá. Os membros precisam entrar nesse canal para abrir a publicação; *Configurações* mostra todos os links de convite.
- O primeiro canal é o principal: os livros importados antes da versão 1.4 pertencem a ele, então mantenha o seu canal atual em primeiro lugar.

### Copiar livros de um canal somente leitura

Se você já guarda audiolivros num canal próprio e quer que o bot não mexa nele, coloque-o em `TG_SOURCE_CHANNEL` (separados por vírgulas, se forem vários):

```
TG_CHANNEL=-1001234567890          # the library channel (members join this one)
TG_SOURCE_CHANNEL=-1005555555555   # your own channel: read only
```

- O bot **nunca publica, edita ou apaga nada** num canal de origem. Ele copia cada publicação de livro de lá (o arquivo, a legenda e a foto de capa) para o primeiro `TG_CHANNEL` como publicação comum, sem o cabeçalho *Encaminhada de*, então os membros nunca veem o canal de origem. A cópia é importada como qualquer outra publicação e recebe ali o seu ZIP do Yoto.
- Ao iniciar, o bot copia todos os livros que já estão no canal de origem (os mais antigos primeiro, cada um uma vez, com alguns segundos de intervalo para respeitar os limites do Telegram), e depois copia as publicações novas à medida que chegam. Editar uma legenda no canal de origem atualiza a cópia. Apagar uma publicação no canal de origem **não** remove a cópia.
- Só arquivos de audiolivros e livros são copiados (com a foto de capa correspondente), não mensagens de chat nem outras fotos. Os arquivos são reenviados por referência, então nada é baixado para a cópia e não há limite de tamanho.
- Use só canais cujos arquivos você pode compartilhar com seus membros: tudo o que está num canal de origem vai parar no canal da biblioteca.
- Adicione o bot ao canal de origem como administrador (um bot só vê as publicações do canal sendo administrador). Ele **não precisa de nenhuma permissão** ali: desligue todas.

### Cópia única de um canal onde você não pode adicionar o bot

Se você é só membro de um canal (então o bot não pode entrar nele), `tools/copy_channel.py` copia uma vez as publicações de livros dele para o seu canal da biblioteca com **a sua própria conta**, no seu próprio computador:

```
python tools/copy_channel.py --from @somechannel --to -1001234567890 --dry-run   # list first
python tools/copy_channel.py --from @somechannel --to -1001234567890
```

Ele pede `TG_API_ID`/`TG_API_HASH` (ou lê do ambiente), o seu número de telefone e o código de login. O login fica só na memória e termina quando o script acaba; nada é guardado no servidor. Rodar de novo copia só as publicações novas. Copie só material que você pode compartilhar com seus membros.

## 5. Notificações (opcional)

Para receber uma mensagem com novos pedidos de acesso e comentários:
1. Envie qualquer mensagem para o **@userinfobot** para ver o seu próprio id de usuário → `TG_ADMIN_CHAT`.
2. Abra o *seu* bot e toque em **Start** uma vez, senão o bot não pode mandar mensagens para você.
3. Teste em **Administração → Canal → Enviar notificação de teste**.

### Notificações para membros

Os membros podem conectar o Telegram em *Configurações → Notifications*: recebem um link de uso único para o seu bot, tocam em **Start**, e a partir daí o bot envia as notificações deles (livros novos de séries e autores que seguem, novidades sobre seus pedidos, um livro que já está no Yoto deles). `/stop` no bot desliga. O bot só responde a `/start` e `/stop`; ele não lê nenhuma outra mensagem privada.

## 6. Reinicie e confira

Reinicie o contêiner. **Administração → Canal** deve mostrar *Conectado*, e todos os arquivos que já estão no canal são importados. Um canal grande pode demorar um pouco: cada arquivo é baixado uma vez para ler as faixas e criar uma prévia, e depois apagado.

A sessão do Telegram fica em `data/telegram.session`. Mantenha-a privada, porque ela funciona como o login do bot.

---

## Publicar livros

Envie o arquivo para o canal, ou use **Administração → Upload a book** no site: o bot publica para você (veja o [guia de administração](admin-guide.md#upload-a-book)).

| O quê | Resultado |
|---|---|
| ZIP / 7Z / RAR com faixas MP3/M4A/… | Lista de faixas a partir dos arquivos (ordem natural), capa da imagem embutida ou de uma imagem no arquivo compactado |
| Um MP3 / M4B / M4A | Capítulos do arquivo (se houver), capa embutida |
| ZIP com faixas **e** um PDF/EPUB | Tipo *Áudio + livro* |
| Só PDF / EPUB | Tipo *Livro* |

**Capa**: publique uma foto logo *antes* do arquivo, no mesmo álbum, ou como *resposta* ao arquivo. Sem foto, o app usa a capa de uma correspondência segura numa das [fontes de metadados](configuration.md#metadata-sources), senão a capa embutida ou uma imagem do arquivo compactado.

**Título e autor** vêm do nome do arquivo `Author - Title.zip` e das tags de áudio. Narrador, descrição, série, editora, ISBN e categoria são preenchidos pelas fontes de metadados quando a correspondência é segura (veja [configuração](configuration.md#metadata-sources)). Substitua o que quiser com uma legenda:

```
Title: The Little Lighthouse
Author: Mara Holt
Narrator: Sam Reed
Age: 3-5
Category: picture books
Language: en
Series: Harbour Tales
Part: 1

A small lighthouse keeps the harbour safe through a stormy night…
```

Chaves em outros idiomas funcionam quando o idioma tem uma [lista de palavras](translating.md#word-lists) (as `caption_keys` dela). `Themes: dinosaurs, space` define os temas; palavras de tema das listas de palavras também são reconhecidas. Hashtags são um atalho: `#en #fr` para o idioma, `#3-5` para a idade, `#bedtime #animals …` para a categoria e os temas, `#podcast` para o tipo. Qualquer outro texto vira a descrição.

Sem legenda, a idade vem da fonte de metadados (as tags "3 a 6 anos" do Storytel) ou da descrição ("a partir de 4 anos", "6 a 8 anos"), a série vem da fonte ou do título ("Moon Fox 3 - …", "… (Harbour Tales #2)", ou uma série que já está na biblioteca), e os temas vêm das tags da fonte e do título.

**Publicar o mesmo livro duas vezes** não tem problema: cópias exatas são ignoradas automaticamente (veja o [guia de administração](admin-guide.md#duplicates)).

**Editar a legenda depois** atualiza a biblioteca automaticamente. **Apagar a publicação** oculta o livro (e *Administração → Manutenção* pode limpar esses).

Categorias: adventure, animals, bedtime, biography, childrens, christian, classics, comics, fairy-tales, fantasy, fiction, history, holidays, humor, learning, music, mystery, mythology, nonfiction, picture-books, poetry, science, science-fiction, sports, travel, young-adult, other.

## ZIPs do Yoto

Para famílias com tocadores Yoto, cada audiolivro também é oferecido como **ZIP do Yoto**: um arquivo que a extensão gratuita para navegador [Yoto MYO Magic](https://chromewebstore.google.com/detail/yoto-myo-magic/iehnjhgdgfepcjlbfkpngibijmffcmpp) importa de uma vez (em my.yotoplay.com: *Make Your Own → Import Playlist*). Depois de processar uma publicação, o bot responde a ela com esse ZIP. Na página do livro, os membros veem então **Baixar para Yoto**, e o arquivo original continua disponível ao lado.

O que tem no ZIP:

```
Book title/
├── cover.jpg            the book's cover, large enough for the extension to use it as card art
├── 01 - Track title.mp3 the tracks in order (formats Yoto can't play are converted to MP3)
├── 02 - …
└── icons/01.png …       a 16×16 icon per track
```

- **Ícones**: uma faixa cujo título nomeia algo com clareza (um dragão, a lua, um trem…, em inglês ou no idioma do livro, quando ele tem uma [lista de palavras](translating.md#word-lists)) recebe o ícone correspondente da biblioteca pública de ícones do Yoto; as demais faixas recebem um número em pixels. A biblioteca de ícones é um pacote opcional em `DATA_DIR/yoto-icons` (veja [configuração](configuration.md#yoto-icon-pack)); sem ele, todas as faixas recebem números.
- **Um arquivo longo** (um M4B, por exemplo) é cortado nos capítulos, ou em partes de cerca de uma hora se não tiver capítulos.
- **Mais de 100 faixas** (o limite de um cartão Yoto) ou maior que `YOTO_MAX_ZIP_MB`: o livro é dividido em vários ZIPs, *parte 1 de 2* e assim por diante.
- **Já é um bom ZIP do Yoto?** Se o ZIP enviado já tem um ícone numerado para cada faixa e uma capa, ele não é reempacotado: *Baixar para Yoto* aponta para a publicação original.
- Se o áudio mudar (um arquivo novo na publicação), um ZIP novo é criado e o antigo é apagado. *Administração → Livros → Refazer ZIP do Yoto* faz isso à mão, também em lote; a visão geral mostra quais livros ainda não têm.
- As publicações do próprio bot nunca são importadas como livros.
