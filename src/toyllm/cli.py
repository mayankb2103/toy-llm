from collections.abc import Callable

from toyllm.chat import ChatService

EXIT_COMMANDS = frozenset({"/exit", "/quit"})


def run_chat(
    service: ChatService | None = None,
    read: Callable[[str], str] = input,
    write: Callable[[str], None] = print,
) -> None:
    chat = service or ChatService()
    write("ToyLLM echo chat. Enter /exit or /quit to stop.")

    while True:
        try:
            prompt = read("you> ")
        except (EOFError, KeyboardInterrupt):
            write("")
            return

        if prompt.strip().lower() in EXIT_COMMANDS:
            return

        reply = chat.reply(prompt)
        write(f"assistant> {reply.content}")


def main() -> None:
    run_chat()


if __name__ == "__main__":
    main()
