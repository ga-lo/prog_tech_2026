import os
import sys

import settings
from intro import intro
from vseved import Vseved
from letopisec import Letopisec


def main(datadir=settings.DATADIR):
    if not os.path.isdir(datadir):
        sys.exit(f"Папка не найдена: {datadir}\nЗапуск: python sp.py <папка с файлами>")
    intro()
    letopisec = Letopisec(settings.DBFILE, settings.TABLE, settings.LOGFILE)
    letopisec.sotvorit(Vseved().provedi(datadir))
    print(letopisec.svod())


if __name__ == "__main__":
    main(*sys.argv[1:2])
