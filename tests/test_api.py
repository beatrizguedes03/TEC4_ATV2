import os
import uuid
import pytest
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/products")
AUTH0_TOKEN = os.getenv("AUTH0_TOKEN", "")


def get_headers():
    if not AUTH0_TOKEN:
        pytest.skip("Defina a variável de ambiente AUTH0_TOKEN antes de executar os testes autenticados.")
    return {
        "Authorization": f"Bearer {AUTH0_TOKEN}",
        "Content-Type": "application/json",
    }


def gerar_payload_produto(sku_prefix="API"):
    sufixo = uuid.uuid4().hex[:6].upper()
    return {
        "sku": f"{sku_prefix}-{sufixo}",
        "name": f"Produto Teste {sufixo}",
        "description": "Descrição automatizada via pytest",
        "buyPrice": "10.50",
        "sellPrice": "25.00",
        "unit": "UN",
        "quantity": "5.0",
    }


# 1. Cenário de Erro (Obrigatório): Acesso sem autenticação
def test_api_erro_acesso_sem_token():
    response = requests.get(f"{API_BASE_URL}/")
    assert response.status_code in (401, 403)


# 2. Endpoint POST /api/products/ (Criação - CT-07)
def test_api_criar_produto_post():
    headers = get_headers()
    payload = gerar_payload_produto("POST")

    response = requests.post(f"{API_BASE_URL}/", json=payload, headers=headers)
    assert response.status_code == 201

    body = response.json()
    assert body["sku"] == payload["sku"]
    assert body["name"] == payload["name"]
    assert "pk" in body

    # Limpeza
    requests.delete(f"{API_BASE_URL}/{body['pk']}", headers=headers)


# 3. Endpoint GET /api/products/ (Listagem e Paginação - CT-05 / CT-06)
def test_api_listar_produtos_paginacao_get():
    headers = get_headers()
    payload = gerar_payload_produto("LIST")
    criado = requests.post(f"{API_BASE_URL}/", json=payload, headers=headers).json()

    try:
        response = requests.get(f"{API_BASE_URL}/?page=1", headers=headers)
        assert response.status_code == 200

        body = response.json()
        assert "data" in body
        assert "count" in body
        assert "numpages" in body
        assert isinstance(body["data"], list)
        assert len(body["data"]) <= 10
    finally:
        requests.delete(f"{API_BASE_URL}/{criado['pk']}", headers=headers)


# 4. Endpoint GET /api/products/<pk> (Detalhamento - CT-07)
def test_api_detalhar_produto_get():
    headers = get_headers()
    payload = gerar_payload_produto("DET")
    criado = requests.post(f"{API_BASE_URL}/", json=payload, headers=headers).json()
    pk = criado["pk"]

    try:
        response = requests.get(f"{API_BASE_URL}/{pk}", headers=headers)
        assert response.status_code == 200

        body = response.json()
        assert body["pk"] == pk
        assert body["sku"] == payload["sku"]
        assert body["sellPrice"] == "25.00"
    finally:
        requests.delete(f"{API_BASE_URL}/{pk}", headers=headers)


# 5. Endpoint PUT /api/products/<pk> (Edição - CT-13)
def test_api_atualizar_produto_put():
    headers = get_headers()
    payload = gerar_payload_produto("PUT")
    criado = requests.post(f"{API_BASE_URL}/", json=payload, headers=headers).json()
    pk = criado["pk"]

    try:
        payload_atualizado = {**payload, "sellPrice": "49.90", "name": "Produto Editado"}
        response = requests.put(f"{API_BASE_URL}/{pk}", json=payload_atualizado, headers=headers)
        assert response.status_code == 200

        body = response.json()
        assert body["sellPrice"] == "49.90"
        assert body["name"] == "Produto Editado"
    finally:
        requests.delete(f"{API_BASE_URL}/{pk}", headers=headers)


# 6. Endpoint DELETE /api/products/<pk> (Exclusão - CT-14)
def test_api_excluir_produto_delete():
    headers = get_headers()
    payload = gerar_payload_produto("DEL")
    criado = requests.post(f"{API_BASE_URL}/", json=payload, headers=headers).json()
    pk = criado["pk"]

    response_del = requests.delete(f"{API_BASE_URL}/{pk}", headers=headers)
    assert response_del.status_code == 204

    response_get = requests.get(f"{API_BASE_URL}/{pk}", headers=headers)
    assert response_get.status_code == 404