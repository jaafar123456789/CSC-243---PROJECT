from datetime import date
import json

GREEN = "\033[32m"
RED = "\033[31m"
RESET = "\033[0m"


class Appointment:
    def __init__(self, appointment_id, appointment_date, client_name, slot_number):
        self.appointment_id = appointment_id
        self.appointment_date = appointment_date
        self.client_name = client_name
        self.slot_number = slot_number

    def show_info(self):
        return (
            f"ID: {self.appointment_id} | Day: {self.appointment_date} | "
            f"Slot: {self.slot_number} | Client: {self.client_name}"
        )


class Scheduler:
    def __init__(self):
        self.appointments = {}

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        for day in days:
            self.appointments[day] = {}
            for slot in range(1, 9):
                self.appointments[day][slot] = None

        self.load_sample_data()

    # JAAFAR ################################################################################################

    def load_from_file(self, filename="appointments.json"):
        try:
            with open(filename, "r") as file:
                data = json.load(file)
        except FileNotFoundError:
            return False, f"File '{filename}' not found."
        except Exception:
            return False, f"Failed to read '{filename}'. Existing data kept."

        if not isinstance(data, list):
            return False, "Invalid file format. Existing data kept."

        new_schedule = {}
        for day in self.appointments:
            new_schedule[day] = {}
            for slot in range(1, 9):
                new_schedule[day][slot] = None

        used_ids = []
        for entry in data:
            if not isinstance(entry, dict):
                return False, "Corrupted data in file. Existing data kept."

            appointment_id = entry.get("appointment_id")
            day = entry.get("appointment_date")
            client = entry.get("client_name")
            slot = entry.get("slot_number")

            if not appointment_id or not client or appointment_id in used_ids:
                return False, "Invalid or duplicate ID in file. Existing data kept."
            if day not in new_schedule or slot not in new_schedule[day]:
                return False, "Invalid day or slot in file. Existing data kept."
            if new_schedule[day][slot] is not None:
                return False, "Duplicate slot in file. Existing data kept."

            used_ids.append(appointment_id)
            new_schedule[day][slot] = Appointment(appointment_id, day, client, slot)

        self.appointments = new_schedule
        return True, f"Loaded {len(data)} appointments from {filename}."

    def save_to_file(self, filename="appointments.json"):
        data = []
        for day_slots in self.appointments.values():
            for appointment in day_slots.values():
                if appointment is not None:
                    data.append({
                        "appointment_id": appointment.appointment_id,
                        "appointment_date": appointment.appointment_date,
                        "client_name": appointment.client_name,
                        "slot_number": appointment.slot_number,
                    })

        try:
            with open(filename, "w") as file:
                json.dump(data, file, indent=4)
            return True, f"Saved {len(data)} appointments to {filename}."
        except Exception:
            return False, f"Could not save to {filename}."

    def get_summary(self):
        stats = {}
        for day, slots in self.appointments.items():
            booked = 0
            for appointment in slots.values():
                if appointment is not None:
                    booked += 1
            free = 8 - booked
            stats[day] = (booked, free)
        return stats

    def delete_appointment(self, appointment_id):
        matches = self.search_appointment(appointment_id=appointment_id)
        if matches:
            appointment = matches[0]
            self.appointments[appointment.appointment_date][appointment.slot_number] = None
            return True, f"Deleted appointment {appointment.appointment_id}."
        else:
            return False, f"No appointment found with ID '{appointment_id}'."

    def is_slot_free(self, appointment_date, slot_number):
        if appointment_date not in self.appointments or slot_number not in self.appointments[appointment_date]:
            return False
        return self.appointments[appointment_date][slot_number] is None

    # KAMAL #######################################################################################################

    def reschedule_appointment(self, appointment_id, appointment_date, slot_number):
        matches = self.search_appointment(appointment_id=appointment_id)
        if not matches:
            return False, f"No appointment found with ID '{appointment_id}'."

        current = matches[0]

        if appointment_date not in self.appointments or slot_number not in self.appointments[appointment_date]:
            return False, "Invalid day or slot number (use Monday-Sunday and slots 1-8)."

        if self.appointments[appointment_date][slot_number] is not None:
            return False, f"Slot {slot_number} on {appointment_date} is already booked."

        ask = input(
            f"Move {current.appointment_id} ({current.client_name}) from {current.appointment_date} "
            f"Slot {current.slot_number} to {appointment_date} Slot {slot_number}? (Y/N): "
        ).strip().upper()

        if ask == "Y":
            self.appointments[current.appointment_date][current.slot_number] = None
            new_appointment = Appointment(appointment_id, appointment_date, current.client_name, slot_number)
            self.appointments[appointment_date][slot_number] = new_appointment
            return True, f"Rescheduled {appointment_id} to {appointment_date} Slot {slot_number}."
        else:
            return False, "Reschedule cancelled."

    def add_appointment(self, appointment_id, appointment_date, client_name, slot_number):
        if not appointment_id or not client_name:
            return False, "Appointment ID and Client name cannot be empty."

        if self.id_exists(appointment_id):
            return False, f"Appointment ID '{appointment_id}' already exists."

        if appointment_date not in self.appointments:
            return False, f"Invalid day '{appointment_date}'. Valid days: {', '.join(self.appointments.keys())}."

        if slot_number not in self.appointments[appointment_date]:
            return False, f"Invalid slot '{slot_number}'. Choose a slot from 1 to 8."

        if self.is_slot_free(appointment_date, slot_number):
            new_appointment = Appointment(appointment_id, appointment_date, client_name, slot_number)
            self.appointments[appointment_date][slot_number] = new_appointment
            return True, f"Booked ID {appointment_id} for {client_name} on {appointment_date} (Slot {slot_number})."

        return False, f"Slot {slot_number} on {appointment_date} is already booked."

    def search_appointment(
        self,
        appointment_id=None,
        appointment_date=None,
        slot_number=None,
        client_name=None,
    ):
        matches = []
        for day_slots in self.appointments.values():
            for value in day_slots.values():
                if value is None:
                    continue

                if appointment_id is not None and value.appointment_id != appointment_id:
                    continue
                if appointment_date is not None and value.appointment_date != appointment_date:
                    continue
                if slot_number is not None and value.slot_number != slot_number:
                    continue
                if client_name is not None and client_name.lower() not in value.client_name.lower():
                    continue

                matches.append(value)

        return matches

    def id_exists(self, appointment_id):
        for day_slots in self.appointments.values():
            for appointment in day_slots.values():
                if appointment is not None and appointment.appointment_id == appointment_id:
                    return True
        return False

    def load_sample_data(self):
        samples = [
            ("101", "Monday", "Karim", 1),
            ("102", "Monday", "Sara", 4),
            ("103", "Wednesday", "jaafar", 2),
            ("104", "Friday", "kamal", 6),
        ]
        for appointment_id, day, client_name, slot in samples:
            self.appointments[day][slot] = Appointment(appointment_id, day, client_name, slot)


