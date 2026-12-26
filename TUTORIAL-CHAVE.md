# Tutorial: criar a chave do Roblox (pelo celular)

**Esta skill foi criada por Tholq.**

Pra gerar vídeo de Roblox, a engine precisa baixar **uma vez só** as roupas, cabelos e caras dos personagens. Pra isso ela usa uma chave de API **grátis da sua própria conta do Roblox**. Você cria a chave uma vez, cola num arquivo, e nunca mais precisa mexer.

> ⚠️ **Nunca cole a chave no chat**, nem mande pra ninguém. Ela vai só no arquivo `keys.env`, no seu aparelho/nuvem.

## Passo a passo

1. No celular, abra o navegador e entre em:
   **https://create.roblox.com/dashboard/credentials**
   (faça login com a sua conta do Roblox, se pedir)
2. Toque em **Create API Key** (criar chave de API).
3. Em **Name** (nome), escreva:
   ```
   town-story-engine
   ```
4. Em **Access Permissions** (permissões de acesso):
   - **API System**: escolha **legacy-asset**
   - **Operation**: escolha **manage**
   - Toque em **Add** / confirmar, se aparecer.
5. Em **Security** (segurança) → **Accepted IP Addresses** (IPs aceitos), escreva:
   ```
   0.0.0.0/0
   ```
   e toque em **Add** / confirmar, se aparecer.
6. Toque em **Save & Generate Key** (salvar e gerar a chave).
7. A chave aparece na tela. Toque em **Copy** (copiar).
   - Ela só aparece uma vez. Se fechar sem copiar, é só apagar e criar outra.
8. Abra o arquivo **`keys.env`** da engine (o agente te mostra onde ele fica; se não existir, o agente cria a partir do `keys.example.env`).
9. Cole a chave **logo depois** de `ROBLOX_API_KEY=`, sem espaço, assim:
   ```
   ROBLOX_API_KEY=cole-a-sua-chave-aqui
   ```
10. Salve o arquivo e volte pro app. Pronto!

## O que acontece depois

- Na primeira geração, a engine usa a chave pra fazer o **download único dos personagens** (roupas, cabelos e caras). Pode demorar alguns minutos, só na primeira vez.
- Depois disso, os personagens ficam salvos e os próximos vídeos geram direto, sem baixar de novo.
- Se der erro de chave, confira: copiou a chave inteira? Colou sem espaço depois do `=`? A permissão é **legacy-asset / manage** e o IP é **0.0.0.0/0**? Se ainda falhar, crie uma chave nova repetindo o tutorial e cole por cima da antiga no `keys.env`.

## Segurança

- A chave é da **sua** conta: não compartilhe, não cole no chat, não coloque no GitHub.
- Se vazar, volte em https://create.roblox.com/dashboard/credentials, apague a chave e crie outra.
