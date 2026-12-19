# Segurança

O Story Shelf foi feito para ser seguro por padrão para um grupo pequeno e particular. Esta página explica o que é protegido e como. Ela também dá conselhos práticos para **a pessoa que hospeda o site**, que carrega a maior parte do risco.

- [O que o app faz para proteger você](#what-the-app-does-to-protect-you)
- [Modelo de ameaças](#threat-model)
- [Conselhos para quem hospeda o site](#advice-for-the-person-hosting-the-site)
- [Lista de verificação de segurança](#hardening-checklist)
- [Relatar um problema](#reporting-a-problem)

---

## O que o app faz para proteger você

### Contas e sessões
- **Só com convite.** Ninguém entra sem que um administrador aprove o pedido. Não existe nenhum conteúdo público; todas as páginas, exceto entrar/pedir acesso, exigem uma conta, incluindo capas e prévias.
- As **senhas** são guardadas com hash **scrypt** (N=2¹⁵, r=8, p=1, salt aleatório). O tamanho mínimo é 10 caracteres (12 para o primeiro administrador), e senhas fáceis de adivinhar são recusadas.
- **Proteção contra força bruta**: 20 tentativas por IP a cada 15 minutos, e uma conta é bloqueada por 15 minutos após 8 senhas erradas. Endereços de e-mail conhecidos e desconhecidos levam o mesmo tempo e recebem a mesma resposta, então um atacante não consegue descobrir quais contas existem. Pedir acesso não revela se um endereço já está cadastrado.
- As **sessões** são assinadas, `HttpOnly`, `Secure` (em HTTPS) e `SameSite=Lax`. A sessão é renovada ao entrar (sem fixação de sessão). Sem "Manter conectado", ela expira em 12 horas.
- **Revogação de sessões**: trocar ou redefinir a senha, bloquear ou "Sair de todos os dispositivos" invalida na hora todas as sessões daquele membro.
- **CSRF**: toda requisição que muda algo precisa de um token por sessão.
- As **páginas de administração** exigem uma conta de administrador. Coloque um login extra com 2FA na frente de `/admin` no seu proxy reverso (veja abaixo); o script do Traefik dá a `/admin` um roteador próprio para isso. Administradores não podem bloquear, rebaixar ou excluir a si mesmos, e o último administrador não pode excluir a própria conta.
- **Registro de atividades** de toda ação administrativa.

### Reforço da web
- **Content-Security-Policy** rígida: somente os scripts, estilos, imagens e mídias do próprio site. Sem scripts inline, sem recursos de terceiros, sem CDNs e sem fontes externas, portanto sem rastreamento. `frame-ancestors 'none'` bloqueia clickjacking.
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` (o Telegram e outros sites nunca veem de qual página veio um link), `Permissions-Policy` restritiva, `Cross-Origin-Opener/Resource-Policy`, HSTS em HTTPS.
- **Não indexado**: `X-Robots-Tag: noindex, nofollow, noarchive` em toda resposta, `robots.txt` proíbe tudo, e `<meta name="robots">`. O site não aparece em buscadores.
- As páginas HTML são enviadas com `Cache-Control: no-store`, para que computadores compartilhados não guardem páginas de membros no cache.
- Toda saída é escapada pelo autoescape do Jinja. Todo o SQL é parametrizado; nomes de coluna dinâmicos são conferidos com o esquema.
- Proteção contra redirecionamento aberto nos links `next=`; nenhum endpoint de documentação de API fica exposto.

### Arquivos do canal (entrada não confiável)
Tudo o que é publicado no canal é tratado como hostil:
- Limite de tamanho antes de baixar (`MAX_FILE_MB`).
- Arquivos compactados: o tamanho total descompactado e a quantidade de arquivos são verificados **antes** de extrair (proteção contra zip bombs). Entradas que sairiam da pasta de trabalho (`../`, caminhos absolutos) são ignoradas, links simbólicos são removidos, e um cabeçalho ZIP mentiroso interrompe a extração.
- As imagens são decodificadas com limite de pixels (proteção contra bombas de descompressão) e **recodificadas** num JPEG novo. Metadados e qualquer coisa escondida no original são descartados.
- As prévias são recodificadas pelo ffmpeg sem metadados. Subprocessos têm tempo limite.
- As pastas de trabalho são apagadas depois de cada arquivo. Os audiolivros em si **nunca são guardados** no servidor, apenas metadados, uma capa e uma prévia de 30 segundos. Os ZIPs do Yoto são gerados na pasta de trabalho, enviados ao canal e depois apagados (só as importações locais de *teste* mantêm os seus, em `yoto-local/`, até você remover o livro).
- O bot só precisa da permissão *Post messages*: ele pode publicar e remover **as próprias** mensagens (os ZIPs do Yoto e os livros enviados pelo site), nunca as de outras pessoas. Os ZIPs do Yoto dele são reconhecidos e nunca processados como livros.
- ***Upload a book*** (só administradores, com verificação CSRF): somente arquivos de áudio, de livro e compactados, nomes sem caminhos nem caracteres inseguros, tamanho total dentro de `MAX_FILE_MB`, cada pedaço com no máximo 16 MB e anexado só na posição exata que o servidor espera. Os pedaços vão para `DATA_DIR/uploads/<random id>/` e são apagados assim que o bot publica o arquivo (envios incompletos, após 24 horas). O arquivo publicado passa então pelas mesmas verificações de qualquer publicação do canal.

### Baixar pelo site
- Desligado em todas as contas até um administrador ligar conta por conta (Administração → Membros). Sem isso, `/book/<id>/download` responde 403.
- O arquivo é lido do canal com a sessão do Telegram do app e repassado ao navegador à medida que chega; nada é gravado em disco. Só as publicações do próprio livro (a publicação original e seus ZIPs do Yoto) podem ser buscadas, nunca uma mensagem qualquer.
- Cada download é registrado (registro de atividades, `book.download`); os membros podem fazer 25 por dia.

### Importar de um link
- Só administradores (com verificação CSRF). Os logins das lojas são criptografados com uma chave derivada de `SECRET_KEY` (Fernet) e nunca enviados a uma página; num download, só o login daquela loja é gravado num arquivo de configuração dentro de uma pasta de trabalho privada (`0700`/`0600`) que é apagada depois. A saída do programa é registrada com os dados de login mascarados.
- No Storytel, o próprio app também entra com esse login, apenas para colocar o livro importado na estante e tirá-lo depois (`app/store_shelf.py`); nada mais é lido ou alterado.
- O audiobook-dl roda como o usuário do app num ambiente Python próprio, com ambiente mínimo e tempo limite. Os arquivos dele passam pela mesma importação do canal que qualquer publicação e são apagados depois de publicados.

### Requisições de saída
- O app só contata o Telegram e as fontes de metadados que você ativar (Storytel, BookBeat, Spotify, Apple, Muziekweb, LibriVox, Open Library; veja `METADATA_SOURCES`). As buscas enviam **somente o título e o autor** de um livro, nunca nada sobre os membros, e têm limite por fonte. Os resultados são tratados como não confiáveis: o HTML é removido, links só são mantidos para os sites das próprias fontes, e as capas só são baixadas dos servidores de imagens conhecidos delas.
- Ao buscar qualquer imagem (URL de capa, capa de metadados), endereços privados, de loopback, link-local e reservados são recusados, também depois de redirecionamentos (proteção contra SSRF), o tamanho é limitado e o resultado recodificado. As prévias de capa na administração são buscadas e recodificadas pelo servidor, então o navegador nunca carrega imagens de fora e a CSP rígida continua intacta.
- As notificações para o administrador nunca contêm endereços de e-mail ou senhas.
- **Colocar no meu Yoto** (só com `YOTO_CLIENT_ID`): os membros entram no próprio Yoto (código de autorização OAuth com PKCE e verificação de `state`); o app nunca vê senhas do Yoto. Os tokens são guardados **criptografados** (Fernet, chave derivada de `SECRET_KEY`), renovados sob trava (os tokens de renovação do Yoto são de uso único) e apagados em *Disconnect Yoto*, ao excluir a conta ou quando o Yoto os recusa. O servidor só chama `login.yotoplay.com` e `api.yotoplay.com` e **nunca baixa nem manipula áudio**: o navegador do membro lê o ZIP do Yoto do próprio aparelho e envia as faixas direto para o endereço de uso único que o Yoto fornece. O servidor só repassa endereços do host de envio do Yoto (`YOTO_UPLOAD_ORIGIN`), que também é o único endereço externo ao qual a CSP permite que a página se conecte. Os tokens nunca chegam ao navegador. Ele só cria cartões na conta do próprio membro.
- Os **ícones de faixa** enviados pelos membros são decodificados com o Pillow (máx. 5 MB, limite contra bombas de descompressão), recodificados num PNG 16x16 e guardados com nome de hash; os bytes enviados nunca são mantidos nem servidos. Toda alteração fica no registro de atividades.
- **Telegram no navegador do membro** (para *Colocar no meu Yoto*): os membros entram no Telegram com a própria conta, no próprio navegador, direto com os servidores do Telegram. O código de login, a senha e a sessão nunca chegam ao servidor da biblioteca; a sessão fica no IndexedDB daquele navegador e só é usada para ler as publicações dos livros que o membro coloca no Yoto. O id do app (`TG_WEB_API_ID`/`TG_WEB_API_HASH`) fica visível para membros conectados, como em qualquer cliente web do Telegram; ele não dá acesso ao bot nem a conta alguma. Como um script do site pode usar essa sessão, a CSP rígida (`script-src 'self'`, sem scripts inline) importa ainda mais aqui; `'wasm-unsafe-eval'` só permite WebAssembly, não o `eval` do JavaScript.
- **Telegram para membros**: o bot só vincula um chat privado a uma conta com um código de uso único (válido por 15 minutos, comparado em tempo constante) da página de configurações daquele membro. Ele só responde a `/start` e `/stop`.

### Contêiner
- Roda como usuário sem privilégios (uid 10001), com **sistema de arquivos raiz somente leitura**, **todas as capabilities do Linux removidas**, `no-new-privileges`, limites de memória e processos, e `tini` como init.
- Sem socket do Docker e sem caminhos do host além da própria pasta de dados.
- A porta nunca é publicada na internet: o Compose faz bind em `127.0.0.1`, o script do Traefik usa só a rede interna do Docker.
- `X-Forwarded-For` só é aceito vindo da rede do proxy reverso (`FORWARDED_ALLOW_IPS`), então os limites não podem ser burlados com cabeçalhos falsos.

### Privacidade (LGPD/GDPR)
- Minimização de dados: nome, e-mail, nome de usuário do Telegram opcional, primeiros nomes/apelidos das crianças, favoritos, downloads, avaliações, comentários. Sem rastreamento, sem analytics, sem requisições a terceiros a partir do navegador.
- Os membros podem **baixar todos os seus dados** (JSON) e **excluir a própria conta** sozinhos.

---

## Modelo de ameaças

| Ameaça | Mitigação |
|---|---|
| Alguém de fora adivinhando senhas | Limites, bloqueio de conta, hash forte, só com convite, bloqueio opcional de IP no proxy (CrowdSec, fail2ban) |
| Cookie de sessão roubado | Cookies HttpOnly/Secure, só HTTPS, "Sair de todos os dispositivos", sessões curtas sem "Manter conectado" |
| Membro mal-intencionado (XSS via avaliação etc.) | Autoescape + CSP rígida sem scripts inline |
| Conta de administrador comprometida | Login extra com 2FA na frente de `/admin` no proxy; registro de atividades; poucos administradores |
| Arquivo malicioso publicado no canal | Limites, extração segura, recodificação, contêiner sem privilégios e somente leitura |
| Invasão do servidor pelo app | Sem root, sem capabilities, sistema de arquivos somente leitura, sem socket do Docker, rede isolada |
| Vazamento de dados pelos backups | Backups só contêm hashes; guarde-os criptografados e fora do servidor |
| Buscadores / prévias de links expondo o site | noindex em tudo, `no-referrer`, toda página exige login |
| Seu IP de casa ficar exposto | Use um proxy/CDN e não publique o IP do servidor |

Fora do escopo: proteger o próprio canal do Telegram (vale a segurança do Telegram) e administradores mal-intencionados.

---

## Conselhos para quem hospeda o site

Você roda o servidor, é dono do domínio, administra o canal e guarda os dados de todo mundo. Isso faz de você a pessoa mais exposta, juridicamente e tecnicamente. Leve estes pontos a sério.

### 1. Conteúdo e direitos autorais: a responsabilidade é sua
- **Compartilhe só áudio que você pode compartilhar**: suas próprias gravações, obras em domínio público ou material cuja licença permita o compartilhamento no seu grupo. Audiolivros comerciais e áudio de tocadores infantis costumam ter direitos autorais. Comprar uma cópia raramente dá o direito de compartilhá-la com outras famílias, mesmo em particular.
- Compartilhar material protegido pode levar a pedidos de remoção, perda da sua conta ou canal do Telegram, reclamações de titulares de direitos e, em alguns países, multas ou responsabilidade criminal. "Era um grupo fechado" em geral **não** é defesa jurídica.
- O site não hospeda os arquivos, mas rodar o catálogo, o bot e o canal ainda faz de você quem facilita o compartilhamento.
- Remova conteúdo rapidamente quando pedirem, e mantenha o *Registro de atividades* para poder mostrar o que você fez.
- Se tiver dúvida, consulte um advogado no seu país antes de convidar alguém.

### 2. Mantenha sua identidade separada
- Considere uma **conta do Telegram separada** (com número de telefone próprio) para ser dona do canal e criar as chaves de API, em vez da sua conta pessoal.
- No canal, deixe **"Sign messages" desligado**. Use um nome e uma descrição de canal neutros, sem o seu nome.
- Use um domínio/subdomínio que não contenha o seu nome. Ative a **privacidade WHOIS** no seu registrador.
- Não use seu e-mail pessoal na conta de administrador se quiser manter a separação.

### 3. Proteja sua rede e seu servidor
- **Nunca exponha a porta do app diretamente.** Só o seu proxy reverso HTTPS deve estar acessível.
- Coloque um proxy/CDN na frente (por exemplo o Cloudflare com proxy ligado). Visitantes e qualquer um que consulte o domínio passam a ver o IP do CDN, não o da sua casa. Também não publique o IP do servidor em outro lugar: nada de registros DNS sem proxy para o mesmo host, nem links diretos.
- Num servidor doméstico, rode o site numa máquina/VM que não tenha seus arquivos pessoais. O ideal é colocá-la num segmento de rede separado (VLAN/DMZ).
- Mantenha o sistema do host, o Docker e a imagem **atualizados** (reconstrua todo mês; o Dependabot ajuda). Ative atualizações de segurança automáticas no host.
- No proxy: bloqueie IPs abusivos (por exemplo com **CrowdSec** ou **fail2ban**) e coloque um **login com 2FA** na frente de `/admin` (por exemplo Authelia ou Authentik como forward-auth).
- Dê ao bot só **Post messages** no canal (para os ZIPs do Yoto) e desligue "join groups" no @BotFather.

### 4. Proteja os dados que você tem de outras pessoas
- Pela LGPD/GDPR, você é o **controlador** dos dados dos seus membros. Colete o mínimo possível (o app já faz isso), diga aos membros o que você guarda (a página Configurações faz isso) e exclua contas quando pedirem.
- **Criptografe os backups** e guarde-os fora do servidor. Um backup roubado revela nomes, e-mails e o que as famílias ouviram.
- Limite o número de administradores. Todos com direitos de administração veem e-mails e o histórico de downloads.
- Não compartilhe capturas de tela da administração.

### 5. Segredos
- `.env` fica com `chmod 600`, nunca vai para o repositório e nunca é colado em chats ou issues.
- Se um segredo vazar:
  - `SECRET_KEY`: troque. Todo mundo é desconectado.
  - `TG_BOT_TOKEN`: no @BotFather use `/revoke` e depois atualize o `.env`.
  - `TG_API_HASH`: em my.telegram.org, depois atualize o `.env`.
  - Em todos os casos, revise também o *Registro de atividades*.
- Remova `SETUP_TOKEN` depois de criar o primeiro administrador.
- Use um gerenciador de senhas e uma senha única para a conta de administrador; ative 2FA no login do proxy, no GitHub, no registrador, no provedor de DNS/CDN e no Telegram (verificação em duas etapas).

### 6. Tenha um plano de saída
Saiba como tirar tudo do ar rapidamente:
1. Pare o contêiner: `docker rm -f story-shelf`.
2. Exclua o canal ou revogue o link de convite no Telegram.
3. Remova o registro DNS.
4. Apague `data/` e os backups, se necessário.

---

## Lista de verificação de segurança

- [ ] Só HTTPS; HTTP redireciona; porta do app inacessível de fora
- [ ] Proxy/CDN esconde o IP de origem; privacidade WHOIS ligada
- [ ] `/admin` atrás de um login extra com 2FA no proxy
- [ ] CrowdSec ou fail2ban ativo no proxy
- [ ] `SECRET_KEY` aleatório e privado; `SETUP_TOKEN` removido
- [ ] `.env` e `data/` com modo 600/700 e pertencentes ao uid 10001
- [ ] Identidade do Telegram separada para o canal; "Sign messages" desligado; bot só com *Post messages*; `/setjoingroups` desativado
- [ ] Backups criptografados, fora do servidor e testados
- [ ] Reconstrução/atualizações mensais; PRs do Dependabot revisados
- [ ] Só conteúdo que você pode compartilhar

## Relatar um problema

Encontrou um problema de segurança? Não abra uma issue pública. Fale diretamente com quem é dono do repositório. Veja [SECURITY.md](../SECURITY.md).
