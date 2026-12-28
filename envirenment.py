class World:
    blocks: dict

    def __init__(self) -> None:
        self.blocks = {"wood":2}

class Inventory:
    blocks: dict
    
    def __init__(self) -> None:
        self.blocks = {}


class Chest:
    blocks: dict 
    def __init__(self) -> None:
        self.blocks = {}