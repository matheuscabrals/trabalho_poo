"""Ponto de entrada do jogo Library of Ruina: Pixel Grimoire (Desktop e Web)."""
import asyncio
from pathlib import Path
from src.jogo import Jogo


async def main() -> None:
    base_dir = Path(__file__).resolve().parent
    jogo = Jogo(base_dir)
    await jogo.executar()


if __name__ == "__main__":
    asyncio.run(main())
