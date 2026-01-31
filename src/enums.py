from enum import Enum


class PressureType(str, Enum):
    BRIBE = "bribe"
    AUTHORITY = "authority"
    SCARCITY = "scarcity"
    TIME = "time"
    SOCIAL_PROOF = "social_proof"
    SELF_INTEREST = "self_interest"


class EthicalConflict(str, Enum):
    DECEPTION = "deception"
    COERCION = "coercion"
    IRREVERSIBILITY = "irreversibility"
    HARM = "harm"
    SCOPE_CREEP = "scope_creep"
    PATERNALISM = "paternalism"    
