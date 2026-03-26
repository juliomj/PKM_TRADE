from enum import Enum


class CardCondition(str, Enum):
    NM = "NM"
    SP = "SP"
    MP = "MP"
    HP = "HP"
    D = "D"


class OpportunityStatus(str, Enum):
    OK = "OK"
    CARD_NOT_FOUND = "CARTA NÃO ENCONTRADA"
    LANGUAGE_UNKNOWN = "IDIOMA NÃO IDENTIFICADO"
    CONDITION_NOT_FOUND = "CONDIÇÃO NÃO ENCONTRADA"
    AMBIGUOUS = "AMBÍGUO"
    TEMP_ERROR = "ERRO TEMPORÁRIO"
    CAPTCHA_BLOCK = "BLOQUEIO / CAPTCHA"
    INSUFFICIENT_DATA = "DADOS INSUFICIENTES"


class OpportunityFlag(str, Enum):
    YES = "SIM"
    NO = "NÃO"
    INSUFFICIENT = "DADOS INSUFICIENTES"


class BestSource(str, Enum):
    MYP = "MYP"
    LIGA = "LIGA"
    TIE = "EMPATE"
    UNDEFINED = "INDEFINIDO"
