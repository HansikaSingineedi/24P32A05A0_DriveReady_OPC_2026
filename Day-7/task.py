import uuid

from langgraph.types import Command

from graph import graph


def main():

    thread_id = str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    print("\n===================================")
    print("   CAMPUS CORNER AI ORDER AGENT")
    print("===================================")

    print("Welcome! How can I help you today?")

    while True:

        message = input("\nCustomer (or quit): ").strip()

        if message.lower() == "quit":
            print("Thank you for visiting Campus Corner!")
            break

        if not message:
            continue

        try:

            result = graph.invoke(
                {"message": message},
                config
            )

            # Customer confirmation
            if result.get("__interrupt__"):

                order = result["__interrupt__"][0].value["order"]

                print("\nORDER SUMMARY")

                print("Customer:", order["name"])

                for item in order["items"]:
                    print(
                        item["product"],
                        "x",
                        item["quantity"]
                    )

                print("Pickup Date:", order["pickup_date"])

                print("Total: Rs.", order["total"])

                answer = input(
                    "\nDo you confirm this order? (yes/no): "
                ).strip().lower()

                while answer not in {"yes", "no"}:

                    answer = input(
                        "Please enter yes or no: "
                    ).strip().lower()

                result = graph.invoke(
                    Command(resume=answer),
                    config
                )

                print("\nBot:", result["reply"])

                # Start a fresh conversation for next order
                thread_id = str(uuid.uuid4())

                config = {
                    "configurable": {
                        "thread_id": thread_id
                    }
                }

            else:

                print("\nBot:", result["reply"])

                if not result.get("needs_details"):

                    thread_id = str(uuid.uuid4())

                    config = {
                        "configurable": {
                            "thread_id": thread_id
                        }
                    }

        except Exception as exc:

            print("\nBot: Sorry, something went wrong.")
            print("Error:", exc)


if __name__ == "__main__":
    main()