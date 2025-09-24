import getpass
from manager import PasswordManager


def main():
    attempts_left = 3
    while True:
        master_password = getpass.getpass("Master password: ")
        try:
            pm = PasswordManager(master_password=master_password)
            break
        except ValueError as e:
            attempts_left -= 1
            if attempts_left <= 0:
                print("Master password incorrecta. Saliendo.")
                return
            print(f"Master password incorrecta. Intentos restantes: {attempts_left}")

    print("Gestor de Contraseñas Seguro")
    print("-" * 40)

    while True:
        print("\nMenú Principal")
        print("1. Agregar nueva contraseña")
        print("2. Buscar contraseña por servicio")
        print("3. Listar servicios almacenados")
        print("4. Eliminar contraseña")
        print("5. Salir")

        choice = input("\nSelecciona una opción: ").strip()

        if choice == '1':
            print("\nAgregar Nueva Contraseña")
            service = input("Servicio: ").strip()
            username = input("Usuario: ").strip()
            password = getpass.getpass("Contraseña: ")

            pm.add_password(service, username, password)

        elif choice == '2':
            print("\nBuscar Contraseña por Servicio")
            service = input("Servicio: ").strip()
            result = pm.get_password(service)

            if result:
                print(f"Servicio: {result['service']}")
                print(f"Usuario: {result['username']}")
                print(f"Contraseña: {result['password']}")

        elif choice == '3':
            print("\nListar Servicios Almacenados")
            services = pm.list_services()

            if not services:
                print("No hay servicios almacenados.")
            else:
                print(f"{'Servicio':<20} {'Usuario':<20} {'Creado':<20}")
                print("-" * 60)
                for service in services:
                    print(f"{service['service']:<20} {service['username']:<20} {service['created_at']:<20}")

        elif choice == '4':
            print("\nEliminar Contraseña por Servicio")
            service = input("Servicio a eliminar: ").strip()
            confirm = input(f"¿Confirmas eliminar {service}? (s/N): ").lower() == 's'

            if confirm:
                pm.delete_password(service)

        elif choice == '5':
            print("¡Hasta luego!")
            break

        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()