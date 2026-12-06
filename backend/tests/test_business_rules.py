import os
import uuid
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(os.getcwd(), f'test_qr_sala_{uuid.uuid4().hex}.db')}"

from app.main import app

client = TestClient(app)


def test_room_creation_and_availability_flow():
    room_payload = {
        "nome": "Lab 401",
        "bloco": "IFMS",
        "descricao": "Laboratório de TI",
        "qr_code": "lab-401",
        "tipo": "laboratorio",
        "capacidade": 30,
        "status": "disponivel",
    }

    response = client.post("/salas/", json=room_payload)
    assert response.status_code == 200, response.text
    room = response.json()
    room_id = room["id"]

    start = datetime.now(timezone.utc).replace(microsecond=0)
    end = start + timedelta(hours=2)

    booking_payload = {
        "sala_id": room_id,
        "titulo": "Aula de redes",
        "descricao": "Aula prática",
        "inicio": start.isoformat(),
        "fim": end.isoformat(),
    }

    booking_response = client.post("/agendamentos/", json=booking_payload)
    assert booking_response.status_code == 200, booking_response.text

    availability = client.get(
        f"/salas/{room_id}/disponibilidade",
        params={
            "inicio": start.isoformat(),
            "fim": (start + timedelta(hours=1)).isoformat(),
        },
    )
    assert availability.status_code == 200, availability.text
    assert availability.json()["disponivel"] is False


def test_ticket_assigns_cleaning_department():
    room_response = client.post(
        "/salas/",
        json={
            "nome": "Lab 402",
            "bloco": "IFMS",
            "descricao": "Laboratório de TI",
            "qr_code": "lab-402",
            "tipo": "laboratorio",
            "capacidade": 25,
            "status": "disponivel",
        },
    )
    room_id = room_response.json()["id"]

    response = client.post(
        "/chamados/",
        json={
            "sala_id": room_id,
            "categoria": "limpeza",
            "descricao": "Piso com sujeira e bancada suja",
        },
    )

    assert response.status_code == 200, response.text
    data = response.json()
    assert data["responsavel"] == "limpeza"
    assert data["status"] == "aberto"
