from Engine import llm, system_commands


def process_command(text: str) -> str:
    handled = system_commands.try_handle(text)
    if handled is not None:
        return handled
    return llm.ask(text)
