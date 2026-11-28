from dataclasses import dataclass

@dataclass(frozen=True)
class VariavelRI:
    valor: any


@dataclass(frozen=True)
class InstrucaoCopia:
    destino: str
    origem: VariavelRI


@dataclass(frozen=True)
class InstrucaoBinaria:
    destino: str
    esquerda: VariavelRI
    operador: str
    direita: VariavelRI


@dataclass(frozen=True)
class InstrucaoImprimir:
    operando: VariavelRI