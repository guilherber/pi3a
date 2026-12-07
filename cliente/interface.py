"""Interface de linha de comando. Só lida com entrada e saída do usuário."""
from cliente.api_cliente import ErroConsulta


def formatar_pontos(pontos) -> str:
    if not pontos:
        return "Nenhum ecoponto encontrado.\n"
    linhas = []
    for i, p in enumerate(pontos, 1):
        dist = f" ({p['distancia_km']} km)" if p.get("distancia_km") is not None else ""
        linhas += [
            f"{i}. {p['nome']}{dist}",
            f"   {p['endereco']} ({p['bairro']})",
            f"   Horário: {p['horario']}",
            f"   Aceita: {', '.join(p['aceita'])}",
            "",
        ]
    return "\n".join(linhas)


def executar(api):
    while True:
        print("1) Ecopontos mais próximos de uma coordenada")
        print("2) Ecopontos por bairro")
        print("3) Listar bairros atendidos")
        print("0) Sair")
        op = input("> ").strip()
        try:
            if op == "1":
                lat = input("Latitude (ex: -16.68): ").replace(",", ".")
                lon = input("Longitude (ex: -49.26): ").replace(",", ".")
                n = input("Quantos? [3]: ") or "3"
                print("\n" + formatar_pontos(api.proximos(lat, lon, n)))
            elif op == "2":
                print("\n" + formatar_pontos(api.por_bairro(input("Bairro: "))))
            elif op == "3":
                print("\n" + "\n".join(f"- {b}" for b in api.bairros()) + "\n")
            elif op == "0":
                return
        except ErroConsulta as e:
            print(f"\nErro: {e}\n")
