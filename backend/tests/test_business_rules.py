from datetime import datetime, timedelta, timezone

def test_room_creation_lookup_and_booking_conflict(client):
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
    assert client.get("/salas/").json()[0]["id"] == room_id
    assert client.get(f"/salas/{room_id}").json()["nome"] == room_payload["nome"]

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

    conflict_response = client.post("/agendamentos/", json=booking_payload)
    assert conflict_response.status_code == 409, conflict_response.text

    availability = client.get(
        f"/salas/{room_id}/disponibilidade",
        params={
            "inicio": start.isoformat(),
            "fim": (start + timedelta(hours=1)).isoformat(),
        },
    )
    assert availability.status_code == 200, availability.text
    assert availability.json()["disponivel"] is False


def test_ticket_assigns_responsible_and_updates_status(client):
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
    assert room_response.status_code == 200, room_response.text
    room_id = room_response.json()["id"]

    expected_responsibles = {
        "limpeza": "limpeza",
        "internet": "ti",
        "cadeira": "manutencao",
        "outro": "suporte",
    }
    for category, responsible in expected_responsibles.items():
        response = client.post(
            "/chamados/",
            json={
                "sala_id": room_id,
                "categoria": category,
                "descricao": "Problema informado pelo usuário",
            },
        )
        assert response.status_code == 200, response.text
        data = response.json()
        assert data["responsavel"] == responsible
        assert data["status"] == "aberto"

        status_response = client.patch(
            f"/chamados/{data['id']}/status",
            json={"status": "em_atendimento"},
        )
        assert status_response.status_code == 200, status_response.text
        assert status_response.json()["status"] == "em_atendimento"

    assert len(client.get("/chamados/").json()) == len(expected_responsibles)
