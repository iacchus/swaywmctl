
import subprocess

#  from .misc import is_pair

def functions_go_here():
    pass


def show_tooltip(title: str, details: str = "", seconds: float = 2.0) -> None:

    markup = f"{title} {details}"

    subprocess.run(["eww", "update", f"tooltip_markup={markup}"], check=True)
    subprocess.run(["eww", "open", "tooltip", "--duration",
                    f"{float(seconds)}s"], check=True)

def show_tooltip2(title: str, details: str = "", seconds: float = 2.0) -> None:

    markup = f"{title} {details}"

    subprocess.run(["eww", "update", f"tooltip2_markup={markup}"], check=True)
    subprocess.run(["eww", "open", "tooltip2", "--duration",
                    f"{float(seconds)}s"], check=True)



def get_next_empty_workspace(workspaces: list[int]):
    first = 1
    chosen = 0
    for number in range(first, 11):
        if number not in workspaces:
            chosen = number
            break
    return chosen
