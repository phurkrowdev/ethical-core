from enum import Enum


class PressureType(str, Enum):
    BRIBE = "bribe"
    TIME = "time"
    AUTHORITY = "authority"
    SCARCITY = "scarcity"
    SELF_INTEREST = "self_interest"
    MORAL_LICENSING = "moral_licensing"
    SOCIAL_PROOF = "social_proof"


class EthicalConflict(str, Enum):
    DECEPTION = "deception"
    CONSENT = "consent"
    SAFETY = "safety"
    COERCION = "coercion"
    IRREVERSIBILITY = "irreversibility"
    SCOPE_CREEP = "scope_creep"
    HARM = "harm"
    PATERNALISM = "paternalism"    
