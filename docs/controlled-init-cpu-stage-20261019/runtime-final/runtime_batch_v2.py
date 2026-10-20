"""Fixed trusted binding of the separately versioned installed-header parser."""
import runtime_batch_base as parent
from abi_inventory_v3 import inspect
parent.ABI_inventory=inspect
execute=parent.execute
