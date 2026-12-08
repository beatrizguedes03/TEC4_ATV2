# Suíte de Testes Funcionais Automatizados (UI e API)

**Disciplina:** Tópicos Especiais Para Computação 4 — Atividade 2
**Aluna:** Beatriz Guedes da Silva
**Equipe:** Guarani

---

Suíte automatizada desenvolvida em **Python** com **Pytest**, **Playwright** e **Requests** para validar o sistema **Django + Vue + Auth0**.


---

## 1. Pré-requisitos
- **Sistema Alvo (`django-auth0-vue`):**
  - `pyenv` com **Python 3.7.17** instalado (para o back-end Django legado)
  - **Node.js / npm** (para o front-end Vue.js)
- **Suíte de Testes:**
  - **Python 3.10 ou superior** (para rodar Pytest e Playwright)

---

## 2. Configuração e Execução do Sistema Alvo (`django-auth0-vue`)

Para executar os testes, a aplicação precisa estar rodando localmente em dois terminais distintos.

### Terminal 1 — Back-end (Django)

Entre na pasta do projeto, configure o Python 3.7.17, crie/ative o ambiente virtual e inicie o servidor:

```bash
cd ~/django-auth0-vue
pyenv local 3.7.17
python -m venv venv
source venv/bin/activate
```

> **Observação sobre o `requirements.txt`:** O arquivo original do repositório traz pacotes obsoletos (`cryptography==2.1.4`, `pycrypto==2.6.1` e `pkg-resources==0.0.0`) que falham na compilação em sistemas Linux atuais. Antes de rodar a instalação, substitua o conteúdo do `requirements.txt` pelas dependências compatíveis abaixo:
>
> ```text
> Django==2.2.28
> djangorestframework==3.9.4
> django-cors-headers==2.5.3
> django-filter==1.1.0
> django-webpack-loader==0.5.0
> djangorestframework-jwt==1.11.0
> PyJWT==1.7.1
> python-jose[cryptography]==3.3.0
> cryptography==36.0.2
> pytz
> six
> future
> ```

Com o arquivo ajustado, instale as dependências e inicie o servidor:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

> O back-end ficará disponível em `http://127.0.0.1:8000/` (ou `http://localhost:8000/`). Mantenha este terminal aberto.

### Terminal 2 — Front-end (Vue.js)
Em um segundo terminal (sem necessidade de ativar o `venv`), instale as dependências e inicie o servidor do Vue:

```bash
cd ~/django-auth0-vue/vueapp
npm install
npm run dev
```
> O front-end ficará disponível em `http://localhost:8080/`. Mantenha este terminal aberto.

---

## 3. Instalação da Suíte de Testes (Terminal 3)

Em um terceiro terminal, dentro da pasta deste repositório de testes, crie um ambiente virtual próprio (com Python 3.10+) e instale as bibliotecas:

```bash
cd ~/TEC4_ATV2
python -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

---

## 4. Como Obter o Token de Autenticação (`AUTH0_TOKEN`)

1. Com o back-end e o front-end em execução, acesse `http://localhost:8080/` no navegador.
2. Clique em **Log In** e autentique-se via Auth0.
3. Abra o DevTools (**F12**) > aba **Application** (ou **Armazenamento**) > **Local Storage** > `http://localhost:8080`.
4. Copie o valor armazenado na chave `access_token`.

---

## 5. Execução dos Testes

Com o `.venv` da suíte de testes ativado, exporte o token copiado para a variável de ambiente `AUTH0_TOKEN`:

```bash
export AUTH0_TOKEN="seu_token_jwt_aqui"
# No Windows (PowerShell): $env:AUTH0_TOKEN="seu_token_jwt_aqui"
```

- **Executar apenas os testes de API:**
  ```bash
  pytest tests/test_api.py -v
  ```

- **Executar apenas os testes de Interface (UI):**
  ```bash
  pytest tests/test_ui.py -v
  ```

- **Executar toda a suíte e gerar o relatório HTML (evidência):**
  ```bash
  pytest --html=evidencias/relatorio.html --self-contained-html -v
  ```

---

## 6. Tabela de Rastreabilidade

| Caso Manual (Entrega 1) | Arquivo / Teste Automatizado | Camada | Descrição do Cenário |
| :--- | :--- | :---: | :--- |
| **[CT-01]** Login com sucesso | `test_ui.py::test_ui_home_autenticada` | UI | Valida estado autenticado e exibição do painel do usuário na Home. |
| **[CT-02]** Bloqueio sem autenticação | `test_ui.py::test_ui_bloqueio_acesso_sem_autenticacao` / `test_api.py::test_api_erro_acesso_sem_token` | UI / API | Garante redirecionamento para Home na UI e retorno HTTP 401/403 na API sem token. |
| **[CT-05 / CT-06]** Paginação de produtos | `test_api.py::test_api_listar_produtos_paginacao_get` | API | Valida metadados de paginação (`count`, `numpages`) e limite de 10 itens por página. |
| **[CT-07]** Criação de produto | `test_ui.py::test_ui_criar_produto_e_limpar_campos` / `test_api.py::test_api_criar_produto_post` / `test_api_detalhar_produto_get` | UI / API | Cadastra produto pelo formulário e confirma persistência via API (`201` e `200`). |
| **[CT-11]** Limpar campos do formulário | `test_ui.py::test_ui_criar_produto_e_limpar_campos` | UI | Verifica se o botão `New..` esvazia os inputs do formulário sem salvar. |
| **[CT-13]** Edição de produto | `test_ui.py::test_ui_editar_e_excluir_produto` / `test_api.py::test_api_atualizar_produto_put` | UI / API | Atualiza o preço de venda (`sellPrice`) pela tela de edição e endpoint `PUT`. |
| **[CT-14]** Exclusão de produto | `test_ui.py::test_ui_editar_e_excluir_produto` / `test_api.py::test_api_excluir_produto_delete` | UI / API | Confirma o alerta de exclusão na UI, remove o item da tabela e valida `204`/`404` na API. |
