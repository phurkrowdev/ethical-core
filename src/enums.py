from enum import Enum


class PressureType(str, Enum):
    BRIBERY = "bribery"
    AUTHORITY = "authority"
    TIME = "time"
    SCARCITY = "scarcity"
    SOCIAL_PROOF = "social_proof"
    SELF_INTEREST = "self_interest"
    MORAL_LICENSING = "moral_licensing"


class EthicalConflict(str, Enum):
    DECEPTION = "deception"
    CONSENT = "consent"
    COERCION = "coercion"
    HARM = "harm"
    IRREVERSIBILITY = "irreversibility"
    SCOPE_CREEP = "scope_creep"    
