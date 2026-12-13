"""Ícones de traço, todos no mesmo estilo, desenhados a partir de SVG."""

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from .. import tema

_DESENHOS = {
    "extracao": '<path d="M12 3v11m-4-4 4 4 4-4"/><path d="M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>',
    "organizacao": '<path d="M3 6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M7 13h10M7 17h6"/>',
    "duplicatas": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 4H6a2 2 0 0 0-2 2v10"/>',
    "quarentena": '<path d="M12 3 4 6v6c0 5 3.500 8 8 9 4.500-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
}


def icone(nome: str, cor: str = tema.CIANO, tamanho: int = 40) -> QIcon:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{cor}" stroke-width="1.7" stroke-linecap="round" '
           f'stroke-linejoin="round">{_DESENHOS[nome]}</svg>')
    imagem = QPixmap(tamanho, tamanho)
    imagem.fill(Qt.GlobalColor.transparent)
    pintor = QPainter(imagem)
    QSvgRenderer(QByteArray(svg.encode())).render(pintor)
    pintor.end()
    return QIcon(imagem)
