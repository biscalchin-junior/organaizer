"""Tema visual: grafite e preto, com azul e ciano."""

FUNDO = "#0c0f14"
LATERAL = "#090b0f"
PAINEL = "#141922"
BORDA = "#232b38"
TEXTO = "#e6edf5"
TEXTO_FRACO = "#8b98aa"
CIANO = "#22d3ee"
AZUL = "#3b82f6"
VERDE = "#34d399"
AMBAR = "#fbbf24"
VERMELHO = "#f87171"

FOLHA_DE_ESTILO = f"""
* {{ font-family: "Segoe UI Variable Text", "Segoe UI"; font-size: 10pt; color: {TEXTO}; }}
QMainWindow, QDialog, QMessageBox {{ background: {FUNDO}; }}
QLabel {{ background: transparent; }}
#lateral {{ background: {LATERAL}; border-right: 1px solid {BORDA}; }}
#marca {{ font-size: 14pt; font-weight: 600; }}
#titulo {{ font-size: 19pt; font-weight: 600; }}
#subtitulo, #fraco {{ color: {TEXTO_FRACO}; }}
#secao {{ font-size: 11pt; font-weight: 600; color: {CIANO}; }}
#painel {{ background: {PAINEL}; border: 1px solid {BORDA}; border-radius: 10px; }}
#numero {{ font-size: 17pt; font-weight: 600; }}
#aviso {{ color: {AMBAR}; }}

QPushButton {{ background: #1b2230; border: 1px solid {BORDA}; border-radius: 7px;
               padding: 7px 16px; }}
QPushButton:hover {{ border-color: {CIANO}; }}
QPushButton:pressed {{ background: #222b3c; }}
QPushButton:disabled {{ color: #5a6576; background: #141922; border-color: #1d2430; }}
QPushButton#principal {{ border: none; font-weight: 600; color: #04121a;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {CIANO}, stop:1 {AZUL}); }}
QPushButton#principal:disabled {{ background: #1d2a38; color: #5a6576; }}

QPushButton#navegacao {{ text-align: left; background: transparent; border: none;
    border-left: 3px solid transparent; border-radius: 0; padding: 11px 14px;
    color: {TEXTO_FRACO}; }}
QPushButton#navegacao:hover {{ background: #11161e; color: {TEXTO}; }}
QPushButton#navegacao:checked {{ background: #141c27; color: {TEXTO};
    border-left: 3px solid {CIANO}; }}

QLineEdit, QComboBox {{ background: {FUNDO}; border: 1px solid {BORDA}; border-radius: 7px;
    padding: 6px 10px; selection-background-color: {AZUL}; }}
QLineEdit:focus, QComboBox:focus {{ border-color: {CIANO}; }}
QComboBox QAbstractItemView {{ background: {PAINEL}; border: 1px solid {BORDA};
    selection-background-color: #1f2a3a; }}
QCheckBox {{ spacing: 8px; background: transparent; }}

QProgressBar {{ background: {FUNDO}; border: 1px solid {BORDA}; border-radius: 6px;
    height: 12px; text-align: center; }}
QProgressBar::chunk {{ border-radius: 5px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {CIANO}, stop:1 {AZUL}); }}

QTreeWidget {{ background: {FUNDO}; border: 1px solid {BORDA}; border-radius: 7px;
    alternate-background-color: #10141b; }}
QHeaderView::section {{ background: {PAINEL}; color: {TEXTO_FRACO}; border: none;
    border-bottom: 1px solid {BORDA}; padding: 6px; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: {BORDA}; border-radius: 5px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QToolTip {{ background: {PAINEL}; color: {TEXTO}; border: 1px solid {BORDA}; }}
"""
