import asyncio

from .main import main

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        for task in asyncio.all_tasks():
            _ = task.cancel()
