import os
import time
import uuid
import pytest
import requests
from playwright.sync_api import Page, expect

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:8080")
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/products")
AUTH0_TOKEN = os.getenv("AUTH0_TOKEN", "")


@pytest.fixture
def pagina_autenticada(context, page: Page):
    if not AUTH0_TOKEN:
        pytest.skip("Defina a variável de ambiente AUTH0_TOKEN para rodar os fluxos autenticados de UI.")

    expira_em = str(int((time.time() + 7200) * 1000))
    context.add_init_script(
        f"""
        window.localStorage.setItem('access_token', '{AUTH0_TOKEN}');
        window.localStorage.setItem('id_token', '{AUTH0_TOKEN}');
        window.localStorage.setItem('expires_at', '{expira_em}');
        """
    )
    return page


def criar_produto_via_api(prefixo="UI"):
    sufixo = uuid.uuid4().hex[:6].upper()
    headers = {"Authorization": f"Bearer {AUTH0_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "sku": f"{prefixo}-{sufixo}",
        "name": f"Item Interface {sufixo}",
        "description": "Criado para teste E2E",
        "buyPrice": "15.00",
        "sellPrice": "30.00",
        "unit": "KG",
        "quantity": "2.0",
    }
    resp = requests.post(f"{API_BASE_URL}/", json=payload, headers=headers)
    assert resp.status_code == 201
    return resp.json(), headers


# FLUXO CRÍTICO 1: Controle de Acesso e Autenticação (CT-01 e CT-02)
def test_ui_bloqueio_acesso_sem_autenticacao(page: Page):
    page.goto(f"{FRONTEND_URL}/product-list")
    expect(page).to_have_url(f"{FRONTEND_URL}/")
    expect(page.get_by_text("You are not logged in!")).to_be_visible()
    expect(page.get_by_text("Log In")).to_be_visible()


def test_ui_home_autenticada(pagina_autenticada: Page):
    pagina_autenticada.goto(f"{FRONTEND_URL}/")
    expect(pagina_autenticada.get_by_role("heading", name="Django - Auth0 - Vue")).to_be_visible()
    expect(pagina_autenticada.get_by_text("Welcome! You are signed in with:")).to_be_visible()


# FLUXO CRÍTICO 2: Limpar Formulário e Cadastrar Produto (CT-07 e CT-11)
def test_ui_criar_produto_e_limpar_campos(pagina_autenticada: Page):
    sufixo = uuid.uuid4().hex[:6].upper()
    sku = f"CAD-{sufixo}"

    pagina_autenticada.goto(f"{FRONTEND_URL}/product-create")

    # Testa botão "New.." (limpar campos - CT-11)
    pagina_autenticada.locator("#sku").fill("TEMP123")
    pagina_autenticada.locator("#name").fill("Nome Temporário")
    pagina_autenticada.get_by_role("button", name="New..").click()
    expect(pagina_autenticada.locator("#sku")).to_have_value("")
    expect(pagina_autenticada.locator("#name")).to_have_value("")

    # Preenche cadastro completo e salva (CT-07)
    pagina_autenticada.locator("#sku").fill(sku)
    pagina_autenticada.locator("#name").fill(f"Produto UI {sufixo}")
    pagina_autenticada.locator("#description").fill("Teste funcional automatizado")
    pagina_autenticada.locator("#buyPrice").fill("20.00")
    pagina_autenticada.locator("#sellPrice").fill("35.00")
    pagina_autenticada.locator("#unit").fill("UN")
    pagina_autenticada.locator("#quantity").fill("10.0")

    pagina_autenticada.get_by_role("button", name="Create").click()
    expect(pagina_autenticada.get_by_text("Product successfully created!")).to_be_visible()

    # Limpeza do registro criado no banco
    headers = {"Authorization": f"Bearer {AUTH0_TOKEN}"}
    lista = requests.get(f"{API_BASE_URL}/", headers=headers).json().get("data", [])
    for item in lista:
        if item["sku"] == sku:
            requests.delete(f"{API_BASE_URL}/{item['pk']}", headers=headers)


# FLUXO CRÍTICO 3: Edição e Exclusão na Lista de Produtos (CT-13 e CT-14)
def test_ui_editar_e_excluir_produto(pagina_autenticada: Page):
    produto, headers = criar_produto_via_api("EDIT")
    pk = produto["pk"]
    sku = produto["sku"]

    try:
        # Edição do produto (CT-13)
        pagina_autenticada.goto(f"{FRONTEND_URL}/product-update/{pk}")
        campo_preco = pagina_autenticada.locator("#sellPrice")
        expect(campo_preco).to_have_value("30.00")
        campo_preco.fill("99.90")

        pagina_autenticada.get_by_role("button", name="Update").click()
        expect(pagina_autenticada.get_by_text("Product successfully updated!")).to_be_visible()

        # Exclusão do produto na listagem (CT-14)
        pagina_autenticada.goto(f"{FRONTEND_URL}/product-list")
        linha_produto = pagina_autenticada.locator("tr", has_text=sku)
        expect(linha_produto).to_be_visible()

        pagina_autenticada.once("dialog", lambda dialog: dialog.accept())
        linha_produto.locator("button.btn-danger").click()

        expect(pagina_autenticada.locator("tr", has_text=sku)).to_have_count(0)
    finally:
        requests.delete(f"{API_BASE_URL}/{pk}", headers=headers)