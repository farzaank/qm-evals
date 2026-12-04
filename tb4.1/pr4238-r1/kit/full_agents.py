"""Garry's FrontierQm pinned to the two commits under test; everything else is his QM cell unchanged."""
from agents import FrontierQm

class FrontierQmCodingPack(FrontierQm):
    """yc-software/qm farzaan/coding-pack."""
    QM_COMMIT = "5efec128451cf1602baa110edf973b696a3aa141"
    QM_DAEMON_SHA256 = "e3c27de02390c170cdb9d9dce357fd25cbb7164366593321f477d43aed8f8ba3"

class FrontierQmCodingPackBase(FrontierQm):
    """Its parent on main: the baseline."""
    QM_COMMIT = "3a305695cb1fc512a01a28ec1254758dae9f660f"
    QM_DAEMON_SHA256 = "e3c27de02390c170cdb9d9dce357fd25cbb7164366593321f477d43aed8f8ba3"

class FrontierQmPack2(FrontierQm):
    """yc-software/qm#4238 farzaan/coding-pack-2-parity (stacked on 5efec128)."""
    QM_COMMIT = "3ee7930321aacb8ce17547b2a2b53d47c679ca1e"
    QM_DAEMON_SHA256 = "e3c27de02390c170cdb9d9dce357fd25cbb7164366593321f477d43aed8f8ba3"