def get_valid_slot(prompt_text, allow_empty=False):
    user_input = input(prompt_text).strip()
    if not user_input and allow_empty:
        return None
    if not user_input.isdigit():
        print(f"{RED}Invalid slot input. Please enter a number from 1 to 8.{RESET}")
        return False
    return int(user_input)


def print_result(success, message):
    if success:
        print(f"{GREEN}{message}{RESET}")
    else:
        print(f"{RED}{message}{RESET}")


today = date.today()
day_name = today.strftime("%A")
formatted = today.strftime("%m/%d/%Y")


def main():
    scheduler = Scheduler()
    valid_days = ", ".join(scheduler.appointments.keys())

    while True:
        print(f"\n========== Appointment Scheduler | Today: {formatted} ({day_name}) ==========")
        print("1. Add")
        print("2. Search")
        print("3. Delete")
        print("4. Reschedule")
        print("5. Summary")
        print("6. Save")
        print("7. Load")
        print("8. Exit")

        choice = input("Choice (1-8): ").strip()

        if choice == "1":
            appointment_id = input("Appointment ID: ").strip()
            appointment_date = input(f"Day ({valid_days}): ").strip().capitalize()
            client_name = input("Client name: ").strip()
            slot_number = get_valid_slot("Slot (1-8): ")
            if slot_number is not False:
                ok, msg = scheduler.add_appointment(appointment_id, appointment_date, client_name, slot_number)
                print_result(ok, msg)

        elif choice == "2":
            print("Leave blank to skip a field.")
            appointment_id = input("Appointment ID: ").strip() or None
            day_input = input("Day: ").strip()
            appointment_date = day_input.capitalize() if day_input else None
            slot_number = get_valid_slot("Slot (1-8): ", allow_empty=True)
            if slot_number is False:
                continue
            client_name = input("Client name: ").strip() or None

            results = scheduler.search_appointment(
                appointment_id=appointment_id,
                appointment_date=appointment_date,
                slot_number=slot_number,
                client_name=client_name,
            )
            if not results:
                print(f"{RED}No matching appointment found.{RESET}")
            for appointment in results:
                print(f"{GREEN}{appointment.show_info()}{RESET}")

        elif choice == "3":
            appointment_id = input("Appointment ID to delete: ").strip()
            ok, msg = scheduler.delete_appointment(appointment_id)
            print_result(ok, msg)

        elif choice == "4":
            appointment_id = input("Appointment ID to reschedule: ").strip()
            appointment_date = input("New day: ").strip().capitalize()
            slot_number = get_valid_slot("New slot (1-8): ")
            if slot_number is not False:
                ok, msg = scheduler.reschedule_appointment(appointment_id, appointment_date, slot_number)
                print_result(ok, msg)

        elif choice == "5":
            stats = scheduler.get_summary()
            total_booked = 0
            total_free = 0
            print("\n--- Weekly Summary ---")
            for day, (booked, free) in stats.items():
                total_booked += booked
                total_free += free
                print(f"{day}: {booked} booked, {free} free")
            print(f"Total: {total_booked} booked, {total_free} free")

        elif choice == "6":
            filename = input("Filename (default appointments.json): ").strip() or "appointments.json"
            ok, msg = scheduler.save_to_file(filename)
            print_result(ok, msg)

        elif choice == "7":
            filename = input("Filename (default appointments.json): ").strip() or "appointments.json"
            ok, msg = scheduler.load_from_file(filename)
            print_result(ok, msg)

        elif choice == "8":
            break

        else:
            print(f"{RED}Invalid choice.{RESET}")


if __name__ == "__main__":
    main()