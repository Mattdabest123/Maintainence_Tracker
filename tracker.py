"""Command-line maintenance request tracker."""

from models import RequestRow, get_session


def load_requests():
    session = get_session()
    rows = session.query(RequestRow).all()
    requests = [
        {
            "id": row.id,
            "unit": row.unit,
            "description": row.description,
            "priority": row.priority,
            "done": row.done,
        }
        for row in rows
    ]
    session.close()
    return requests


def save_requests(requests):
    session = get_session()
    session.query(RequestRow).delete()
    for r in requests:
        session.add(
            RequestRow(
                id=r["id"],
                unit=r["unit"],
                description=r["description"],
                priority=r["priority"],
                done=r["done"],
            )
        )
    session.commit()
    session.close()


def next_id(requests):
    if not requests:
        return 1
    return max(r["id"] for r in requests) + 1


def add_request(requests):
    unit = input("Unit: ")
    description = input("Description: ")
    priority = input("Priority: ")
    request = {
        "id": next_id(requests),
        "unit": unit,
        "description": description,
        "priority": priority,
        "done": False,
    }
    requests.append(request)
    save_requests(requests)
    print(f"Added request #{request['id']}!")


def list_requests(requests):
    if not requests:
        print("No requests yet.")
        return
    for r in requests:
        status = "DONE" if r["done"] else "OPEN"
        print(f"#{r['id']} [{status}] Unit {r['unit']} - {r['description']} ({r['priority']})")


def mark_done(requests):
    request_id = input("Which request number is done? ")
    if not request_id.isdigit():
        print("Please enter a valid number.")
        return
    request_id = int(request_id)
    for r in requests:
        if r["id"] == request_id:
            r["done"] = True
            save_requests(requests)
            print(f"Marked #{request_id} as done.")
            return
    print(f"No request found with number {request_id}.")


def main():
    requests = load_requests()
    while True:
        print("\nMaintenance Tracker")
        print("1) Add a request")
        print("2) List requests")
        print("3) Mark a request done")
        print("4) Quit")
        choice = input("Choose a number: ")

        if choice == "1":
            add_request(requests)
        elif choice == "2":
            list_requests(requests)
        elif choice == "3":
            mark_done(requests)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Please choose 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
